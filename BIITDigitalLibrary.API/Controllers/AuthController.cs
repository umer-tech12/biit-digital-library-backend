using System.ComponentModel.DataAnnotations;
using System.Security.Claims;
using AuthenticationService = BIITDigitalLibrary.API.Services.AuthenticationService;
using BIITDigitalLibrary.API.Data;
using Microsoft.AspNetCore.Authentication;
using Microsoft.AspNetCore.Authentication.BearerToken;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Controllers;

[ApiController]
[Route("api/[controller]")]
public sealed class AuthController : ControllerBase
{
    private readonly AuthenticationService _auth;
    private readonly ApplicationDbContext _db;

    public AuthController(
        AuthenticationService auth,
        ApplicationDbContext db)
    {
        _auth = auth;
        _db = db;
    }

    [AllowAnonymous]
    [HttpPost("register")]
    public async Task<IActionResult> Register(
        RegisterRequest request)
    {
        if (request.FullName.Trim().Length < 3)
        {
            return BadRequest(new
            {
                message = "Please enter a valid full name."
            });
        }

        var email = request.Email.Trim();

        if (!IsBiitEmail(email))
        {
            return BadRequest(new
            {
                message = "Only BIIT institutional email addresses (@biit.edu.pk) are allowed for student registration."
            });
        }

        var user = await _auth.RegisterStudentAsync(
            request.FullName,
            request.Email,
            request.Password);

        if (user is null)
        {
            return Conflict(new
            {
                message = "Email already registered."
            });
        }

        return StatusCode(201, new
        {
            message = "Student account created successfully.",
            user = PublicUser(user)
        });
    }

    [AllowAnonymous]
    [HttpPost("login")]
    public async Task<IActionResult> Login(
        LoginRequest request)
    {
        var user = await _auth.AuthenticateAsync(
            request.Email,
            request.Password);

        if (user is null)
        {
            return Unauthorized(new
            {
                message = "Invalid email or password."
            });
        }

        if (user.Role != "Student" &&
            user.Role != "Librarian")
        {
            return Forbid();
        }

        if (user.Role == "Student" && !IsBiitEmail(user.Email))
        {
            return Unauthorized(new
            {
                message = "Only BIIT institutional email addresses (@biit.edu.pk) are allowed for student login."
            });
        }

        var claims = new[]
        {
            new Claim(
                ClaimTypes.NameIdentifier,
                user.UserId.ToString()),
            new Claim(ClaimTypes.Name, user.FullName),
            new Claim(ClaimTypes.Email, user.Email),
            new Claim(ClaimTypes.Role, user.Role)
        };

        var identity = new ClaimsIdentity(
            claims,
            BearerTokenDefaults.AuthenticationScheme);

        return SignIn(
            new ClaimsPrincipal(identity),
            BearerTokenDefaults.AuthenticationScheme);
    }

    [Authorize]
    [HttpGet("me")]
    public async Task<IActionResult> Me()
    {
        var id = User.FindFirstValue(
            ClaimTypes.NameIdentifier);

        if (!int.TryParse(id, out var userId))
        {
            return Unauthorized();
        }

        var user = await _db.Users
            .AsNoTracking()
            .SingleOrDefaultAsync(u => u.UserId == userId);

        return user is null
            ? Unauthorized()
            : Ok(PublicUser(user));
    }

    private static bool IsBiitEmail(string email)
    {
        email = email.Trim();

        return System.Net.Mail.MailAddress.TryCreate(
                   email, out var address) &&
               string.Equals(
                   address.Address,
                   email,
                   StringComparison.OrdinalIgnoreCase) &&
               string.Equals(
                   address.Host,
                   "biit.edu.pk",
                   StringComparison.OrdinalIgnoreCase);
    }

    private static object PublicUser(
        BIITDigitalLibrary.API.Models.User user)
    {
        return new
        {
            user.UserId,
            user.FullName,
            user.Email,
            user.Role
        };
    }

    public sealed record RegisterRequest(
        [Required, StringLength(150, MinimumLength = 3)]
        string FullName,

        [Required, EmailAddress, StringLength(150)]
        string Email,

        [Required, StringLength(128, MinimumLength = 8)]
        string Password);

    public sealed record LoginRequest(
        [Required, EmailAddress, StringLength(150)]
        string Email,

        [Required, StringLength(128)]
        string Password);
}
