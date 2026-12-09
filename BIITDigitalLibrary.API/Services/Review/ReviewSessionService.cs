using System.Text.Json;
using BIITDigitalLibrary.API.Services.Storage;

namespace BIITDigitalLibrary.API.Services.Review;

internal sealed record StoredReviewSession(
    Guid SessionId,
    string StorageKey,
    string PdfSha256,
    int PdfPageCount,
    long PdfFileSizeBytes,
    DateTimeOffset CreatedAtUtc,
    JsonElement OriginalExtraction
);

internal sealed class ReviewSessionService
{
    private readonly string _sessionDirectory;

    public ReviewSessionService(string sessionDirectory)
    {
        if (string.IsNullOrWhiteSpace(sessionDirectory))
        {
            throw new ArgumentException(
                "Review session directory is required.",
                nameof(sessionDirectory));
        }

        _sessionDirectory =
            Path.GetFullPath(sessionDirectory);

        Directory.CreateDirectory(_sessionDirectory);
    }

    public async Task<StoredReviewSession> CreateAsync(
        StoredPdf storedPdf,
        PdfInspectionResult inspection,
        JsonElement extraction,
        CancellationToken cancellationToken = default)
    {
        ValidatePdfEvidence(
            storedPdf.StorageKey,
            inspection.Sha256,
            inspection.PageCount,
            inspection.FileSizeBytes);

        if (storedPdf.FileSizeBytes != inspection.FileSizeBytes)
        {
            throw new InvalidDataException(
                "Stored PDF and inspection sizes do not match.");
        }

        ValidateExtraction(extraction);

        var session = new StoredReviewSession(
            Guid.NewGuid(),
            storedPdf.StorageKey,
            inspection.Sha256,
            inspection.PageCount,
            inspection.FileSizeBytes,
            DateTimeOffset.UtcNow,
            extraction.Clone());

        var finalPath = GetSessionPath(session.SessionId);

        var temporaryPath = Path.Combine(
            _sessionDirectory,
            $"{Guid.NewGuid():N}.tmp");

        try
        {
            await using (var stream = new FileStream(
                temporaryPath,
                FileMode.CreateNew,
                FileAccess.Write,
                FileShare.None,
                81920,
                FileOptions.Asynchronous))
            {
                await JsonSerializer.SerializeAsync(
                    stream,
                    session,
                    cancellationToken: cancellationToken);

                await stream.FlushAsync(cancellationToken);
            }

            cancellationToken.ThrowIfCancellationRequested();

            File.Move(temporaryPath, finalPath);

            return session;
        }
        finally
        {
            if (File.Exists(temporaryPath))
            {
                File.Delete(temporaryPath);
            }
        }
    }

    public async Task<StoredReviewSession?> GetAsync(
        Guid sessionId,
        CancellationToken cancellationToken = default)
    {
        if (sessionId == Guid.Empty)
        {
            throw new ArgumentException(
                "Invalid review session ID.",
                nameof(sessionId));
        }

        var path = GetSessionPath(sessionId);

        if (!File.Exists(path))
        {
            return null;
        }

        await using var stream = File.OpenRead(path);

        var session =
            await JsonSerializer
                .DeserializeAsync<StoredReviewSession>(
                    stream,
                    cancellationToken: cancellationToken);

        if (session is null ||
            session.SessionId != sessionId ||
            session.CreatedAtUtc == default)
        {
            throw new InvalidDataException(
                "Invalid stored review session.");
        }

        ValidatePdfEvidence(
            session.StorageKey,
            session.PdfSha256,
            session.PdfPageCount,
            session.PdfFileSizeBytes);

        ValidateExtraction(session.OriginalExtraction);

        return session;
    }

    private string GetSessionPath(Guid sessionId)
    {
        return Path.Combine(
            _sessionDirectory,
            $"{sessionId:N}.json");
    }

    private static void ValidatePdfEvidence(
        string storageKey,
        string sha256,
        int pageCount,
        long fileSizeBytes)
    {
        if (string.IsNullOrWhiteSpace(sha256) ||
            sha256.Length != 64 ||
            !sha256.All(
                c => c is >= '0' and <= '9'
                    or >= 'a' and <= 'f') ||
            storageKey != $"{sha256}.pdf" ||
            pageCount < 1 ||
            fileSizeBytes < 1)
        {
            throw new InvalidDataException(
                "Invalid PDF inspection or storage evidence.");
        }
    }

    private static void ValidateExtraction(
        JsonElement extraction)
    {
        if (extraction.ValueKind != JsonValueKind.Object ||
            !extraction.TryGetProperty(
                "Magazine", out var magazine) ||
            magazine.ValueKind != JsonValueKind.Object ||
            !extraction.TryGetProperty(
                "Articles", out var articles) ||
            articles.ValueKind != JsonValueKind.Array ||
            !extraction.TryGetProperty(
                "TotalArticlesExtracted", out var total) ||
            total.ValueKind != JsonValueKind.Number ||
            !total.TryGetInt32(out var count) ||
            count < 0 ||
            count != articles.GetArrayLength())
        {
            throw new InvalidDataException(
                "Invalid extraction JSON structure.");
        }
    }
}
