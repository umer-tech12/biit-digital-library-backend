
using BIITDigitalLibrary.API.Data;
using BIITDigitalLibrary.API.Models;
using Microsoft.AspNetCore.Mvc;

namespace BIITDigitalLibrary.API.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class DatabaseTestController : ControllerBase
    {
        private readonly ApplicationDbContext _context;

        public DatabaseTestController(ApplicationDbContext context)
        {
            _context = context;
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
                        ? "SQL Server connection successful."
                        : "Database connection failed."
                });
            }
            catch (Exception ex)
            {
                return StatusCode(500, ex.Message);
            }
        }
    }
}











