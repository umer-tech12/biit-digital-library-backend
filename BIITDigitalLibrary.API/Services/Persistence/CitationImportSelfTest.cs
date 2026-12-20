using System.Text.Json;
using System.Text.Json.Nodes;
using BIITDigitalLibrary.API.Data;
using BIITDigitalLibrary.API.Services.Review;
using Microsoft.Data.SqlClient;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Services.Persistence;

// Explicit development CLI only. Real diagnostic extraction is mapped in memory;
// synthetic persistence always rolls back. Nothing is human-reviewed by this test.
internal static class CitationImportSelfTest
{
    private const string DiagnosticHash =
        "f94d003daaeeb2e02fa06cb873c3d8816913849891e38d60b99e5f7dd700203c";

    internal static async Task RunAsync(ApplicationDbContext db, IWebHostEnvironment env, string fixture)
    {
        Check(env.IsDevelopment() && db.Database.GetDbConnection().Database == "BIITDigitalLibraryDB_Test",
            "Development test database is required.");
        using (var doc = JsonDocument.Parse(await File.ReadAllTextAsync(fixture)))
        {
            var original = doc.RootElement.Clone();
            var draft = new ReviewedImportDraft("DIAGNOSTIC NOT FOR PERSISTENCE", null, null, null, null, null,
                "Magazine", new StoredPdfEvidence(DiagnosticHash + ".pdf", 76), true, true,
                original.GetProperty("Articles").EnumerateArray().Select((a, i) =>
                    new ReviewedArticleDraft(a.GetProperty("Title").GetString()!,
                        a.GetProperty("PFrom").GetInt32(), a.GetProperty("PTo").GetInt32(), "Reviewed",
                        Array.Empty<ReviewedAuthorDraft>(),
                        a.GetProperty("ArticleReferences").EnumerateArray().Select((r, ri) =>
                            new ReviewedReferenceDraft(r.GetProperty("ref_no").GetInt32(), null,
                                Array.Empty<string>(), null, null, null, "Reviewed", ri)).ToArray(), i)).ToArray());
            var session = new StoredReviewSession(Guid.NewGuid(), draft.Pdf.StorageKey, DiagnosticHash,
                76, 34201895, DateTimeOffset.UtcNow, original);
            // This is a mapper-only test: never passes the diagnostic draft to the writer.
            var rows = CitationImportMapper.Build(session, draft).Values.SelectMany(x => x).ToArray();
            Check(rows.Length == 206 && rows.Sum(x => x.Mentions.Count) == 220 &&
                rows.Count(x => x.CandidateStatus == "mapped_candidate") == 203 &&
                rows.All(x => x.ReviewStatus == "Pending" && x.Mentions.All(y => y.ReviewStatus == "Pending")),
                "Real V19.8 diagnostic: 206 markers, 220 mentions, 203 mapped, all Pending");
        }

        var (syntheticSession, syntheticDraft) = Synthetic();
        var plan = CitationImportMapper.Build(syntheticSession, syntheticDraft);
        Check(plan.Count == 2 && plan.Values.Sum(x => x.Count) == 2, "Synthetic reordered articles/references");
        Check(plan[0][0].Mentions.Select(x => x.SourceReferenceLabel).SequenceEqual(new[] { "1", "A1", "A2", "99" }),
            "Source labels, appendix namespace and mention order preserved");

        Reject(() => CitationImportMapper.Build(syntheticSession with {
            PdfSha256 = new string('0', 64) }, syntheticDraft), "Mismatched PDF identity");
        Reject(() => CitationImportMapper.Build(syntheticSession, syntheticDraft with {
            Articles = new[] { syntheticDraft.Articles[0], syntheticDraft.Articles[0] } }),
            "Duplicate article disposition");
        Reject(() => CitationImportMapper.Build(syntheticSession, syntheticDraft with {
            Articles = new[] { syntheticDraft.Articles[0], syntheticDraft.Articles[1] with { PdfPageStart = 2 } } }),
            "Out-of-owner reviewed page range");

        var bad = JsonNode.Parse(syntheticSession.OriginalExtraction.GetRawText())!;
        bad["InTextCitationAnalysis"]!["Articles"]![0]!["Markers"]![0]!["ReferenceTargets"]![0]!["ReferenceIndex"] = 1;
        Reject(() => CitationImportMapper.Build(syntheticSession with {
            OriginalExtraction = JsonSerializer.SerializeToElement(bad) }, syntheticDraft), "Wrong original reference index");

        bad = JsonNode.Parse(syntheticSession.OriginalExtraction.GetRawText())!;
        bad["InTextCitationAnalysis"]!["Articles"]![1]!["Markers"]![0]!["MarkerId"] = new string('a', 32);
        Reject(() => CitationImportMapper.Build(syntheticSession with {
            OriginalExtraction = JsonSerializer.SerializeToElement(bad) }, syntheticDraft), "Duplicate marker ID");

        var rejected = syntheticDraft with { Articles = new[] { syntheticDraft.Articles[0],
            syntheticDraft.Articles[1] with { Status = "Rejected" } } };
        Check(CitationImportMapper.Build(syntheticSession, rejected).Count == 1, "Rejected article excluded");

        var before = await db.ArticleCitations.CountAsync();
        var writer = new ReviewedPublicationWriter(db, env);
        await writer.VerifyAndRollbackAsync(syntheticDraft, syntheticSession, async receipt =>
        {
            Check(receipt.Articles == 2 && receipt.References == 3 && receipt.CitationMarkers == 2 &&
                receipt.CitationMentions == 5 && receipt.LinkedCandidateMentions == 2, "Writer receipt");
            var rows = await db.InTextCitationMarkers.AsNoTracking()
                .Where(x => x.PdfSha256 == syntheticSession.PdfSha256)
                .Include(x => x.Mentions).ThenInclude(x => x.BibliographicReference).ToListAsync();
            Check(rows.Count == 2 && rows.Sum(x => x.Mentions.Count) == 5, "SQL persisted candidates inside transaction");
            var first = rows.Single(x => x.ParserMarkerId == new string('a', 32));
            var second = rows.Single(x => x.ParserMarkerId == new string('b', 32));
            var mentions = first.Mentions.OrderBy(x => x.MentionOrder).ToArray();
            Check(rows.All(m => m.ReviewStatus == "Pending" &&
                m.Mentions.All(t => t.ReviewStatus == "Pending" && t.SourceArticleId == m.SourceArticleId)),
                "All stored candidates Pending and ownership consistent");
            Check(mentions[0].BibliographicReference?.ReferenceNumber == 1 &&
                mentions[0].BibliographicReference?.SourceArticleId == first.SourceArticleId &&
                mentions.Skip(1).All(t => t.BibliographicReferenceId == null),
                "Same-owner link; rejected, renumbered and missing references remain unlinked");
            var secondMention = second.Mentions.Single();
            Check(secondMention.BibliographicReference?.SourceArticleId == second.SourceArticleId &&
                secondMention.BibliographicReference?.ReferenceNumber == 1 &&
                first.SourceArticleId != second.SourceArticleId, "Article-local numbering preserved");

            await db.Database.ExecuteSqlRawAsync("SET XACT_ABORT OFF");
            await SqlReject(async () => { await db.Database.ExecuteSqlInterpolatedAsync(
                $"UPDATE dbo.InTextCitationMention SET BibliographicReferenceId = {(secondMention.BibliographicReferenceId ?? throw new InvalidOperationException("Expected linked bibliography."))} WHERE MentionId = {mentions[0].MentionId}"); },
                547, "FK_InTextCitationMention_Source_Reference");
            await SqlReject(async () => { await db.Database.ExecuteSqlInterpolatedAsync(
                $"UPDATE dbo.InTextCitationMention SET MentionOrder = 1 WHERE MentionId = {mentions[1].MentionId}"); },
                2601, "UQ_InTextCitationMention_Marker_Order");
            Check(await db.ArticleCitations.CountAsync() == before, "Legacy article citation edges unchanged");
        });
        Check(!await db.Magazines.AnyAsync(m => m.PdfFilePath == syntheticSession.StorageKey) &&
            !await db.InTextCitationMarkers.AnyAsync(m => m.PdfSha256 == syntheticSession.PdfSha256),
            "Publication, markers and dependents rolled back");

        // Exercise the writer's failure/rollback path after both SaveChanges calls.
        try
        {
            await writer.VerifyAndRollbackAsync(syntheticDraft, syntheticSession,
                _ => throw new TestRollbackException());
            throw new InvalidOperationException("Injected failure did not propagate.");
        }
        catch (TestRollbackException) { }
        Check(!await db.Magazines.AnyAsync(m => m.PdfFilePath == syntheticSession.StorageKey) &&
            !await db.InTextCitationMarkers.AnyAsync(m => m.PdfSha256 == syntheticSession.PdfSha256),
            "Injected post-persistence failure rolls back publication and citations");
        Check(await db.ArticleCitations.CountAsync() == before, "Legacy citation edges unchanged after rollback");
        Console.WriteLine("DB13 CITATION PERSISTENCE SELF-TEST: PASS");
    }

    private sealed class TestRollbackException : Exception { }

    private static void Reject(Action action, string name)
    {
        try { action(); }
        catch (ArgumentException) { Console.WriteLine("PASS: " + name + " rejected"); return; }
        throw new InvalidOperationException(name + " was not rejected.");
    }

    private static async Task SqlReject(Func<Task> action, int number, string name)
    {
        try { await action(); }
        catch (SqlException ex) when (ex.Number == number && ex.Message.Contains(name, StringComparison.Ordinal))
        { Console.WriteLine("PASS: SQL rejected " + name); return; }
        throw new InvalidOperationException("SQL failed to reject " + name);
    }

    private static void Check(bool value, string name)
    {
        if (!value) throw new InvalidOperationException("FAIL: " + name);
        Console.WriteLine("PASS: " + name);
    }

    private static (StoredReviewSession, ReviewedImportDraft) Synthetic()
    {
        string hash = Guid.NewGuid().ToString("N") + Guid.NewGuid().ToString("N");
        object Ref(int n) => new { ref_no = n };
        object Label(string label, int ri, int n) =>
            new { SourceReferenceLabel = label, ReferenceIndex = ri, ReferenceNumber = n };
        object Target(string label, int? ri, int? n, string resolution) =>
            new { SourceReferenceLabel = label, ReferenceIndex = ri, ReferenceNumber = n, Resolution = resolution };
        object Marker(char id, int page, string status, object[] targets) => new
        {
            MarkerId = new string(id, 32), PdfPage = page, RawMarker = "test", Style = "numeric_superscript",
            BBox = new[] { 10m, 20m, 30m, 40m },
            PageGeometry = new { CoordinateSystem = "pymupdf-unrotated-page-points",
                PageWidth = 600m, PageHeight = 800m, Rotation = 0, CropBox = new[] { 0m, 0m, 600m, 800m } },
            ReferenceTargets = targets, ReviewStatus = status,
            ReviewReasons = status == "needs_review" ? new[] { "synthetic_unresolved" } : Array.Empty<string>()
        };
        var extraction = JsonSerializer.SerializeToElement(new
        {
            Magazine = new { Name = "Synthetic rollback only" }, TotalArticlesExtracted = 2,
            Articles = new[]
            {
                new { Title = "Source A", ArticleReferences = new[] { Ref(1), Ref(2), Ref(3) } },
                new { Title = "Source B", ArticleReferences = new[] { Ref(1) } }
            },
            InTextCitationAnalysis = new
            {
                Version = "V19.8", PdfSha256 = hash, BaselineMatchesTestedVersion = true,
                PublicationSupportedForPilot = true, Status = "unverified_candidates",
                ReferenceIndexConvention = "zero-based index in returned ArticleReferences array",
                Summary = new { DetectedMarkers = 2, MappedCandidateMarkers = 1, NeedsReviewMarkers = 1, MappedCandidateMentions = 1 },
                Articles = new[]
                {
                    new { ArticleIndex = 0, Title = "Source A", ReadingPages = new[] { 1 },
                        SourceLabelMap = new[] { Label("1",0,1), Label("A1",1,2), Label("A2",2,3) },
                        Markers = new[] { Marker('a', 1, "needs_review", new[] {
                            Target("1",0,1,"unique_local_reference"), Target("A1",1,2,"unique_local_reference"),
                            Target("A2",2,3,"unique_local_reference"), Target("99",null,99,"missing_local_reference") }) } },
                    new { ArticleIndex = 1, Title = "Source B", ReadingPages = new[] { 2 },
                        SourceLabelMap = new[] { Label("1",0,1) },
                        Markers = new[] { Marker('b',2,"mapped_candidate", new[] { Target("1",0,1,"unique_local_reference") }) } }
                }
            }
        });
        ReviewedReferenceDraft R(int n, string status, int i) =>
            new(n, "Synthetic bibliography " + n, Array.Empty<string>(), null, null, null, status, i);
        var authors = new[] { new ReviewedAuthorDraft("Synthetic rollback author") };
        var draft = new ReviewedImportDraft("DB13 rollback " + hash, null, null, 2026, 1, 1,
            "Magazine", new StoredPdfEvidence(hash + ".pdf", 2), true, true, new[]
            {
                new ReviewedArticleDraft("Source B",2,2,"Reviewed",authors,new[] { R(1,"Reviewed",0) },1),
                new ReviewedArticleDraft("Source A",1,1,"Reviewed",authors,new[] {
                    R(7,"Reviewed",2), R(2,"Rejected",1), R(1,"Reviewed",0) },0)
            });
        return (new StoredReviewSession(Guid.NewGuid(), draft.Pdf.StorageKey, hash, 2, 1,
            DateTimeOffset.UtcNow, extraction), draft);
    }
}
