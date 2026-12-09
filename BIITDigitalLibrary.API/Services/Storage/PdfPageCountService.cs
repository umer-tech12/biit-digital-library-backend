using System.Diagnostics;
using System.Text.Json;

namespace BIITDigitalLibrary.API.Services.Storage;

internal sealed record PdfInspectionResult(
    string Sha256,
    int PageCount,
    long FileSizeBytes
);

internal sealed class PdfPageCountService
{
    private readonly string _pythonExecutable;
    private readonly string _inspectionScriptPath;

    public PdfPageCountService(
        string pythonExecutable,
        string inspectionScriptPath)
    {
        _pythonExecutable = pythonExecutable;
        _inspectionScriptPath =
            Path.GetFullPath(inspectionScriptPath);
    }

    public async Task<PdfInspectionResult> InspectAsync(
        string pdfPath,
        CancellationToken cancellationToken = default)
    {
        if (!File.Exists(pdfPath))
        {
            throw new FileNotFoundException(
                "PDF file not found.", pdfPath);
        }

        if (!File.Exists(_inspectionScriptPath))
        {
            throw new FileNotFoundException(
                "PDF inspection script not found.",
                _inspectionScriptPath);
        }

        cancellationToken.ThrowIfCancellationRequested();

        var startInfo = new ProcessStartInfo
        {
            FileName = _pythonExecutable,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };

        startInfo.ArgumentList.Add(_inspectionScriptPath);
        startInfo.ArgumentList.Add(Path.GetFullPath(pdfPath));

        using var process = new Process
        {
            StartInfo = startInfo
        };

        using var timeout =
            CancellationTokenSource.CreateLinkedTokenSource(
                cancellationToken);

        timeout.CancelAfter(TimeSpan.FromSeconds(120));

        if (!process.Start())
        {
            throw new InvalidOperationException(
                "Could not start PDF inspection.");
        }

        var outputTask =
            process.StandardOutput.ReadToEndAsync();

        var errorTask =
            process.StandardError.ReadToEndAsync();

        try
        {
            await process.WaitForExitAsync(timeout.Token);

            await Task.WhenAll(outputTask, errorTask)
                .WaitAsync(timeout.Token);
        }
        catch (OperationCanceledException)
        {
            try
            {
                if (!process.HasExited)
                {
                    process.Kill(entireProcessTree: true);
                }
            }
            catch (InvalidOperationException)
            {
                // Process has already exited.
            }

            cancellationToken.ThrowIfCancellationRequested();

            throw new TimeoutException(
                "PDF inspection exceeded its time limit.");
        }

        var output = await outputTask;
        var error = await errorTask;

        if (process.ExitCode != 0)
        {
            throw new InvalidDataException(
                $"PDF inspection failed: {error.Trim()}");
        }

        var result =
            JsonSerializer.Deserialize<PdfInspectionResult>(
                output);

        if (result is null ||
            result.PageCount < 1 ||
            result.FileSizeBytes < 1 ||
            string.IsNullOrWhiteSpace(result.Sha256) ||
            result.Sha256.Length != 64 ||
            !result.Sha256.All(
                c => c is >= '0' and <= '9'
                    or >= 'a' and <= 'f'))
        {
            throw new InvalidDataException(
                "Invalid PDF inspection result.");
        }

        if (result.FileSizeBytes !=
            new FileInfo(pdfPath).Length)
        {
            throw new InvalidDataException(
                "PDF file size verification failed.");
        }

        return result;
    }
}
