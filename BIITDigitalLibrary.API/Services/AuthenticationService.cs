using BIITDigitalLibrary.API.Data;
using BIITDigitalLibrary.API.Models;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Services;

public sealed class AuthenticationService
{
    private readonly ApplicationDbContext _db;
    private readonly IPasswordHasher<User> _hasher;

    public AuthenticationService(
        ApplicationDbContext db,
        IPasswordHasher<User> hasher)
    {
        _db = db;
        _hasher = hasher;
    }

    public async Task<User?> RegisterStudentAsync(
        string fullName,
        string email,
        string password)
    {
        email = email.Trim().ToLowerInvariant();

        if (await _db.Users.AnyAsync(u =>
            u.Email.ToLower() == email))
        {
            return null;
        }

        var user = new User
        {
            FullName = fullName.Trim(),
            Email = email,
            Role = "Student"
        };

        user.PasswordHash =
            _hasher.HashPassword(user, password);

        _db.Users.Add(user);

        try
        {
            await _db.SaveChangesAsync();
        }
        catch (DbUpdateException ex)
            when (ex.InnerException is
                Microsoft.Data.SqlClient.SqlException sql &&
                (sql.Number == 2601 || sql.Number == 2627))
        {
            _db.Entry(user).State = EntityState.Detached;
            return null;
        }

        return user;
    }

    public async Task<User?> AuthenticateAsync(
        string email,
        string password)
    {
        email = email.Trim().ToLowerInvariant();

        var user = await _db.Users
            .SingleOrDefaultAsync(u =>
                u.Email.ToLower() == email);

        if (user is null)
        {
            return null;
        }

        var result = _hasher.VerifyHashedPassword(
            user,
            user.PasswordHash,
            password);

        if (result == PasswordVerificationResult.Failed)
        {
            return null;
        }

        if (result ==
            PasswordVerificationResult.SuccessRehashNeeded)
        {
            user.PasswordHash =
                _hasher.HashPassword(user, password);

            await _db.SaveChangesAsync();
        }

        return user;
    }
}
