# BIIT Digital Library - Team Backend Setup Guide

Updated: 9 December 2026

## 1. Project Overview

Project: Author Citation Management System
Application: BIIT Digital Library

The team uses a common ASP.NET Core Web API backend,
SQL Server database and Python PDF parser.

Team responsibilities:

- Umer: Flutter
- Hashir: React Native
- Itrat: ReactJS

Each member should configure a separate local development
database. Sharing the backend source does not automatically
share database records or uploaded PDFs.

## 2. Prerequisites

Install the following:

- Git
- .NET 8 SDK
- SQL Server Express or compatible SQL Server
- SQL Server Management Studio (SSMS)
- Python with pip and a compatible PyMuPDF installation
- EF Core CLI version 8.0.34

Verify the installations:

```powershell
git --version
dotnet --list-sdks
python --version
python -m pip --version
dotnet ef --version
```

If the EF Core CLI is not installed:

```powershell
dotnet tool install --global dotnet-ef --version 8.0.34
```

## 3. Clone the Correct Backend Branch

Ensure GitHub repository access has been granted.

```powershell
git clone --branch feature/multi-layout-parser https://github.com/umer-tech12/biit-digital-library-backend.git
cd biit-digital-library-backend
git branch --show-current
git log -1 --oneline
```

For an existing clone, first inspect local changes:

```powershell
git status --short
git fetch origin
git switch feature/multi-layout-parser
git pull --ff-only
```

Do not discard local changes or force-push shared branches.

## 4. Install Python Dependencies

From the repository root:

```powershell
python -m pip install -r requirements.txt
python -c "import pymupdf; print(pymupdf.VersionBind)"
```

Expected PyMuPDF version: 1.28.2.

The development machine has verified this installed version
with Python 3.15.2. Fresh installation on other Python
versions and operating systems has not yet been verified.

## 5. Initialize the SQL Server Database

Open SSMS and connect to your own SQL Server instance.

Create a new, empty development database.

Example:

```sql
CREATE DATABASE [BIITDigitalLibraryDB_Local]
COLLATE SQL_Latin1_General_CP1_CI_AS;
```

If the database already exists, stop and inspect it.
Do not overwrite or delete an existing database.

Open the following repository file in SSMS:

database/scripts/001_OriginalSchema.sql

Select BIITDigitalLibraryDB_Local in the database dropdown.

Before executing the original script, independently verify
the target database and confirm that it contains zero tables.

```sql
SELECT DB_NAME() AS TargetDatabase;

SELECT COUNT(*) AS ExistingTables
FROM sys.tables
WHERE is_ms_shipped = 0;
```

Execute the original schema script exactly once against
the verified empty database.

Expected original schema:

- 9 application tables
- 43 columns
- 9 foreign keys
- 2 triggers
- 1 stored procedure

The original SQL script is not idempotent.
Do not execute it repeatedly.

## 6. Configure the Backend Database Connection

Open PowerShell from the repository root:

```powershell
cd BIITDigitalLibrary.API

$env:ASPNETCORE_ENVIRONMENT = "Development"

$env:ConnectionStrings__DefaultConnection = "Server=YOUR_SQL_SERVER_INSTANCE;Database=BIITDigitalLibraryDB_Local;Trusted_Connection=True;TrustServerCertificate=True;"
```

Replace YOUR_SQL_SERVER_INSTANCE with your actual SQL Server
instance name.

The connection string above uses Windows authentication.
TrustServerCertificate is intended for local development.

Do not commit personal connection strings or credentials.

Restore and build the backend:

```powershell
dotnet restore
dotnet build
dotnet ef dbcontext info --no-build
dotnet ef migrations list --no-build
```

Confirm the database name and SQL Server instance before
applying any migrations.

## 7. Apply Existing EF Core Migrations

Only after verifying the correct local database:

```powershell
dotnet ef database update 20261130205247_SynchronizeLegacyConstraints --no-build --connection "$env:ConnectionStrings__DefaultConnection"

dotnet ef migrations list --no-build
```

All nine migrations should be applied.

Do not create new migrations merely to initialize the
existing project.

If an error occurs, stop and inspect the migration status
before retrying.

Expected latest schema:

- 13 application tables
- 9 applied migrations
- 15 foreign keys
- 22 check constraints
- 2 triggers
- 1 stored procedure

The EF migration history table is separate from the
13 application tables.

Verify the database in SSMS:

```sql
SELECT DB_NAME() AS TargetDatabase;

SELECT COUNT(*) AS ApplicationTables
FROM sys.tables
WHERE is_ms_shipped = 0
AND name <> '__EFMigrationsHistory';

SELECT COUNT(*) AS AppliedMigrations
FROM dbo.__EFMigrationsHistory;

DBCC CHECKDB WITH ALL_ERRORMSGS;
```

Run these checks only against the intended local database.

The original schema plus all nine migrations was successfully
tested on a fresh isolated SQL Server Express 2022 database
on 9 December 2026.

## 8. Configure the PDF Parser

The backend resolves the configured Python script relative
to the API content root.

No hardcoded developer drive path is required for API uploads.

The original parser remains the default.

To use the V14 multi-layout parser candidate:

```powershell
$env:Parser__PythonExecutable = "python"
$env:Parser__ScriptPath = "PythonParser/parser_candidate_v14.py"
$env:Parser__TimeoutSeconds = "480"
```

If Python is not available through PATH, configure the
absolute path to your own Python executable.

V14 remains a development candidate. Its extraction output
requires librarian review and verification.

## 9. Optional PDF Storage and Review Sessions

To enable PDF-backed review sessions:

```powershell
$env:ReviewIntegration__Enabled = "true"

$env:ReviewIntegration__StorageRoot = Join-Path $env:LOCALAPPDATA "BIITDigitalLibrary\Development"
```

The storage root must be an absolute path.

Uploaded PDFs and review sessions are stored locally.
They must not be committed to GitHub.

To use the legacy extraction response without persistent
PDF storage and review sessions:

```powershell
$env:ReviewIntegration__Enabled = "false"
```

## 10. Start the Backend

From the BIITDigitalLibrary.API directory:

```powershell
dotnet run --no-launch-profile --urls "http://localhost:5141"
```

Expected development URLs:

- API: http://localhost:5141
- Swagger: http://localhost:5141/swagger
- Database test: http://localhost:5141/api/DatabaseTest

Use a different available port if 5141 is occupied.

Test the database connection:

```powershell
curl.exe -i "http://localhost:5141/api/DatabaseTest"
```

Expected successful response:

```json
{
  "databaseConnected": true,
  "message": "SQL Server connection successful."
}
```

## 11. Currently Available API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/DatabaseTest | SQL Server connectivity |
| POST | /api/Parsing/upload | PDF upload and extraction |
| GET | /WeatherForecast | Development template endpoint |

The PDF upload endpoint accepts multipart/form-data.

The file field must be named `file`.

Example:

```powershell
curl.exe -X POST "http://localhost:5141/api/Parsing/upload" -F "file=@C:\YourFolder\sample.pdf"
```

The backend upload limit is 250000000 bytes.

Use real academic PDFs for extraction testing.

## 12. Extraction Response Contract

The legacy response contains:

- Magazine
- TotalArticlesExtracted
- Articles

When review integration is enabled, the response also contains:

- ReviewSessionId
- PdfPageCount
- PdfSha256
- PdfFileSizeBytes

Frontend implementations should support the optional review
metadata without breaking legacy response compatibility.

Article PFrom and PTo represent physical, one-based PDF
page positions.

Reference PFrom and PTo may represent bibliographic page
numbers and must not be treated as physical PDF positions.

Extraction success does not mean the academic information
has been verified or saved into SQL Server.

## 13. ReactJS and Flutter Web Integration

Default allowed development browser origins:

- http://localhost:3000
- http://localhost:5173

For a custom development origin:

```powershell
$env:Cors__AllowedOrigins__0 = "http://localhost:4200"
```

Custom configuration replaces the default origin list.
To allow multiple origins, configure each required origin
using consecutive indexes.

Restart the backend after changing configuration.

The CORS policy is restricted to development.
CORS is not authentication or authorization.

## 14. React Native Integration

For the standard Android emulator, the host computer
can normally be reached through:

http://10.0.2.2:5141

A physical Android device requires an appropriate host
network address, backend binding and firewall configuration.

The default localhost binding is intended for local testing.
Do not expose the unauthenticated development API publicly.

Android cleartext HTTP restrictions may require a
development-only configuration.

Actual React Native connectivity must be verified on
the selected emulator or device.

## 15. Current Implementation Status

Available:

- Common ASP.NET Core Web API backend
- SQL Server database connectivity
- Original PDF parser
- V14 multi-layout parser candidate
- Optional PDF storage and review sessions
- Configurable development CORS
- Latest database schema and migrations

Implemented as candidate services, but not exposed through
a working public import endpoint:

- Reviewed import validation
- Reviewed publication persistence

Pending or not yet fully integrated:

- Server-bound review confirmation
- Verified academic database persistence
- Real database-backed publication searching
- Reference matching and citation analytics endpoints
- PDF serving and article-page navigation
- Authentication and authorization

Do not assume proposed endpoints are implemented.

## 16. Verification Evidence and Limitations

Verified on the development machine on 9 December 2026:

- Installed PyMuPDF version matches requirements.txt.
- Backend builds successfully.
- Default CORS preflight tests: 3/3 passed.
- Custom CORS preflight tests: 4/4 passed.
- Original schema initialization: successful.
- All nine EF Core migrations: successfully applied.
- Latest database integrity checks: 11/11 passed.
- DBCC CHECKDB: zero allocation and consistency errors.
- All 13 application tables in the fresh database: empty.
- Separate backend instance on port 5143 returned
  HTTP 200 and successful database connectivity.

The startup configuration transcript for the port 5143
instance was not retained, so the HTTP response alone
does not independently identify its database name.

Fresh setup on Hashir's and Itrat's computers remains
unverified.

Parser accuracy is not guaranteed across all publications.
All academic records require review before authoritative
database persistence.

## 17. Team Development Rules

- Use the common backend API instead of direct SQL access
  from frontend applications.
- Coordinate API contract changes with the team.
- Preserve working functionality and existing migrations.
- Do not commit secrets, local database backups, uploaded
  PDFs, generated parser output or machine-specific settings.
- Never fabricate academic records or testing evidence.
- Report actual errors with reproducible steps.
- Keep local development databases separate.

This guide supersedes older setup instructions where
configuration, migration count or implementation status
has changed. Historical documentation remains preserved.