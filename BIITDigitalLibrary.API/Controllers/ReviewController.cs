using Microsoft.AspNetCore.Authorization;
using System.Net;
using System.Text.Json;
using BIITDigitalLibrary.API.Data;
using BIITDigitalLibrary.API.Services.Persistence;
using BIITDigitalLibrary.API.Services.Review;
using BIITDigitalLibrary.API.Services.Storage;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Controllers;

[ApiController]
[Route("api/[controller]")]
public sealed class ReviewController(
    ApplicationDbContext db,
    IWebHostEnvironment environment,
    IConfiguration configuration,
    ILogger<ReviewController> logger) : ControllerBase
{
    public sealed record ConfirmRequest(
        bool Confirmed,
        JsonElement Magazine,
        JsonElement Articles);

    [Authorize(Roles = "Librarian")]
    [HttpPost("{sessionId:guid}/confirm")]
    [RequestSizeLimit(10_000_000)]
    public async Task<IActionResult> Confirm(
        Guid sessionId,
        [FromBody] ConfirmRequest request,
        CancellationToken ct)
    {
        // Local development pilot only.
        var remote = HttpContext.Connection.RemoteIpAddress;

        if (!environment.IsDevelopment() ||
            !configuration.GetValue<bool>("ReviewIntegration:Enabled") ||
            !configuration.GetValue<bool>("ReviewIntegration:AllowTestImport") ||
            remote is null ||
            !IPAddress.IsLoopback(
                remote.IsIPv4MappedToIPv6 ? remote.MapToIPv4() : remote))
        {
            return NotFound();
        }

        if (!string.Equals(
            db.Database.GetDbConnection().Database,
            "BIITDigitalLibraryDB_Test",
            StringComparison.OrdinalIgnoreCase))
        {
            return StatusCode(503, new {
                Message = "Test import database is not configured."
            });
        }

        if (sessionId == Guid.Empty || !request.Confirmed)
        {
            return BadRequest(new {
                Message = "Explicit review confirmation is required."
            });
        }

        try
        {
            var root = configuration["ReviewIntegration:StorageRoot"];

            if (string.IsNullOrWhiteSpace(root) ||
                !Path.IsPathFullyQualified(root))
            {
                return StatusCode(503, new {
                    Message = "Review storage is not configured."
                });
            }

            var sessions = new ReviewSessionService(
                Path.Combine(root, "ReviewSessions"));

            var session = await sessions.GetAsync(sessionId, ct);

            if (session is null)
            {
                return NotFound(new {
                    Message = "Review session not found."
                });
            }

            var pdfPath = Path.Combine(
                root, "PDFs", session.StorageKey);

            var parserPath = Path.GetFullPath(
                configuration["Parser:ScriptPath"]
                    ?? "PythonParser/parser.py",
                environment.ContentRootPath);

            var inspector = new PdfPageCountService(
                configuration["Parser:PythonExecutable"] ?? "python",
                Path.Combine(
                    Path.GetDirectoryName(parserPath)!,
                    "inspect_pdf.py"));

            // Prevent concurrent writes/deletion during verification
            // and persistence on the Windows development host.
            await using var pdfLock = new FileStream(
                pdfPath, FileMode.Open, FileAccess.Read, FileShare.Read);

            var inspection = await inspector.InspectAsync(pdfPath, ct);

            if (inspection.Sha256 != session.PdfSha256 ||
                inspection.PageCount != session.PdfPageCount ||
                inspection.FileSizeBytes != session.PdfFileSizeBytes)
            {
                return Conflict(new {
                    Message = "Stored PDF verification failed."
                });
            }

            var magazine = request.Magazine;

            if (magazine.ValueKind != JsonValueKind.Object ||
                request.Articles.ValueKind != JsonValueKind.Array)
            {
                return BadRequest(new {
                    Message = "Invalid reviewed extraction structure."
                });
            }

            var originalArticles =
                session.OriginalExtraction.GetProperty("Articles");

            // Initial pilot: every original article must be accounted for.
            // Manual article additions are not supported by this endpoint.
            if (request.Articles.GetArrayLength() !=
                originalArticles.GetArrayLength())
            {
                return BadRequest(new {
                    Message = "Every original article requires a disposition."
                });
            }

            var articles = new List<ReviewedArticleDraft>();
            var seenArticles = new HashSet<int>();

            foreach (var item in request.Articles.EnumerateArray())
            {
                int index = item.GetProperty("OriginalIndex").GetInt32();

                if (index < 0 ||
                    index >= originalArticles.GetArrayLength() ||
                    !seenArticles.Add(index))
                {
                    throw new ArgumentException(
                        "Invalid or duplicate original article index.");
                }

                var status = RequiredText(item, "Status");

                if (status == "Rejected")
                {
                    articles.Add(new ReviewedArticleDraft(
                        "", 0, 0, status,
                        Array.Empty<ReviewedAuthorDraft>(),
                        Array.Empty<ReviewedReferenceDraft>(), index));
                    continue;
                }

                if (status != "Reviewed")
                {
                    throw new ArgumentException(
                        "Unresolved article review status.");
                }

                var authors = item.GetProperty("Authors")
                    .EnumerateArray()
                    .Select(a => new ReviewedAuthorDraft(
                        a.GetString() ?? ""))
                    .ToArray();

                var originalReferences =
                    originalArticles[index].GetProperty("ArticleReferences");

                var inputReferences =
                    item.GetProperty("References");

                if (inputReferences.GetArrayLength() !=
                    originalReferences.GetArrayLength())
                {
                    throw new ArgumentException(
                        "Every original reference requires a disposition.");
                }

                var references = new List<ReviewedReferenceDraft>();
                var seenReferences = new HashSet<int>();

                foreach (var r in inputReferences.EnumerateArray())
                {
                    int ri = r.GetProperty("OriginalIndex").GetInt32();

                    if (ri < 0 ||
                        ri >= originalReferences.GetArrayLength() ||
                        !seenReferences.Add(ri))
                    {
                        throw new ArgumentException(
                            "Invalid or duplicate original reference index.");
                    }

                    var rs = RequiredText(r, "Status");

                    if (rs == "Rejected")
                    {
                        references.Add(new ReviewedReferenceDraft(
                            null, null, Array.Empty<string>(),
                            null, null, null, rs, ri));
                        continue;
                    }

                    if (rs != "Reviewed")
                    {
                        throw new ArgumentException(
                            "Unresolved reference review status.");
                    }

                    references.Add(new ReviewedReferenceDraft(
                        OptionalInt(r, "ReferenceNumber"),
                        OptionalText(r, "Title"),
                        r.GetProperty("Authors").EnumerateArray()
                            .Select(a => a.GetString() ?? "").ToArray(),
                        OptionalInt(r, "Year"),
                        OptionalInt(r, "PageFrom"),
                        OptionalInt(r, "PageTo"),
                        rs, ri));
                }

                articles.Add(new ReviewedArticleDraft(
                    RequiredText(item, "Title"),
                    item.GetProperty("PdfPageStart").GetInt32(),
                    item.GetProperty("PdfPageEnd").GetInt32(),
                    status,
                    authors,
                    references, index));
            }

            var draft = new ReviewedImportDraft(
                RequiredText(magazine, "Name"),
                OptionalText(magazine, "Publisher"),
                OptionalText(magazine, "Editor"),
                OptionalInt(magazine, "Year"),
                OptionalInt(magazine, "Volume"),
                OptionalInt(magazine, "Issue"),
                "Magazine",
                new StoredPdfEvidence(
                    session.StorageKey, inspection.PageCount),
                true,
                true,
                articles);

            var errors = ReviewedImportValidator.Validate(draft);

            if (errors.Count > 0)
            {
                return BadRequest(new {
                    Message = "Reviewed data validation failed.",
                    Errors = errors
                });
            }

            var writer = new ReviewedPublicationWriter(db, environment);
            // Separate opt-in, preserving the existing metadata-only pilot by default.
            var includeCitations = configuration.GetValue<bool>(
                "ReviewIntegration:EnableCitationImport");
            var receipt = includeCitations
                ? await writer.SaveWithCitationsAsync(draft, session, ct)
                : await writer.SaveAsync(draft, ct);

            return Ok(new {
                Message = "Reviewed magazine imported into test database.",
                ReviewSessionId = sessionId,
                receipt.MagazineId,
                receipt.Articles,
                receipt.AuthorEntries,
                receipt.References,
                CitationImportEnabled = includeCitations,
                receipt.CitationMarkers,
                receipt.CitationMentions,
                receipt.LinkedCandidateMentions
            });
        }
        catch (ArgumentException ex)
        {
            return BadRequest(new { Message = ex.Message });
        }
        catch (Exception ex) when (
            ex is JsonException or KeyNotFoundException or FormatException)
        {
            return BadRequest(new {
                Message = "Invalid reviewed data format."
            });
        }
        catch (InvalidOperationException ex) when (
            ex.Message.StartsWith("Duplicate PDF key"))
        {
            return Conflict(new {
                Message = "This PDF or magazine issue is already imported."
            });
        }
        catch (OperationCanceledException) when (ct.IsCancellationRequested)
        {
            throw;
        }
        catch (Exception ex)
        {
            logger.LogError(ex,
                "Reviewed import failed for session {SessionId}", sessionId);

            return StatusCode(500, new {
                Message = "Reviewed import could not be completed."
            });
        }
    }

    private static string RequiredText(JsonElement item, string name)
    {
        return OptionalText(item, name)
            ?? throw new ArgumentException(name + " is required.");
    }

    private static string? OptionalText(JsonElement item, string name)
    {
        if (!item.TryGetProperty(name, out var value) ||
            value.ValueKind == JsonValueKind.Null)
            return null;

        if (value.ValueKind != JsonValueKind.String)
            throw new ArgumentException(name + " must be a string.");

        return value.GetString();
    }

    private static int? OptionalInt(JsonElement item, string name)
    {
        if (!item.TryGetProperty(name, out var value) ||
            value.ValueKind == JsonValueKind.Null)
            return null;

        if (!value.TryGetInt32(out var result))
            throw new ArgumentException(name + " must be an integer.");

        return result;
    }
}
