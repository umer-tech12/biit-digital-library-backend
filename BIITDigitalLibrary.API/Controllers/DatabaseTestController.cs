using BIITDigitalLibrary.API.Data;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace BIITDigitalLibrary.API.Controllers
{
    [ApiController]
    [Authorize(Roles = "Librarian")]
    [Route("api/[controller]")]
    public class DatabaseTestController : ControllerBase
    {
        private readonly ApplicationDbContext _context;
        private readonly ILogger<DatabaseTestController> _logger;

        public DatabaseTestController(
            ApplicationDbContext context,
            ILogger<DatabaseTestController> logger)
        {
            _context = context;
            _logger = logger;
        }

        [HttpGet]
        public IActionResult TestConnection()
        {
            try
            {
                bool connected = _context.Database.CanConnect();

                return Ok(new
                {
                    DatabaseConnected = connected,
                    Message = connected
                        ? "Database connection successful."
                        : "Database connection failed."
                });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Database diagnostic failed.");

                return StatusCode(500, new
                {
                    Message = "Database diagnostic failed."
                });
            }
        }
    }
}
