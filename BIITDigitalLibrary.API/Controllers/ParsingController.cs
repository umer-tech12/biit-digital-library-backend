
using Microsoft.AspNetCore.Mvc;
using System.Diagnostics;
using System.Text.Json;

namespace BIITDigitalLibrary.API.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class ParsingController : ControllerBase
    {
        private readonly string parserPath =
            @"D:\FYP\Backend-ASP.net-core-web-api\BIITDigitalLibrary\BIITDigitalLibrary.API\PythonParser\parser.py";

        private readonly string outputPath =
            @"D:\FYP\Backend-ASP.net-core-web-api\BIITDigitalLibrary\BIITDigitalLibrary.API\PythonParser\parsed_output.json";

        [HttpPost("upload")]
        [RequestSizeLimit(250_000_000)]
        [RequestFormLimits(MultipartBodyLengthLimit = 250_000_000)]
        public async Task<IActionResult> UploadPdf(IFormFile file)
        {
            if (file == null || file.Length == 0)
                return BadRequest("Please upload a PDF file.");

            if (!Path.GetExtension(file.FileName)
                .Equals(".pdf", StringComparison.OrdinalIgnoreCase))
                return BadRequest("Only PDF files are allowed.");

            if (!System.IO.File.Exists(parserPath))
                return StatusCode(500, "Python parser file not found.");

            string uploadPath = Path.Combine(
                Path.GetTempPath(),
                Guid.NewGuid().ToString() + ".pdf"
            );

            try
            {
                using (var stream = new FileStream(uploadPath, FileMode.Create))
                {
                    await file.CopyToAsync(stream);
                }

                if (System.IO.File.Exists(outputPath))
                    System.IO.File.Delete(outputPath);

                var startInfo = new ProcessStartInfo
                {
                    FileName = "python",
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    UseShellExecute = false,
                    CreateNoWindow = true
                };

                startInfo.ArgumentList.Add(parserPath);
                startInfo.ArgumentList.Add(uploadPath);

                using var process = new Process
                {
                    StartInfo = startInfo
                };

                process.Start();

                string standardOutput =
                    await process.StandardOutput.ReadToEndAsync();

                string standardError =
                    await process.StandardError.ReadToEndAsync();

                await process.WaitForExitAsync();

                if (process.ExitCode != 0)
                {
                    return StatusCode(500, new
                    {
                        Message = "Python parser failed.",
                        Error = standardError
                    });
                }

                if (!System.IO.File.Exists(outputPath))
                {
                    return StatusCode(500, new
                    {
                        Message = "Parser did not generate JSON output.",
                        Output = standardOutput
                    });
                }

                string json = await System.IO.File.ReadAllTextAsync(outputPath);

                JsonElement result = JsonSerializer.Deserialize<JsonElement>(json);

                return Ok(result);
            }
            catch (Exception ex)
            {
                return StatusCode(500, new
                {
                    Message = "An error occurred during PDF parsing.",
                    Error = ex.Message
                });
            }
            finally
            {
                if (System.IO.File.Exists(uploadPath))
                    System.IO.File.Delete(uploadPath);
            }
        }
    }
}
