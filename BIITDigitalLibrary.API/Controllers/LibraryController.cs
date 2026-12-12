using Microsoft.AspNetCore.Authorization;
using BIITDigitalLibrary.API.Data;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Controllers;

[ApiController]
[Authorize(Roles = "Student,Librarian")]
[Route("api/[controller]")]
public sealed class LibraryController(
    ApplicationDbContext db) : ControllerBase
{
    [HttpGet("summary")]
    public async Task<IActionResult> GetSummary(CancellationToken ct)
    {
        return Ok(new
        {
            Publications = await db.Magazines.CountAsync(ct),
            Articles = await db.Articles.CountAsync(ct),
            AuthorRecords = await db.Authors.CountAsync(ct),
            References = await db.BibliographicReferences.CountAsync(ct),
            ConfirmedReferences = await db.BibliographicReferences
                .CountAsync(r => r.ReviewStatus == "Confirmed", ct),
            PendingReferences = await db.BibliographicReferences
                .CountAsync(r => r.ReviewStatus == "Pending" ||
                                 r.ReviewStatus == "Unmatched", ct),
            RejectedReferences = await db.BibliographicReferences
                .CountAsync(r => r.ReviewStatus == "Rejected", ct),
            CitationLinks = await db.ArticleCitations.CountAsync(ct)
        });
    }

    [HttpGet("authors")]
    public async Task<IActionResult> GetAuthors(
        [FromQuery] string? q,
        [FromQuery] int page = 1,
        [FromQuery] int pageSize = 50,
        CancellationToken ct = default)
    {
        q = q?.Trim() ?? "";

        if (q.Length > 150 || page < 1 ||
            page > 10000 || pageSize < 1 || pageSize > 100)
            return BadRequest();

        var query = db.Authors.AsNoTracking();

        if (q.Length > 0)
            query = query.Where(a => a.Name.Contains(q));

        var authors = await query
            .Select(a => new
            {
                AuthorId = a.Aid,
                a.Name
            })
            .ToListAsync(ct);

        var links = await db.AuthorArticles
            .AsNoTracking()
            .Select(a => new
            {
                AuthorId = a.Aid,
                ArticleId = a.Arid
            })
            .ToListAsync(ct);

        var citations = await db.ArticleCitations
            .AsNoTracking()
            .Select(c => c.CitedArticleId)
            .ToListAsync(ct);

        var authorLookup = links.ToLookup(a => a.AuthorId);
        var citationLookup = citations.ToLookup(c => c);

        var results = authors.Select(a =>
        {
            var ids = authorLookup[a.AuthorId]
                .Select(x => x.ArticleId)
                .Distinct()
                .ToList();

            return new
            {
                a.AuthorId,
                a.Name,
                PublicationCount = ids.Count,
                CitationCount = ids.Sum(id => citationLookup[id].Count())
            };
        })
        .OrderByDescending(a => a.CitationCount)
        .ThenBy(a => a.Name)
        .ThenBy(a => a.AuthorId)
        .ToList();

        return Ok(new
        {
            TotalCount = results.Count,
            Page = page,
            PageSize = pageSize,
            Authors = results
                .Skip((page - 1) * pageSize)
                .Take(pageSize)
                .ToList()
        });
    }

    [HttpGet("authors/{authorId:int}")]
    public async Task<IActionResult> GetAuthor(
        int authorId,
        CancellationToken ct)
    {
        var author = await db.Authors
            .AsNoTracking()
            .Where(a => a.Aid == authorId)
            .Select(a => new
            {
                AuthorId = a.Aid,
                a.Name
            })
            .SingleOrDefaultAsync(ct);

        if (author == null)
            return NotFound();

        var articles = await db.Articles
            .AsNoTracking()
            .Where(a => a.AuthorArticles.Any(
                aa => aa.Aid == authorId))
            .OrderByDescending(a => a.CitationCount)
            .ThenBy(a => a.Title)
            .Select(a => new
            {
                ArticleId = a.Arid,
                a.Title,
                a.CitationCount,
                Magazine = a.MidNavigation.Name,
                a.MidNavigation.Year
            })
            .ToListAsync(ct);

        var ids = articles.Select(a => a.ArticleId).ToList();

        var citationCount = await db.ArticleCitations
            .CountAsync(c => ids.Contains(c.CitedArticleId), ct);

        return Ok(new
        {
            author.AuthorId,
            author.Name,
            PublicationCount = articles.Count,
            CitationCount = citationCount,
            Publications = articles
        });
    }
}
