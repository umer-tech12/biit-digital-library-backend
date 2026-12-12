using Microsoft.AspNetCore.Authorization;
using System.Net;
using System.Text;
using System.Data;
using BIITDigitalLibrary.API.Data;
using BIITDigitalLibrary.API.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Controllers;

[ApiController]
[Authorize(Roles = "Student,Librarian")]
[Route("api/[controller]")]
public sealed class CitationsController(
    ApplicationDbContext db,
    IWebHostEnvironment environment,
    IConfiguration configuration) : ControllerBase
{
    private bool CanModify()
    {
        var ip = HttpContext.Connection.RemoteIpAddress;

        return environment.IsDevelopment()
            && configuration.GetValue<bool>(
                "ReviewIntegration:Enabled")
            && configuration.GetValue<bool>(
                "ReviewIntegration:AllowTestImport")
            && ip != null
            && IPAddress.IsLoopback(
                ip.IsIPv4MappedToIPv6 ? ip.MapToIPv4() : ip)
            && string.Equals(
                db.Database.GetDbConnection().Database,
                "BIITDigitalLibraryDB_Test",
                StringComparison.OrdinalIgnoreCase);
    }

    private static string Normalize(string? value)
    {
        if (string.IsNullOrWhiteSpace(value))
            return "";

        return new string(value
            .Normalize(NormalizationForm.FormKC)
            .ToLowerInvariant()
            .Where(char.IsLetterOrDigit)
            .ToArray());
    }

    private static string NormalizeDoi(string? value)
    {
        return (value ?? "")
            .Trim()
            .ToLowerInvariant()
            .Replace("https://doi.org/", "")
            .Replace("http://doi.org/", "")
            .Replace("http://dx.doi.org/", "")
            .Replace("https://dx.doi.org/", "")
            .Trim();
    }

    [Authorize(Roles = "Librarian")]
    [HttpGet("matches")]
    public async Task<IActionResult> GetMatches(
        CancellationToken ct)
    {
        if (!CanModify())
            return NotFound();

        var references = await db.BibliographicReferences
            .AsNoTracking()
            .Where(r => r.ReviewStatus == "Pending"
                     || r.ReviewStatus == "Unmatched")
            .Select(r => new
            {
                r.ReferenceId,
                r.SourceArticleId,
                SourceTitle = r.SourceArticle.Title,
                r.Title,
                r.DOI,
                r.Year,
                r.ReviewStatus
            })
            .ToListAsync(ct);

        var articles = await db.Articles
            .AsNoTracking()
            .Select(a => new
            {
                ArticleId = a.Arid,
                a.Title,
                a.DOI,
                Year = a.MidNavigation.Year
            })
            .ToListAsync(ct);

        var results = references.Select(r =>
        {
            var doi = NormalizeDoi(r.DOI);
            var title = Normalize(r.Title);

            var candidates = articles
                .Where(a =>
                    a.ArticleId != r.SourceArticleId &&
                    (
                        (doi != "" &&
                         NormalizeDoi(a.DOI) == doi)
                        ||
                        (title != "" &&
                         Normalize(a.Title) == title &&
                         (!r.Year.HasValue ||
                          r.Year == a.Year) &&
                         (doi == "" ||
                          NormalizeDoi(a.DOI) == "" ||
                          NormalizeDoi(a.DOI) == doi))
                    ))
                .Select(a => new
                {
                    a.ArticleId,
                    a.Title,
                    a.Year,
                    MatchType = doi != "" &&
                        NormalizeDoi(a.DOI) == doi
                        ? "DOI" : "Title"
                })
                .ToList();

            return new
            {
                r.ReferenceId,
                r.SourceArticleId,
                r.SourceTitle,
                ReferenceTitle = r.Title,
                r.Year,
                r.ReviewStatus,
                Status = candidates.Count == 0
                    ? "Unmatched"
                    : candidates.Count == 1
                        ? "Candidate"
                        : "Ambiguous",
                Candidates = candidates
            };
        }).ToList();

        return Ok(new
        {
            TotalReferences = results.Count,
            MatchedCandidates = results.Count(
                r => r.Status == "Candidate"),
            Ambiguous = results.Count(
                r => r.Status == "Ambiguous"),
            Unmatched = results.Count(
                r => r.Status == "Unmatched"),
            References = results
        });
    }

    public sealed record ConfirmMatchRequest(
        int ArticleId,
        bool Confirmed);

    [Authorize(Roles = "Librarian")]
    [HttpPost("references/{referenceId:int}/confirm")]
    public async Task<IActionResult> ConfirmMatch(
        int referenceId,
        ConfirmMatchRequest request,
        CancellationToken ct)
    {
        if (!CanModify())
            return NotFound();

        if (!request.Confirmed)
            return BadRequest(new
            {
                Message = "Explicit confirmation is required."
            });

        await using var transaction =
            await db.Database.BeginTransactionAsync(
                IsolationLevel.Serializable, ct);

        var reference = await db.BibliographicReferences
            .SingleOrDefaultAsync(
                r => r.ReferenceId == referenceId, ct);

        if (reference == null)
            return NotFound();

        if (reference.ReviewStatus == "Rejected")
            return BadRequest(new
            {
                Message = "Rejected reference cannot be matched."
            });

        if (reference.SourceArticleId == request.ArticleId)
            return BadRequest(new
            {
                Message = "An article cannot cite itself."
            });

        var target = await db.Articles
            .AsNoTracking()
            .Where(a => a.Arid == request.ArticleId)
            .Select(a => new
            {
                a.Arid,
                a.Title,
                a.DOI,
                a.MidNavigation.Year
            })
            .SingleOrDefaultAsync(ct);

        if (target == null)
            return NotFound();

        var doi = NormalizeDoi(reference.DOI);

        var doiMatch = doi != "" &&
            doi == NormalizeDoi(target.DOI);

        var title = Normalize(reference.Title);

        var titleMatch = title != "" &&
            title == Normalize(target.Title) &&
            (!reference.Year.HasValue ||
             reference.Year == target.Year) &&
            (doi == "" ||
             NormalizeDoi(target.DOI) == "" ||
             doiMatch);

        if (!doiMatch && !titleMatch)
            return BadRequest(new
            {
                Message = "Publication identity does not match."
            });

        if (reference.ReviewStatus == "Confirmed" &&
            reference.MatchedArticleId != request.ArticleId)
            return Conflict(new
            {
                Message = "Reference is already confirmed."
            });

        reference.MatchedArticleId = request.ArticleId;
        reference.ReviewStatus = "Confirmed";

        var exists = await db.ArticleCitations.AnyAsync(
            c => c.CitingArticleId == reference.SourceArticleId
              && c.CitedArticleId == request.ArticleId,
            ct);

        if (!exists)
        {
            db.ArticleCitations.Add(new ArticleCitation
            {
                CitingArticleId = reference.SourceArticleId,
                CitedArticleId = request.ArticleId
            });
        }

        await db.SaveChangesAsync(ct);
        await transaction.CommitAsync(ct);

        var count = await db.ArticleCitations.CountAsync(
            c => c.CitedArticleId == request.ArticleId, ct);

        return Ok(new
        {
            Message = "Reference match confirmed.",
            ReferenceId = referenceId,
            CitedArticleId = request.ArticleId,
            CitationCreated = !exists,
            CitationCount = count
        });
    }

    [HttpGet("publications/{articleId:int}")]
    public async Task<IActionResult> GetCitingPublications(
        int articleId,
        CancellationToken ct)
    {
        if (!await db.Articles.AnyAsync(
            a => a.Arid == articleId, ct))
            return NotFound();

        var publications = await db.ArticleCitations
            .AsNoTracking()
            .Where(c => c.CitedArticleId == articleId)
            .Select(c => new
            {
                ArticleId = c.CitingArticleId,
                c.CitingArticle.Title,
                Magazine = c.CitingArticle.MidNavigation.Name,
                Year = c.CitingArticle.MidNavigation.Year,
                Authors = c.CitingArticle.AuthorArticles
                    .OrderBy(a => a.AuthorOrder)
                    .Select(a => a.AidNavigation.Name)
                    .ToList()
            })
            .ToListAsync(ct);

        return Ok(new
        {
            ArticleId = articleId,
            CitationCount = publications.Count,
            CitingPublications = publications
        });
    }

    [HttpGet("most-cited-authors")]
    public async Task<IActionResult> GetMostCitedAuthors(
        CancellationToken ct)
    {
        var rows = await db.AuthorArticles
            .AsNoTracking()
            .Select(a => new
            {
                AuthorId = a.Aid,
                Name = a.AidNavigation.Name,
                ArticleId = a.Arid
            })
            .ToListAsync(ct);

        var citations = await db.ArticleCitations
            .AsNoTracking()
            .Select(c => new
            {
                c.CitedArticleId,
                c.CitingArticleId
            })
            .ToListAsync(ct);

        var lookup = citations.ToLookup(
            c => c.CitedArticleId);

        var authors = rows
            .GroupBy(a => new { a.AuthorId, a.Name })
            .Select(g => new
            {
                g.Key.AuthorId,
                g.Key.Name,
                PublicationCount = g
                    .Select(a => a.ArticleId)
                    .Distinct().Count(),
                CitationCount = g
                    .Select(a => a.ArticleId)
                    .Distinct()
                    .Sum(id => lookup[id].Count())
            })
            .Where(a => a.CitationCount > 0)
            .OrderByDescending(a => a.CitationCount)
            .ThenBy(a => a.Name)
            .Take(50)
            .ToList();

        return Ok(new
        {
            TotalAuthors = authors.Count,
            Authors = authors
        });
    }
}
