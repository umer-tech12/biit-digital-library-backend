using Microsoft.AspNetCore.Authorization;
using BIITDigitalLibrary.API.Data;
using BIITDigitalLibrary.API.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Controllers;

[ApiController]
[Authorize(Roles = "Student,Librarian")]
[Route("api/[controller]")]
public sealed class SearchController(
    ApplicationDbContext db) : ControllerBase
{
    [HttpGet]
    public async Task<IActionResult> Search(
        [FromQuery] string? q,
        [FromQuery] string? title,
        [FromQuery] string? author,
        [FromQuery] int? areaId,
        [FromQuery] int? year,
        [FromQuery] string sort = "relevance",
        [FromQuery] int page = 1,
        [FromQuery] int pageSize = 20,
        CancellationToken cancellationToken = default)
    {
        q = q?.Trim() ?? "";
        title = title?.Trim() ?? "";
        author = author?.Trim() ?? "";

        if (q.Length > 500 ||
            title.Length > 500 ||
            author.Length > 150)
        {
            return BadRequest(new
            {
                Message = "Search text exceeds allowed length."
            });
        }

        if (page < 1 || page > 10000 ||
            pageSize < 1 || pageSize > 100)
        {
            return BadRequest(new
            {
                Message = "Invalid pagination parameters."
            });
        }

        if (areaId.HasValue && areaId.Value <= 0)
        {
            return BadRequest(new
            {
                Message = "Invalid area ID."
            });
        }

        if (year.HasValue &&
            (year.Value < 1000 || year.Value > 9999))
        {
            return BadRequest(new
            {
                Message = "Invalid publication year."
            });
        }

        sort = sort.Trim().ToLowerInvariant();

        if (sort != "relevance" &&
            sort != "citations" &&
            sort != "year" &&
            sort != "title")
        {
            return BadRequest(new
            {
                Message = "Unsupported sort option."
            });
        }

        IQueryable<Article> query =
            db.Articles.AsNoTracking();

        // Structured filters are combined using AND.

        if (title.Length > 0)
        {
            query = query.Where(a =>
                a.Title.Contains(title));
        }

        if (author.Length > 0)
        {
            query = query.Where(a =>
                a.AuthorArticles.Any(aa =>
                    aa.AidNavigation.Name.Contains(author)));
        }

        if (areaId.HasValue)
        {
            query = query.Where(a =>
                a.AreaId == areaId.Value);
        }

        if (year.HasValue)
        {
            query = query.Where(a =>
                a.MidNavigation.Year == year.Value);
        }

        // Interpret explicit numeric metadata queries.

        int? metadataYear = null;
        int? metadataVolume = null;
        int? metadataIssue = null;

        if (q.Length == 4 &&
            int.TryParse(q, out var parsedYear) &&
            parsedYear >= 1000 && parsedYear <= 9999)
        {
            metadataYear = parsedYear;
        }

        if (q.StartsWith("volume ",
                StringComparison.OrdinalIgnoreCase) &&
            int.TryParse(q[7..].Trim(), out var parsedVolume) &&
            parsedVolume > 0)
        {
            metadataVolume = parsedVolume;
        }

        if (q.StartsWith("issue ",
                StringComparison.OrdinalIgnoreCase) &&
            int.TryParse(q[6..].Trim(), out var parsedIssue) &&
            parsedIssue > 0)
        {
            metadataIssue = parsedIssue;
        }

        // General search across verified library data.

        if (q.Length > 0)
        {
            query = query.Where(a =>
                a.Title.Contains(q) ||

                a.MidNavigation.Name.Contains(q) ||

                (a.MidNavigation.Publisher != null &&
                    a.MidNavigation.Publisher.Contains(q)) ||

                (a.DOI != null && a.DOI.Contains(q)) ||

                (metadataYear.HasValue &&
                    a.MidNavigation.Year == metadataYear) ||

                (metadataVolume.HasValue &&
                    a.MidNavigation.Volume == metadataVolume) ||

                (metadataIssue.HasValue &&
                    a.MidNavigation.Issue == metadataIssue) ||

                a.AuthorArticles.Any(aa =>
                    aa.AidNavigation.Name.Contains(q)) ||

                (a.Topic != null &&
                    a.Topic.Contains(q)) ||

                (a.Area != null &&
                    a.Area.Name.Contains(q)) ||

                a.SourceReferences.Any(r =>
                    r.ReviewStatus == "Confirmed" &&
                    r.MatchedArticle != null &&
                    r.MatchedArticle.Title.Contains(q)) ||

                a.MatchedReferences.Any(r =>
                    r.ReviewStatus == "Confirmed" &&
                    r.SourceArticle.Title.Contains(q))
            );
        }

        // Exact includes direct title, author and publication metadata matches.
        // Filter-only browsing returns the matching records
        // in the exact results group.

        IQueryable<Article> exactQuery = query;
        IQueryable<Article> relatedQuery =
            query.Where(a => false);

        if (q.Length > 0)
        {
            exactQuery = query.Where(a =>
                a.Title.Contains(q) ||

                a.AuthorArticles.Any(aa =>
                    aa.AidNavigation.Name.Contains(q)) ||

                a.MidNavigation.Name.Contains(q) ||

                (a.MidNavigation.Publisher != null &&
                    a.MidNavigation.Publisher.Contains(q)) ||

                (a.DOI != null && a.DOI.Contains(q)) ||

                (metadataYear.HasValue &&
                    a.MidNavigation.Year == metadataYear) ||

                (metadataVolume.HasValue &&
                    a.MidNavigation.Volume == metadataVolume) ||

                (metadataIssue.HasValue &&
                    a.MidNavigation.Issue == metadataIssue));

            relatedQuery = query.Where(a =>
                !exactQuery.Any(e => e.Arid == a.Arid));
        }

        var exactCount = await exactQuery
            .CountAsync(cancellationToken);

        var relatedCount = await relatedQuery
            .CountAsync(cancellationToken);

        var skip = (page - 1) * pageSize;

        var exactResults = await SortArticles(
                exactQuery, sort, q)
            .Skip(skip)
            .Take(pageSize)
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
                    : a.ArticlePageRange.PdfPageEnd
            })
            .ToListAsync(cancellationToken);

        var relatedResults = await SortArticles(
                relatedQuery, sort, q)
            .Skip(skip)
            .Take(pageSize)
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
                    : a.ArticlePageRange.PdfPageEnd
            })
            .ToListAsync(cancellationToken);

        return Ok(new
        {
            Query = q,
            Page = page,
            PageSize = pageSize,
            Sort = sort,
            ExactCount = exactCount,
            RelatedCount = relatedCount,
            TotalCount = exactCount + relatedCount,
            ExactResults = exactResults,
            RelatedResults = relatedResults
        });
    }

    [HttpGet("filters")]
    public async Task<IActionResult> GetFilters(
        CancellationToken cancellationToken)
    {
        var areas = await db.Areas
            .AsNoTracking()
            .OrderBy(a => a.Name)
            .Select(a => new
            {
                a.AreaId,
                a.Name
            })
            .ToListAsync(cancellationToken);

        var years = await db.Articles
            .AsNoTracking()
            .Where(a => a.MidNavigation.Year.HasValue)
            .Select(a => a.MidNavigation.Year!.Value)
            .Distinct()
            .OrderByDescending(y => y)
            .ToListAsync(cancellationToken);

        return Ok(new
        {
            Areas = areas,
            Years = years
        });
    }

    private static IOrderedQueryable<Article> SortArticles(
        IQueryable<Article> query,
        string sort,
        string q)
    {
        return sort switch
        {
            "citations" => query
                .OrderByDescending(a => a.CitationCount)
                .ThenBy(a => a.Title)
                .ThenBy(a => a.Arid),

            "year" => query
                .OrderByDescending(a => a.MidNavigation.Year)
                .ThenByDescending(a => a.CitationCount)
                .ThenBy(a => a.Arid),

            "title" => query
                .OrderBy(a => a.Title)
                .ThenBy(a => a.Arid),

            _ => query
                .OrderByDescending(a =>
                    q != "" && a.Title == q ? 100 :

                    q != "" && a.AuthorArticles.Any(aa =>
                        aa.AidNavigation.Name == q) ? 90 :

                    q != "" && a.Title.Contains(q) ? 70 :

                    q != "" && a.AuthorArticles.Any(aa =>
                        aa.AidNavigation.Name.Contains(q)) ? 60 :

                    q != "" && a.Topic != null &&
                        a.Topic.Contains(q) ? 40 :

                    q != "" && a.Area != null &&
                        a.Area.Name.Contains(q) ? 30 : 0)
                .ThenByDescending(a => a.CitationCount)
                .ThenBy(a => a.Title)
                .ThenBy(a => a.Arid)
        };
    }
}
