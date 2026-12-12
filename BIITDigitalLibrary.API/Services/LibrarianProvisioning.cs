using BIITDigitalLibrary.API.Data;
using BIITDigitalLibrary.API.Models;
using Microsoft.AspNetCore.Identity;
using Microsoft.EntityFrameworkCore;
using System.Text;
using System.Net.Mail;

namespace BIITDigitalLibrary.API.Services;

public static class LibrarianProvisioning
{
    public static async Task RunAsync(IServiceProvider services)
    {
        using var scope = services.CreateScope();

        var db = scope.ServiceProvider
            .GetRequiredService<ApplicationDbContext>();

        var hasher = scope.ServiceProvider
            .GetRequiredService<IPasswordHasher<User>>();

        var environment = scope.ServiceProvider
            .GetRequiredService<IHostEnvironment>();

        if (!environment.IsDevelopment() ||
            !string.Equals(
                db.Database.GetDbConnection().Database,
                "BIITDigitalLibraryDB_Test",
                StringComparison.OrdinalIgnoreCase))
        {
            throw new InvalidOperationException(
                "Provisioning is restricted to the development test database.");
        }

        Console.Write("Librarian full name: ");
        var name = Console.ReadLine()?.Trim() ?? "";

        Console.Write("Librarian email: ");
        var email = (Console.ReadLine() ?? "")
            .Trim().ToLowerInvariant();

        if (name.Length < 3 || name.Length > 150 ||
            email.Length > 150 ||
            !MailAddress.TryCreate(email, out var address) ||
            address.Address != email)
        {
            Console.WriteLine("Invalid name or email.");
            return;
        }

        if (await db.Users.AnyAsync(
            u => u.Email.ToLower() == email))
        {
            Console.WriteLine("Email already registered.");
            return;
        }

        Console.Write("Password: ");
        var password = ReadPassword();

        Console.Write("Confirm password: ");
        var confirmation = ReadPassword();

        if (password.Length < 12 ||
            password.Length > 128 ||
            password != confirmation)
        {
            Console.WriteLine(
                "Password must contain 12-128 characters and both entries must match.");
            return;
        }

        var user = new User
        {
            FullName = name,
            Email = email,
            Role = "Librarian"
        };

        user.PasswordHash =
            hasher.HashPassword(user, password);

        db.Users.Add(user);
        await db.SaveChangesAsync();

        Console.WriteLine(
            $"Librarian created successfully. User ID: {user.UserId}");
    }

    private static string ReadPassword()
    {
        var input = new StringBuilder();

        while (true)
        {
            var key = Console.ReadKey(intercept: true);

            if (key.Key == ConsoleKey.Enter)
            {
                Console.WriteLine();
                return input.ToString();
            }

            if (key.Key == ConsoleKey.Backspace)
            {
                if (input.Length > 0)
                {
                    input.Length--;
                }
            }
            else if (!char.IsControl(key.KeyChar))
            {
                input.Append(key.KeyChar);
            }
        }
    }
}
