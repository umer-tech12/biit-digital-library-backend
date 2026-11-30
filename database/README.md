
# BIIT Digital Library — Database Initialization

## 1. Purpose

This directory contains the SQL Server schema initialization script and instructions required to reproduce the BIIT Digital Library database on a new development machine.

The initialization process combines the original SQL Server schema with Entity Framework Core migrations to establish a consistent database structure across development environments.

## 2. Directory Structure

    database/
    ├── README.md
    └── scripts/
        └── 001_OriginalSchema.sql

### 001_OriginalSchema.sql

This script contains the original application database schema, including:

- 9 application tables
- 43 application columns
- 9 identity columns
- 9 primary keys
- 9 foreign keys
- 5 unique constraints
- 4 additional non-unique indexes
- 9 check constraints
- 2 default constraints
- 2 database triggers
- 1 stored procedure

The script does not contain application records, user credentials, database backups, or EF Core migration history.

## 3. Technology Requirements

- Microsoft SQL Server 2022 Express or a compatible SQL Server instance
- SQL Server Management Studio (SSMS)
- .NET SDK capable of building the .NET 8 backend
- Entity Framework Core SQL Server 8.0.34
- Entity Framework Core CLI 8.0.34
- Access to the backend source repository
- Appropriate database creation and modification permissions

Install the required EF Core CLI version if it is not already available:

    dotnet tool install --global dotnet-ef --version 8.0.34

Verify the installation:

    dotnet ef --version

## 4. Database Environments

The following databases are used in the current development environment:

| Database | Purpose |
|---|---|
| BIITDigitalLibraryDB | Preserved original application database |
| BIITDigitalLibraryDB_Test | Isolated database for development and migration testing |
| BIITDigitalLibraryDB_InitTest | Isolated database for fresh initialization testing |

These names describe the current development environment. Other developers may use different database names, provided their connection strings are configured correctly.

The original database must not be modified without an appropriate backup, migration review, and explicit approval.

## 5. Fresh Database Initialization

### Step 1: Create an Empty Database

Connect to the appropriate SQL Server instance using SSMS.

Create a new database using a unique name.

Example:

    CREATE DATABASE [BIITDigitalLibraryDB_New]
    COLLATE SQL_Latin1_General_CP1_CI_AS;

The database must be empty before executing the original schema script.

Do not reuse an existing populated database for this procedure.

### Step 2: Execute the Original Schema Script

Open the following file in SSMS:

    database/scripts/001_OriginalSchema.sql

Select the newly created database from the database selection dropdown.

Verify the execution target:

    SELECT DB_NAME() AS ExecutionTarget;

Confirm that the returned database name is the intended new database.

Enable SQLCMD Mode if using the following execution safeguard:

    :ON ERROR EXIT

This instruction may be temporarily added at the beginning of the execution copy to stop processing after an SQL error.

Do not save environment-specific execution instructions into the repository schema script.

Execute the complete schema script once.

Important:

- The schema script is not idempotent.
- Do not execute it repeatedly against an initialized database.
- Do not execute it against the original application database.
- Do not ignore SQL execution errors.
- If execution fails, inspect the database before attempting recovery.
- Do not automatically drop existing objects or databases.

### Step 3: Configure the Backend Connection

Open Command Prompt and navigate to the backend API project directory:

    cd BIITDigitalLibrary.API

Configure a temporary connection string for the current CMD session.

Example:

    set "ConnectionStrings__DefaultConnection=Server=YOUR_SQL_SERVER_INSTANCE;Database=BIITDigitalLibraryDB_New;Trusted_Connection=True;TrustServerCertificate=True;"

Replace the SQL Server instance and database name with the appropriate local values.

This example uses Windows Authentication and is intended for local development.

TrustServerCertificate=True is a local development configuration and should not be treated as a production security configuration.

Do not commit database credentials or machine-specific secrets to Git.

### Step 4: Verify the Connection Target

Execute:

    dotnet ef dbcontext info

Confirm:

- The project builds successfully.
- ApplicationDbContext is selected.
- Microsoft.EntityFrameworkCore.SqlServer is the provider.
- The database name matches the intended new database.
- The SQL Server instance is correct.

Do not continue if the database target is incorrect.

### Step 5: Apply the Baseline Migrations

The original InitialCreate migration does not create the application tables.

Therefore, the original schema script must be executed before applying EF Core migrations.

The verified baseline migrations are:

    20261122010117_InitialCreate
    20261128062520_SynchronizeExistingSchema

Apply the verified baseline using an explicit connection string:

    dotnet ef database update 20261128062520_SynchronizeExistingSchema --connection "Server=YOUR_SQL_SERVER_INSTANCE;Database=BIITDigitalLibraryDB_New;Trusted_Connection=True;TrustServerCertificate=True;"

The synchronization migration:

- Preserves the existing application tables and columns.
- Converts five unique constraints into equivalent unique indexes.
- Adds three supporting non-unique indexes.
- Aligns the migration baseline with the existing EF Core model.
- Preserves the original triggers and stored procedure.

Future migrations must be applied according to the corresponding development documentation.

### Step 6: Verify Migration Status

Execute:

    dotnet ef migrations list

At the verified baseline, both migrations should be recorded as applied.

Execute:

    dotnet ef migrations has-pending-model-changes

At the verified baseline source revision, the expected result is:

    No changes have been made to the model since the last migration.

This command compares the current EF Core model with its migration snapshot. It does not independently verify every SQL Server database object or constraint.

### Step 7: Verify Database Integrity

Execute the following command in SSMS after replacing the database name as required:

    DBCC CHECKDB ([BIITDigitalLibraryDB_New])
    WITH NO_INFOMSGS, ALL_ERRORMSGS;

Investigate any reported consistency or allocation errors before continuing development.

## 6. Expected Baseline Structure

After successful original schema initialization and baseline migration execution, the application database should contain:

| Database Object | Expected Count |
|---|---:|
| Application tables | 9 |
| Application columns | 43 |
| Identity columns | 9 |
| Primary keys | 9 |
| Foreign keys | 9 |
| Standalone unique indexes | 5 |
| Non-unique nonclustered indexes | 7 |
| Unique constraints | 0 |
| Check constraints | 9 |
| Default constraints | 2 |
| Enabled application triggers | 2 |
| Application stored procedures | 1 |
| Applied baseline migrations | 2 |

The EF Core migration history table is additional to the nine application tables.

These counts describe the verified baseline and will change as new database migrations are implemented.

## 7. Verification Results

Fresh database initialization was tested on 30 November 2026 using the isolated BIITDigitalLibraryDB_InitTest database.

The following checks were completed successfully:

- Original schema initialization
- Application table and column comparisons
- Column type and nullability comparisons
- Identity column verification
- Primary key and foreign key verification
- Index structure comparisons
- Check constraint comparisons
- Default constraint verification
- Trigger and stored procedure availability
- EF Core baseline migration execution
- Post-migration structural verification
- Database integrity verification using DBCC CHECKDB
- SQL module runtime testing
- Temporary test record cleanup
- EF Core migration status verification
- EF Core model snapshot synchronization

All eight runtime checks for the existing triggers and stored procedure passed.

Temporary test records were rolled back successfully.

All nine application tables contained zero records after cleanup.

The development connection target was subsequently restored to BIITDigitalLibraryDB_Test.

## 8. Existing SQL Modules

The original database contains the following SQL modules:

### Article Citation Trigger

    TR_ArticleCitation_UpdateArticleCount

Maintains the Article.CitationCount value following supported citation insertion and deletion operations.

### Author Reference Trigger

    TR_ArticleReference_UpdateAuthorCount

Maintains the Author.CitationCount value based on the existing ArticleReference relationships following supported insertion and deletion operations.

### Missed Reference Reconciliation Procedure

    dbo.usp_ReconcileMissedReferencesForAuthor

Reconciles missed references using normalized author-name matching according to the original database implementation.

This procedure is retained for compatibility. Its existing name-based matching behavior is not sufficient to establish reliable academic publication identity.

## 9. Existing Check Constraints

The original schema contains the following check constraints:

| Constraint | Purpose |
|---|---|
| CK_Article_CitationCount | Prevents negative article citation counts |
| CK_ArticleCitation_NoSelfCitation | Prevents an article from citing itself |
| CK_ArticlePageRange_Pages | Validates article page ranges |
| CK_Author_CitationCount | Prevents negative author citation counts |
| CK_Magazine_Issue | Validates magazine issue values |
| CK_Magazine_Volume | Validates magazine volume values |
| CK_Magazine_Year | Validates magazine publication years |
| CK_MissedReferences_Pages | Validates available reference page values |
| CK_Users_Role | Restricts stored user role values |

These constraints already exist in SQL Server.

Their EF Core representation must be reviewed during subsequent database improvements to avoid duplicate constraint creation or accidental removal.

## 10. Known Limitations and Observations

### Duplicate Execution Incident

During initialization testing, a subsequent execution attempt reported that the Article table already existed.

Inspection confirmed that the original schema objects had already been created during an earlier execution.

The exact cause of the repeated execution was not established.

No existing tables were dropped or recreated to bypass the error. Structural comparisons and runtime verification were performed before continuing.

### SQL Module Definition Differences

The recreated triggers and stored procedure were not byte-for-byte identical to their original SQL Server definitions.

Observed differences included generated identifier formatting, whitespace, and line endings.

The inspected module logic appeared equivalent, and the selected runtime tests passed.

These results do not establish complete behavioral equivalence under every possible workload.

### Testing Scope

The initialization tests were performed on isolated databases without real application records.

The following remain outside the verified testing scope:

- Concurrent database operations
- Large populated database migration testing
- Complete academic reference matching accuracy
- Production deployment and security validation
- All possible trigger and stored procedure execution paths

Rolled-back identity inserts may still advance SQL Server identity counters.

### EF Core Limitations

The absence of pending EF Core model changes does not guarantee that all manually managed SQL Server objects are represented in the EF Core model.

The existing check constraints, triggers, and stored procedure require explicit consideration during future migrations.

## 11. Data Initialization

The original schema script initializes database structure only.

Real academic publications, articles, authors, page ranges, references, and citation relationships must be imported separately using verified source data.

Synthetic runtime testing records must not be treated as academic seed data.

Verified data preparation and import procedures will be documented separately.

## 12. Safety Guidelines

- Maintain verified database backups before schema modifications.
- Review generated migrations before applying them.
- Use isolated databases for development and testing.
- Verify the database connection target before every migration.
- Preserve original academic source documents.
- Never commit database backups or sensitive credentials to Git.
- Do not invent academic records or citation relationships.
- Do not delete the original database as part of routine development.
- Document schema changes and verification results.
- Apply changes to the original database only after successful testing and explicit approval.

## 13. Maintenance Policy

The original schema script is a historical initialization baseline.

Future database improvements should be introduced through reviewed EF Core migrations and supporting SQL scripts where required.

Do not silently modify the original baseline to represent later schema changes.

Update the related database, testing, progress, and architecture decision documentation whenever the database initialization process changes.

## 14. Related Documentation

- [Project README](../README.md)
- [Database Documentation](../docs/DATABASE.md)
- [Architecture Documentation](../docs/ARCHITECTURE.md)
- [Testing Documentation](../docs/TESTING.md)
- [Architecture Decisions](../docs/DECISIONS.md)
- [Development Progress](../docs/PROGRESS.md)
- [Changelog](../CHANGELOG.md)

---

Project: BIIT Digital Library — Reference & Citation Management System

Database initialization baseline verified: 30 November 2026

Status: Fresh baseline initialization verified on an isolated local SQL Server database. Future metadata migrations and verified academic data initialization remain pending.
