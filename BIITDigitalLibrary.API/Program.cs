using BIITDigitalLibrary.API.Services;
using BIITDigitalLibrary.API.Services.Persistence;
using Microsoft.AspNetCore.Identity;
using Microsoft.AspNetCore.Authentication.BearerToken;


using BIITDigitalLibrary.API.Data;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

const string DevelopmentCorsPolicy = "DevelopmentCors";

builder.Services.AddControllers();

builder.Services.AddScoped<
    IPasswordHasher<BIITDigitalLibrary.API.Models.User>,
    PasswordHasher<BIITDigitalLibrary.API.Models.User>>();

builder.Services.AddScoped<AuthenticationService>();

builder.Services
    .AddAuthentication(
        BearerTokenDefaults.AuthenticationScheme)
    .AddBearerToken(options =>
    {
        options.BearerTokenExpiration =
            TimeSpan.FromHours(2);

        options.RefreshTokenExpiration =
            TimeSpan.FromHours(8);
    });

builder.Services.AddAuthorization();
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

builder.Services.AddDbContext<ApplicationDbContext>(options =>
    options.UseSqlServer(
        builder.Configuration.GetConnectionString("DefaultConnection")
    )
);

// Allow configured local frontend origins during development.
if (builder.Environment.IsDevelopment())
{
    builder.Services.AddCors(options =>
    {
        options.AddPolicy(DevelopmentCorsPolicy, policy =>
        {
            policy
                .WithOrigins(
                    builder.Configuration
                        .GetSection("Cors:AllowedOrigins")
                        .Get<string[]>()
                    ?? new[]
                    {
                        "http://localhost:3000",
                        "http://localhost:5173"
                    })
                .AllowAnyHeader()
                .AllowAnyMethod();
        });
    });
}

var app = builder.Build();

if (args.Contains("--self-test-citation-import"))
{
    int i = Array.IndexOf(args, "--self-test-citation-import");
    if (i + 1 >= args.Length || !app.Environment.IsDevelopment())
        throw new InvalidOperationException("Development citation self-test requires a fixture path.");
    await using var scope = app.Services.CreateAsyncScope();
    var db = scope.ServiceProvider.GetRequiredService<ApplicationDbContext>();
    await CitationImportSelfTest.RunAsync(db, app.Environment, args[i + 1]);
    return;
}

if (args.Contains("--provision-librarian"))
{
    await LibrarianProvisioning.RunAsync(app.Services);
    return;
}

if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

// Local development uses HTTP.
// HTTPS remains required outside development.
if (!app.Environment.IsDevelopment())
{
    app.UseHttpsRedirection();
}

app.UseRouting();

if (app.Environment.IsDevelopment())
{
    app.UseCors(DevelopmentCorsPolicy);
}

app.UseAuthentication();
app.UseAuthorization();

app.MapControllers();

app.Run();
