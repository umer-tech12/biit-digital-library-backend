using Microsoft.AspNetCore.Authorization;

using Microsoft.AspNetCore.Mvc;
using System.Diagnostics;
using System.Text.Json;
using BIITDigitalLibrary.API.Services.Storage;
using BIITDigitalLibrary.API.Services.Review;

namespace BIITDigitalLibrary.API.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class ParsingController : ControllerBase
    {
        private const long MaxPdfSize = 250_000_000;

        private readonly string _pythonExecutable;
        private readonly string _parserPath;
        private readonly TimeSpan _parserTimeout;
        private readonly ILogger<ParsingController> _logger;
        private readonly bool _reviewIntegrationEnabled;

        private readonly string? _reviewStorageRoot;

        public ParsingController(
    IWebHostEnvironment environment,
    IConfiguration configuration,
    ILogger<ParsingController> logger)
        {
            _reviewIntegrationEnabled =
                environment.IsDevelopment() &&
                configuration.GetValue<bool>(
                    "ReviewIntegration:Enabled");

            _reviewStorageRoot =
                configuration["ReviewIntegration:StorageRoot"];

            _logger = logger;

            _pythonExecutable =
                configuration["Parser:PythonExecutable"] ?? "python";

            string scriptPath =
                configuration["Parser:ScriptPath"]
                ?? "PythonParser/parser.py";

            _parserPath = Path.GetFullPath(
                scriptPath,
                environment.ContentRootPath
            );

            int timeoutSeconds =
                configuration.GetValue<int>(
                    "Parser:TimeoutSeconds", 480
                );

            _parserTimeout = TimeSpan.FromSeconds(
                timeoutSeconds > 0 ? timeoutSeconds : 480
                );
        }

        [Authorize(Roles = "Librarian")]
        [HttpPost("upload")]
        [RequestSizeLimit(MaxPdfSize)]
        [RequestFormLimits(MultipartBodyLengthLimit = MaxPdfSize)]
        public async Task<IActionResult> UploadPdf(
            IFormFile file,
            CancellationToken cancellationToken)
        {
            if (file == null || file.Length == 0)
            {
                return BadRequest(new
                {
                    Message = "Please upload a PDF file."
                });
            }

            if (file.Length > MaxPdfSize)
            {
                return StatusCode(413, new
                {
                    Message = "The selected PDF is too large."
                });
            }

            if (!Path.GetExtension(file.FileName)
                .Equals(".pdf", StringComparison.OrdinalIgnoreCase))
            {
                return BadRequest(new
                {
                    Message = "Only PDF files are allowed."
                });
            }

            if (!System.IO.File.Exists(_parserPath))
            {
                _logger.LogError(
                    "Python parser not found at {ParserPath}",
                    _parserPath
                );

                return StatusCode(500, new
                {
                    Message = "The PDF parser is unavailable."
                });
            }

            // Each request gets its own files to prevent
            // concurrent uploads from overwriting each other.
            string jobDirectory = Path.Combine(
                Path.GetTempPath(),
                "BIITDigitalLibrary",
                Guid.NewGuid().ToString("N")
            );

            string uploadPath = Path.Combine(
                jobDirectory, "input.pdf"
            );

            string outputPath = Path.Combine(
                jobDirectory, "output.json"
            );

            try
            {
                Directory.CreateDirectory(jobDirectory);

                // Validate the PDF signature before parsing.
                using (var inputStream = file.OpenReadStream())
                {
                    byte[] signature = new byte[5];

                    int bytesRead =
               await inputStream.ReadAtLeastAsync(
                                 signature,
                                signature.Length,
                                false,
                               cancellationToken
                       );

                    if (bytesRead != 5 ||
                        !signature.AsSpan().SequenceEqual("%PDF-"u8))
                    {
                        return BadRequest(new
                        {
                            Message = "The selected file is not a valid PDF."
                        });
                    }
                }

                using (var stream = new FileStream(
                    uploadPath, FileMode.CreateNew))
                {
                    await file.CopyToAsync(
                        stream, cancellationToken
                    );
                }

                var startInfo = new ProcessStartInfo
                {
                    FileName = _pythonExecutable,
                    WorkingDirectory =
                        Path.GetDirectoryName(_parserPath)!,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    UseShellExecute = false,
                    CreateNoWindow = true
                };

                startInfo.ArgumentList.Add(_parserPath);
                startInfo.ArgumentList.Add(uploadPath);
                startInfo.ArgumentList.Add("--output");
                startInfo.ArgumentList.Add(outputPath);

                using var process = new Process
                {
                    StartInfo = startInfo
                };

                if (!process.Start())
                {
                    return StatusCode(500, new
                    {
                        Message = "Unable to start the PDF parser."
                    });
                }

                // Read both streams concurrently to avoid
                // blocking the Python process.
                Task<string> stdoutTask =
                    process.StandardOutput.ReadToEndAsync();

                Task<string> stderrTask =
                    process.StandardError.ReadToEndAsync();

                using var timeoutSource =
                    new CancellationTokenSource(_parserTimeout);

                using var linkedSource =
                    CancellationTokenSource.CreateLinkedTokenSource(
                        cancellationToken,
                        timeoutSource.Token
                    );

                try
                {
                    await process.WaitForExitAsync(
                        linkedSource.Token
                    );
                }
                catch (OperationCanceledException)
                {
                    if (!process.HasExited)
                    {
                        try
                        {
                            process.Kill(entireProcessTree: true);
                        }
                        catch (InvalidOperationException)
                            when (process.HasExited)
                        {
                            // Process exited before termination.
                        }
                    }

                    await process.WaitForExitAsync();

                    await Task.WhenAll(stdoutTask, stderrTask);

                    if (cancellationToken.IsCancellationRequested)
                    {
                        throw;
                    }

                    _logger.LogWarning(
                        "PDF parsing exceeded the configured timeout."
                    );

                    return StatusCode(504, new
                    {
                        Message = "PDF parsing timed out."
                    });
                }

                string standardOutput = await stdoutTask;
                string standardError = await stderrTask;

                if (process.ExitCode != 0)
                {
                    _logger.LogError(
                        "Parser failed with exit code {ExitCode}: {Error}",
                        process.ExitCode,
                        standardError
                    );

                    return StatusCode(500, new
                    {
                        Message = "Unable to parse the selected PDF."
                    });
                }

                if (!System.IO.File.Exists(outputPath))
                {
                    _logger.LogError(
                        "Parser produced no JSON output. Output: {Output}",
                        standardOutput
                    );

                    return StatusCode(500, new
                    {
                        Message = "The parser returned no extraction results."
                    });
                }

                string json =
                    await System.IO.File.ReadAllTextAsync(
                        outputPath,
                        cancellationToken
                    );

                JsonElement result =
                    JsonSerializer.Deserialize<JsonElement>(json);

                if (result.ValueKind != JsonValueKind.Object ||
                    !result.TryGetProperty("Magazine", out var magazine) ||
                    magazine.ValueKind != JsonValueKind.Object ||
                    !result.TryGetProperty("Articles", out var articles) ||
                    articles.ValueKind != JsonValueKind.Array ||
                    !result.TryGetProperty(
                        "TotalArticlesExtracted", out var total
                    ) ||
                    !total.TryGetInt32(out int articleCount) ||
                    articleCount != articles.GetArrayLength())
                {
                    _logger.LogError(
                        "Parser returned an unexpected JSON structure."
                    );

                    return StatusCode(500, new
                    {
                        Message = "Invalid extraction results received."
                    });
                }

                _logger.LogInformation(
                    "PDF parsing completed. Articles extracted: {Count}",
                    articleCount
                );

                if (!_reviewIntegrationEnabled)
                {
                    return Ok(result);
                }

                if (string.IsNullOrWhiteSpace(_reviewStorageRoot) ||
                    !Path.IsPathFullyQualified(_reviewStorageRoot))
                {
                    throw new InvalidOperationException(
                        "Review integration storage root is not configured.");
                }

                var storageRoot = Path.GetFullPath(_reviewStorageRoot);

                var inspectionScriptPath = Path.Combine(
                    Path.GetDirectoryName(_parserPath)!,
                    "inspect_pdf.py");

                var inspectionService = new PdfPageCountService(
                    _pythonExecutable,
                    inspectionScriptPath);

                var storageService = new PdfStorageService(
                    Path.Combine(storageRoot, "PDFs"));

                var reviewService = new ReviewSessionService(
                    Path.Combine(storageRoot, "ReviewSessions"));

                var inspection = await inspectionService.InspectAsync(
                    uploadPath,
                    cancellationToken);

                var storedPdf = await storageService.StoreAsync(
                    uploadPath,
                    cancellationToken);

                var session = await reviewService.CreateAsync(
                    storedPdf,
                    inspection,
                    result,
                    cancellationToken);

                var response =
                    new Dictionary<string, object?>(
                        StringComparer.Ordinal);

                foreach (var property in result.EnumerateObject())
                {
                    response[property.Name] = property.Value.Clone();
                }

                response["ReviewSessionId"] = session.SessionId;
                response["PdfPageCount"] = session.PdfPageCount;
                response["PdfSha256"] = session.PdfSha256;
                response["PdfFileSizeBytes"] = session.PdfFileSizeBytes;

                _logger.LogInformation(
                    "Review session {SessionId} created for PDF {PdfHash}",
                    session.SessionId,
                    session.PdfSha256);

                return Ok(response);

            }
            catch (OperationCanceledException)
                when (cancellationToken.IsCancellationRequested)
            {
                _logger.LogInformation(
                    "PDF parsing request was cancelled."
                );

                throw;
            }
            catch (Exception ex)
            {
                _logger.LogError(
                    ex, "An error occurred during PDF parsing."
                );

                return StatusCode(500, new
                {
                    Message = "An error occurred during PDF parsing."
                });
            }
            finally
            {
                // Temporary extraction files are no longer needed
                // after the response has been prepared.
                try
                {
                    if (Directory.Exists(jobDirectory))
                    {
                        Directory.Delete(
                            jobDirectory, recursive: true
                        );
                    }
                }
                catch (Exception ex)
                {
                    _logger.LogWarning(
                        ex, "Unable to clean temporary parsing files."
                    );
                }
            }
        }
    }
}
