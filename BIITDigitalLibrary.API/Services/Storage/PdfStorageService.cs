using System.Security.Cryptography;

namespace BIITDigitalLibrary.API.Services.Storage;

internal sealed record StoredPdf(
    string StorageKey,
    long FileSizeBytes
);

internal sealed class PdfStorageService
{
    private readonly string _pdfDirectory;

    public PdfStorageService(string pdfDirectory)
    {
        if (string.IsNullOrWhiteSpace(pdfDirectory))
        {
            throw new ArgumentException(
                "PDF storage directory is required.",
                nameof(pdfDirectory));
        }

        _pdfDirectory = Path.GetFullPath(pdfDirectory);

        Directory.CreateDirectory(_pdfDirectory);
    }

    public async Task<StoredPdf> StoreAsync(
        string sourcePath,
        CancellationToken cancellationToken = default)
    {
        if (!File.Exists(sourcePath))
        {
            throw new FileNotFoundException(
                "Source PDF was not found.",
                sourcePath);
        }

        var temporaryPath = Path.Combine(
            _pdfDirectory,
            $"{Guid.NewGuid():N}.tmp");

        try
        {
            await using (var source = File.OpenRead(sourcePath))
            {
                var signature = new byte[5];

                await source.ReadExactlyAsync(
                    signature.AsMemory(),
                    cancellationToken);

                if (!signature.AsSpan().SequenceEqual("%PDF-"u8))
                {
                    throw new InvalidDataException(
                        "Invalid PDF signature.");
                }

                source.Position = 0;

                await using var destination = new FileStream(
                    temporaryPath,
                    FileMode.CreateNew,
                    FileAccess.Write,
                    FileShare.None,
                    81920,
                    FileOptions.Asynchronous);

                await source.CopyToAsync(
                    destination,
                    cancellationToken);

                await destination.FlushAsync(cancellationToken);
            }

            var sourceHash = await CalculateHashAsync(
                sourcePath,
                cancellationToken);

            var storedHash = await CalculateHashAsync(
                temporaryPath,
                cancellationToken);

            if (!string.Equals(
                    sourceHash,
                    storedHash,
                    StringComparison.Ordinal))
            {
                throw new InvalidDataException(
                    "Stored PDF integrity verification failed.");
            }

            var storageKey = $"{storedHash}.pdf";

            var finalPath = Path.Combine(
                _pdfDirectory,
                storageKey);

            var fileSize = new FileInfo(temporaryPath).Length;

            cancellationToken.ThrowIfCancellationRequested();

            try
            {
                File.Move(temporaryPath, finalPath);
            }
            catch (IOException) when (File.Exists(finalPath))
            {
                var existingHash = await CalculateHashAsync(
                    finalPath,
                    cancellationToken);

                if (!string.Equals(
                        existingHash,
                        storedHash,
                        StringComparison.Ordinal))
                {
                    throw new InvalidDataException(
                        "Existing stored PDF failed integrity verification.");
                }
            }

            return new StoredPdf(storageKey, fileSize);
        }
        finally
        {
            if (File.Exists(temporaryPath))
            {
                File.Delete(temporaryPath);
            }
        }
    }

    private static async Task<string> CalculateHashAsync(
        string filePath,
        CancellationToken cancellationToken)
    {
        await using var stream = File.OpenRead(filePath);

        var hash = await SHA256.HashDataAsync(
            stream,
            cancellationToken);

        return Convert.ToHexString(hash).ToLowerInvariant();
    }
}
