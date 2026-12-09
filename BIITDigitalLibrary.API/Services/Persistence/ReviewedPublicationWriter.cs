using System.Data;
using System.Globalization;
using BIITDigitalLibrary.API.Data;
using BIITDigitalLibrary.API.Models;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Services.Persistence;

// Isolated implementation candidate. No DI registration or controller calls this service.
// Deliberately refuses the authoritative database even if called by future test code.
internal sealed class ReviewedPublicationWriter(ApplicationDbContext db, IWebHostEnvironment env)
{
    internal async Task<ImportReceipt> SaveAsync(ReviewedImportDraft draft, CancellationToken ct = default)
    {
        if (!env.IsDevelopment()) throw new InvalidOperationException("Persistence pilot is development-only.");
        var issues = ReviewedImportValidator.Validate(draft);
        if (issues.Count != 0) throw new ArgumentException(string.Join("\n", issues));
        if (!string.Equals(db.Database.GetDbConnection().Database, "BIITDigitalLibraryDB_Test", StringComparison.OrdinalIgnoreCase))
            throw new InvalidOperationException("Persistence pilot refuses any database except BIITDigitalLibraryDB_Test.");
        if (db.ChangeTracker.HasChanges()) throw new InvalidOperationException("A clean DbContext is required.");
        await db.Database.OpenConnectionAsync(ct);
        try
        {
            // Verify the active SQL database after opening the actual connection.
            if (!string.Equals(db.Database.GetDbConnection().Database, "BIITDigitalLibraryDB_Test", StringComparison.OrdinalIgnoreCase))
                throw new InvalidOperationException("Unexpected active database.");
            await using var tx = await db.Database.BeginTransactionAsync(IsolationLevel.Serializable, ct);
            try
            {
                var name = draft.Name.Trim();
                var key = draft.Pdf.StorageKey;
                // Conservative issue duplicate guard; serializable transaction prevents a concurrent
                // import through this path from silently passing the same predicate.
                if (await db.Magazines.AnyAsync(m => m.PdfFilePath == key ||
                    (m.Name == name && m.Year == draft.Year && m.Volume == draft.Volume && m.Issue == draft.Issue), ct))
                    throw new InvalidOperationException("Duplicate PDF key or publication issue; review existing records.");
                var magazine = new Magazine { Name = name, Publisher = Clean(draft.Publisher), Editor = Clean(draft.Editor),
                    Year = draft.Year, Volume = draft.Volume, Issue = draft.Issue, PdfFilePath = key };
                int articles = 0, authorEntries = 0, references = 0;
                foreach (var a in draft.Articles.Where(a => a.Status == "Reviewed"))
                {
                    var article = new Article { Title = a.Title.Trim(), ArticlePageRange = new ArticlePageRange
                        { PdfPageStart = a.PdfPageStart, PdfPageEnd = a.PdfPageEnd } };
                    magazine.Articles.Add(article); articles++;
                    for (int i = 0; i < a.Authors.Count; i++)
                    {
                        var input = a.Authors[i]; Author author;
                        if (input.VerifiedExistingAuthorId is int id)
                        {
                            author = await db.Authors.SingleOrDefaultAsync(x => x.Aid == id, ct)
                                ?? throw new InvalidOperationException("Verified existing author ID not found.");
                            if (!string.Equals(author.Name.Trim(), input.Name.Trim(), StringComparison.Ordinal))
                                throw new InvalidOperationException("Existing author name must agree with the reviewed name.");
                        }
                        else
                        {
                            // Do NOT merge authors merely because names are equal. Explicit identity review is separate.
                            author = new Author { Name = input.Name.Trim() };
                        }
                        article.AuthorArticles.Add(new AuthorArticle { AidNavigation = author, AuthorOrder = i + 1 });
                        authorEntries++;
                    }
                    foreach (var r in a.References.Where(r => r.Status == "Reviewed"))
                    {
                        var reference = new BibliographicReference { ReferenceNumber = r.ReferenceNumber,
                            Title = Clean(r.Title), Year = r.Year, PageStart = r.PageFrom?.ToString(CultureInfo.InvariantCulture),
                            PageEnd = r.PageTo?.ToString(CultureInfo.InvariantCulture), ReviewStatus = "Pending" };
                        for (int i = 0; i < r.Authors.Count; i++)
                            reference.ReferenceAuthors.Add(new BibliographicReferenceAuthor { AuthorName = r.Authors[i].Trim(), AuthorOrder = i + 1 });
                        article.SourceReferences.Add(reference); references++;
                    }
                }
                db.Magazines.Add(magazine);
                await db.SaveChangesAsync(ct);
                await tx.CommitAsync(ct);
                return new ImportReceipt(magazine.Mid, articles, authorEntries, references);
            }
            catch
            {
                await tx.RollbackAsync(CancellationToken.None);
                db.ChangeTracker.Clear();
                throw;
            }
        }
        finally { await db.Database.CloseConnectionAsync(); }
    }
    private static string? Clean(string? value) => string.IsNullOrWhiteSpace(value) ? null : value.Trim();
}
