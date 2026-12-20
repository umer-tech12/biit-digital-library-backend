using System.Globalization;
using System.Text.Json;
using BIITDigitalLibrary.API.Models;
using BIITDigitalLibrary.API.Services.Review;

namespace BIITDigitalLibrary.API.Services.Persistence;

// Reads only the original SERVER-STORED parser output, never client marker geometry.
// The resulting entities are transient until the reviewed publication transaction saves them.
internal static class CitationImportMapper
{
    internal static Dictionary<int, List<InTextCitationMarker>> Build(
        StoredReviewSession session, ReviewedImportDraft draft)
    {
        Require(draft.MetadataReviewed && draft.ReviewCompleted, "Completed metadata review is required.");
        Require(Hex(session.PdfSha256, 64) &&
            session.StorageKey == session.PdfSha256 + ".pdf" &&
            session.StorageKey == draft.Pdf.StorageKey &&
            session.PdfPageCount == draft.Pdf.PageCount && session.PdfPageCount > 0 &&
            session.PdfFileSizeBytes > 0, "Citation PDF evidence mismatch.");
        try { return BuildCore(session, draft); }
        catch (Exception ex) when (ex is KeyNotFoundException or InvalidOperationException
            or FormatException or OverflowException or JsonException)
        {
            throw new ArgumentException("Malformed original citation analysis.", ex);
        }
    }

    private static Dictionary<int, List<InTextCitationMarker>> BuildCore(
        StoredReviewSession session, ReviewedImportDraft draft)
    {
        var original = session.OriginalExtraction.GetProperty("Articles");
        var analysis = session.OriginalExtraction.GetProperty("InTextCitationAnalysis");
        Require(Text(analysis, "Version", 32) == "V19.8", "V19.8 citation extraction is required.");
        Require(Text(analysis, "PdfSha256", 64) == session.PdfSha256, "Parser PDF fingerprint mismatch.");
        Require(analysis.GetProperty("BaselineMatchesTestedVersion").GetBoolean(),
            "Parser baseline is not verified.");
        Require(analysis.GetProperty("PublicationSupportedForPilot").GetBoolean() &&
            Text(analysis, "Status", 100) == "unverified_candidates", "Unsupported citation layout.");
        Require(Text(analysis, "ReferenceIndexConvention", 120) is
            "zero-based index in original ArticleReferences array" or
            "zero-based index in returned ArticleReferences array" or
            "zero-based index in returned ArticleReferences array (after any audited repair)",
            "Unknown citation reference index convention.");
        int count = original.GetArrayLength();
        Require(session.OriginalExtraction.GetProperty("TotalArticlesExtracted").GetInt32() == count &&
            draft.Articles.Count == count, "Every original article needs a disposition.");
        var reviewed = new Dictionary<int, ReviewedArticleDraft>();
        foreach (var a in draft.Articles)
        {
            int ai = a.OriginalIndex ?? -1;
            Require(ai >= 0 && ai < count && reviewed.TryAdd(ai, a), "Invalid reviewed article index.");
            Require(a.Status is "Reviewed" or "Rejected", "Unresolved article disposition.");
            if (a.Status == "Rejected") continue;
            var refs = original[ai].GetProperty("ArticleReferences");
            Require(a.References.Count == refs.GetArrayLength(), "Every original reference needs a disposition.");
            var seen = new HashSet<int>();
            foreach (var r in a.References)
            {
                int ri = r.OriginalIndex ?? -1;
                Require(ri >= 0 && ri < refs.GetArrayLength() && seen.Add(ri),
                    "Invalid reviewed reference index.");
                Require(r.Status is "Reviewed" or "Rejected", "Unresolved reference disposition.");
            }
        }

        var blocks = analysis.GetProperty("Articles");
        Require(blocks.GetArrayLength() == count, "Citation coverage does not match extraction articles.");
        var result = new Dictionary<int, List<InTextCitationMarker>>();
        var allIds = new HashSet<string>(StringComparer.Ordinal);
        var seenBlocks = new HashSet<int>();
        int detected = 0, mapped = 0, needsReview = 0, mappedMentions = 0;
        foreach (var block in blocks.EnumerateArray())
        {
            int ai = block.GetProperty("ArticleIndex").GetInt32();
            Require(ai >= 0 && ai < count && seenBlocks.Add(ai), "Invalid citation article ownership.");
            var a = original[ai];
            var references = a.GetProperty("ArticleReferences");
            var decision = reviewed[ai];
            Require(block.GetProperty("Title").GetString() == a.GetProperty("Title").GetString(),
                "Citation article title does not match original extraction.");
            var readingPages = new HashSet<int>();
            foreach (var p in block.GetProperty("ReadingPages").EnumerateArray())
            {
                int page = p.GetInt32();
                Require(page >= 1 && page <= session.PdfPageCount && readingPages.Add(page),
                    "Invalid citation reading page.");
            }
            var labels = new Dictionary<string, HashSet<int>>(StringComparer.Ordinal);
            foreach (var row in block.GetProperty("SourceLabelMap").EnumerateArray())
            {
                var label = Text(row, "SourceReferenceLabel", 64);
                int ri = row.GetProperty("ReferenceIndex").GetInt32();
                int n = row.GetProperty("ReferenceNumber").GetInt32();
                Require(ri >= 0 && ri < references.GetArrayLength() && n > 0 &&
                    Number(references[ri], "ref_no") == n, "Invalid source label inventory.");
                if (!labels.TryGetValue(label, out var indices))
                    labels[label] = indices = new HashSet<int>();
                Require(indices.Add(ri), "Duplicate source label mapping.");
            }

            var markers = new List<InTextCitationMarker>();
            foreach (var m in block.GetProperty("Markers").EnumerateArray())
            {
                var id = Text(m, "MarkerId", 32);
                Require(Hex(id, 32) && allIds.Add(id), "Invalid or duplicate parser marker ID.");
                int page = m.GetProperty("PdfPage").GetInt32();
                Require(readingPages.Contains(page), "Marker outside its source article reading pages.");
                if (decision.Status == "Reviewed")
                {
                    Require(page >= decision.PdfPageStart && page <= decision.PdfPageEnd,
                        "Marker outside reviewed physical page range; resolve article ownership first.");
                    Require(!draft.Articles.Any(other => other.OriginalIndex != ai && other.Status == "Reviewed" &&
                        page >= other.PdfPageStart && page <= other.PdfPageEnd),
                        "Marker page has overlapping reviewed article owners.");
                }
                var status = Text(m, "ReviewStatus", 20);
                Require(status is "mapped_candidate" or "needs_review", "Invalid parser candidate status.");
                var reasons = m.GetProperty("ReviewReasons");
                Require(reasons.ValueKind == JsonValueKind.Array &&
                    reasons.EnumerateArray().All(r => r.ValueKind == JsonValueKind.String),
                    "Invalid marker review reasons.");
                var g = m.GetProperty("PageGeometry");
                var bbox = Box(m.GetProperty("BBox"));
                var crop = Box(g.GetProperty("CropBox"));
                var w = Coordinate(g.GetProperty("PageWidth"));
                var h = Coordinate(g.GetProperty("PageHeight"));
                int rotation = g.GetProperty("Rotation").GetInt32();
                Require(Text(g, "CoordinateSystem", 64) == "pymupdf-unrotated-page-points" &&
                    w > 0 && h > 0 && bbox[0] >= 0 && bbox[1] >= 0 &&
                    bbox[2] > bbox[0] && bbox[3] > bbox[1] && bbox[2] <= w && bbox[3] <= h &&
                    crop[2] > crop[0] && crop[3] > crop[1] &&
                    rotation is 0 or 90 or 180 or 270, "Invalid marker geometry.");

                var marker = new InTextCitationMarker
                {
                    ParserMarkerId = id, ParserVersion = "V19.8", PdfSha256 = session.PdfSha256,
                    PdfPage = page, RawMarker = Text(m, "RawMarker", int.MaxValue),
                    Style = Text(m, "Style", 64),
                    CoordinateSystem = "pymupdf-unrotated-page-points",
                    X0 = bbox[0], Y0 = bbox[1], X1 = bbox[2], Y1 = bbox[3],
                    PageWidth = w, PageHeight = h, Rotation = rotation,
                    CropX0 = crop[0], CropY0 = crop[1], CropX1 = crop[2], CropY1 = crop[3],
                    CandidateStatus = status, ReviewReasonsJson = reasons.GetRawText(),
                    ReviewStatus = "Pending"
                };
                int order = 0;
                foreach (var t in m.GetProperty("ReferenceTargets").EnumerateArray())
                {
                    int? ri = Number(t, "ReferenceIndex");
                    int? n = Number(t, "ReferenceNumber");
                    // The inherited CACM branch emits numeric references without SourceReferenceLabel.
                    string label = t.TryGetProperty("SourceReferenceLabel", out _)
                        ? Text(t, "SourceReferenceLabel", 64)
                        : n?.ToString(CultureInfo.InvariantCulture)
                            ?? throw new ArgumentException("Missing citation source label.");
                    Require(n is null or > 0, "Invalid parser reference number.");
                    var resolution = Text(t, "Resolution", 32);
                    labels.TryGetValue(label, out var indices);
                    int matches = indices?.Count ?? 0;
                    bool valid = resolution switch
                    {
                        "unique_local_reference" => matches == 1 && ri is int index &&
                            index >= 0 && index < references.GetArrayLength() &&
                            indices!.Contains(index) && n.HasValue &&
                            Number(references[index], "ref_no") == n,
                        "ambiguous_local_reference" => matches > 1 && ri is null,
                        "missing_local_reference" => matches == 0 && ri is null,
                        _ => false
                    };
                    Require(valid, "Parser reference target does not match source label inventory.");
                    Require(status != "mapped_candidate" || resolution == "unique_local_reference",
                        "Mapped marker contains unresolved reference.");
                    marker.Mentions.Add(new InTextCitationMention
                    {
                        MentionOrder = ++order, SourceReferenceLabel = label,
                        ParserReferenceIndex = ri, ParserReferenceNumber = n,
                        ParserResolution = resolution, ReviewStatus = "Pending"
                    });
                }
                Require(order > 0, "A citation marker must contain at least one mention.");
                detected++;
                if (status == "mapped_candidate") { mapped++; mappedMentions += order; }
                else needsReview++;
                if (decision.Status == "Reviewed") markers.Add(marker);
            }
            if (decision.Status == "Reviewed") result.Add(ai, markers);
        }
        var summary = analysis.GetProperty("Summary");
        Require(summary.GetProperty("DetectedMarkers").GetInt32() == detected &&
            summary.GetProperty("MappedCandidateMarkers").GetInt32() == mapped &&
            summary.GetProperty("NeedsReviewMarkers").GetInt32() == needsReview &&
            summary.GetProperty("MappedCandidateMentions").GetInt32() == mappedMentions,
            "Citation summary does not match source candidates.");
        return result;
    }

    private static decimal Coordinate(JsonElement e)
    {
        decimal v = e.GetDecimal();
        Require(v >= -99999999.9999m && v <= 99999999.9999m &&
            decimal.Round(v, 4) == v, "Coordinate cannot be stored losslessly.");
        return v;
    }
    private static decimal[] Box(JsonElement e)
    {
        Require(e.GetArrayLength() == 4, "Invalid bounding box.");
        return e.EnumerateArray().Select(Coordinate).ToArray();
    }
    private static int? Number(JsonElement e, string name)
    {
        var value = e.GetProperty(name);
        return value.ValueKind == JsonValueKind.Null ? null : value.GetInt32();
    }
    private static string Text(JsonElement e, string name, int max)
    {
        string? s = e.GetProperty(name).GetString();
        Require(!string.IsNullOrWhiteSpace(s) && s.Length <= max, "Invalid citation text: " + name);
        return s!;
    }
    private static bool Hex(string s, int n) => s.Length == n &&
        s.All(c => c is >= '0' and <= '9' or >= 'a' and <= 'f');
    private static void Require(bool condition, string message)
    {
        if (!condition) throw new ArgumentException(message);
    }
}
