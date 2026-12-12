using Microsoft.AspNetCore.Authorization;
using BIITDigitalLibrary.API.Data;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;
using System.Text.RegularExpressions;

namespace BIITDigitalLibrary.API.Controllers;

[ApiController]
[Authorize(Roles = "Student,Librarian")]
[Route("api/[controller]")]
public sealed class PublicationsController(
    ApplicationDbContext db,
    IConfiguration configuration,
    IWebHostEnvironment environment) : ControllerBase
{
    [HttpGet("{articleId:int}")]
    public async Task<IActionResult> GetPublication(
        int articleId,
        CancellationToken cancellationToken)
    {
        var article = await db.Articles
            .AsNoTracking()
            .Where(a => a.Arid == articleId)
            .Select(a => new
            {
                ArticleId = a.Arid,
                MagazineId = a.Mid,
                a.Title,
                a.Topic,
                a.DOI,
                a.CitationCount,
                a.AreaId,

                Area = a.Area == null
                    ? null
                    : a.Area.Name,

                Magazine = a.MidNavigation.Name,
                a.MidNavigation.Publisher,
                a.MidNavigation.Year,
                a.MidNavigation.Volume,
                a.MidNavigation.Issue,

                Authors = a.AuthorArticles
                    .OrderBy(aa => aa.AuthorOrder)
                    .Select(aa => new
                    {
                        AuthorId = aa.Aid,
                        Name = aa.AidNavigation.Name
                    })
                    .ToList(),

                PdfPageStart = a.ArticlePageRange == null
                    ? (int?)null
                    : a.ArticlePageRange.PdfPageStart,

                PdfPageEnd = a.ArticlePageRange == null
                    ? (int?)null
                    : a.ArticlePageRange.PdfPageEnd,

                StorageKey = a.MidNavigation.PdfFilePath
            })
            .SingleOrDefaultAsync(cancellationToken);

        if (article == null)
        {
            return NotFound(new
            {
                Message = "Publication not found."
            });
        }

        var pdfAvailable =
            TryResolvePdf(article.StorageKey, out _) &&
            article.PdfPageStart.HasValue &&
            article.PdfPageEnd.HasValue;

        return Ok(new
        {
            article.ArticleId,
            article.MagazineId,
            article.Title,
            article.Topic,
            article.DOI,
            article.CitationCount,
            article.AreaId,
            article.Area,
            article.Magazine,
            article.Publisher,
            article.Year,
            article.Volume,
            article.Issue,
            article.Authors,
            article.PdfPageStart,
            article.PdfPageEnd,
            PdfAvailable = pdfAvailable,

            PdfUrl = pdfAvailable
                ? $"/api/Publications/{articleId}/pdf"
                : null
        });
    }

    [HttpGet("{articleId:int}/pdf")]
    [HttpHead("{articleId:int}/pdf")]
    public async Task<IActionResult> GetPdf(
        int articleId,
        CancellationToken cancellationToken)
    {
        var article = await db.Articles
            .AsNoTracking()
            .Where(a => a.Arid == articleId)
            .Select(a => new
            {
                StorageKey = a.MidNavigation.PdfFilePath
            })
            .SingleOrDefaultAsync(cancellationToken);

        if (article == null)
        {
            return NotFound(new
            {
                Message = "Publication not found."
            });
        }

        if (!TryResolvePdf(article.StorageKey, out var path))
        {
            return NotFound(new
            {
                Message = "PDF is unavailable."
            });
        }

        Response.Headers["X-Content-Type-Options"] =
            "nosniff";

        Response.Headers["Content-Disposition"] =
            "inline";

        Response.Headers["Cache-Control"] =
            "private, no-store";

        return PhysicalFile(
            path,
            "application/pdf",
            enableRangeProcessing: true);
    }

    private bool TryResolvePdf(
        string? storageKey,
        out string path)
    {
        path = string.Empty;

        // Restrict this implementation to the current
        // development and test-storage environment.

        if (!environment.IsDevelopment() ||
            !configuration.GetValue<bool>(
                "ReviewIntegration:Enabled") ||
            !string.Equals(
                db.Database.GetDbConnection().Database,
                "BIITDigitalLibraryDB_Test",
                StringComparison.OrdinalIgnoreCase))
        {
            return false;
        }

        // Accept only server-generated SHA-256 PDF keys.
        // Never accept arbitrary filesystem paths.

        if (string.IsNullOrWhiteSpace(storageKey) ||
            !Regex.IsMatch(
                storageKey,
                @"\A[a-f0-9]{64}\.pdf\z",
                RegexOptions.CultureInvariant))
        {
            return false;
        }

        var root = configuration[
            "ReviewIntegration:StorageRoot"];

        if (string.IsNullOrWhiteSpace(root) ||
            !Path.IsPathFullyQualified(root))
        {
            return false;
        }

        var pdfDirectory = Path.GetFullPath(
            Path.Combine(root, "PDFs"));

        path = Path.Combine(
            pdfDirectory,
            storageKey);

        return System.IO.File.Exists(path);
    }
}
