# Changelog

All significant changes to the BIIT Digital Library backend
will be documented in this file.

## [Unreleased]

### Added

- Dedicated test database: BIITDigitalLibraryDB_Test.
- Database migration synchronization using
  20261128062520_SynchronizeExistingSchema.
- Three additional foreign key indexes:
  - IX_ArticleCitation_CitedArticleID
  - IX_AuthorArticle_arid
  - IX_MissedReferences_arid
- Dedicated feature/database-improvements Git branch.

### Changed

- Synchronized the Entity Framework Core model snapshot
  with the existing nine-entity database model.
- Converted five existing unique constraints into
  equivalent unique indexes while preserving uniqueness.
- Configured existing Article and Author CitationCount
  default values in ApplicationDbContext.
- Preserved existing application tables, columns,
  primary keys, foreign keys, triggers and stored procedure.

### Verified

- Original database backup successfully restored into
  an isolated test database.
- Restored database structure and SQL module definitions
  compared against the original database.
- Baseline migration successfully applied, rolled back
  and reapplied on the test database.
- Unique index enforcement: 5/5 tests passed.
- Article citation trigger: 7/7 tests passed.
- Author citation trigger: 7/7 tests passed.
- Missed reference reconciliation procedure: 9/9 tests passed.
- Combined functional testing: 28/28 tests passed.
- Migration rollback structural verification:
  11/11 checks passed.
- Final structural verification: 13/13 checks passed.
- SQL Server DBCC CHECKDB completed successfully.
- All temporary application test records removed.
- Original database migration history remained unchanged.
- Entity Framework reported no pending model changes.
- Final .NET 8 backend build completed successfully.
- Database Implementation Phase 1 completed successfully.
- Approved migration baseline changes committed with
  Git commit 4426917.
- Feature branch successfully synchronized with GitHub.
- Local and remote commit hashes verified to match.

### Current Limitations

- Baseline migration has only been applied to the
  isolated test database.
- Original database migration requires separate approval.
- Fresh database initialization requires a reproducible
  original schema creation script and practical testing.
- Migration data preservation has not been tested
  against populated academic datasets.
- Existing citation triggers handle INSERT and DELETE
  operations but not UPDATE operations.
- Concurrent citation and reconciliation operations
  require further testing.
- Existing author reconciliation is name-based and
  does not establish verified publication-level matching.
- Identity counters may advance during rolled-back tests.

### Planned

- Database schema improvements
- Original database baseline migration after approval
- Fresh database initialization and verification
- Populated academic data migration testing
- Verified academic data seeding
- Authentication and role-based authorization
- Publication discovery and search APIs
- Department and area filtering
- PDF storage and article page navigation
- APA 7 citation formatting
- Reference matching and confirmation
- Citation analytics
- Python parser accuracy improvements
- Frontend integration

## [0.1.0] - 2026-11-28

### Existing Backend Baseline

- ASP.NET Core Web API targeting .NET 8.
- Entity Framework Core 8 integration.
- SQL Server database with nine application tables.
- Database connectivity testing endpoint.
- PDF upload and Python parser integration.
- Structured JSON extraction from academic PDFs.
- Existing database relationships and constraints.
- Article and author citation count triggers.
- Missed reference reconciliation stored procedure.

### Verified

- Backend build completed successfully.
- Backend application started successfully.
- SQL Server connectivity returned HTTP 200.
- PDF parsing endpoint returned HTTP 200.
- Parser extracted 33 articles and 1883 references
  from the tested magazine.
- Original backend source code backup created.
- SQL Server database backup created and validated
  using RESTORE VERIFYONLY.

### Development Environment

- Local Git repository initialized.
- Git ignore rules configured.
- Original baseline committed with ID d881806.
- Private GitHub repository created.
- Main and develop branches configured.
- Remote branch tracking verified.

### Documentation

- Initial README created and reviewed.
- Changelog introduced.
- Technical documentation directory created.
- System architecture documented in ARCHITECTURE.md.
- Existing and proposed API contracts documented in API_CONTRACTS.md.
- Database structure and improvement strategy documented in DATABASE.md.
- Python parser functionality and known limitations documented in PARSER.md.
- Testing strategy and baseline test results documented in TESTING.md.
- Development roadmap and progress tracking documented in PROGRESS.md.
- Approved technical decisions documented in DECISIONS.md.
- Demonstration and pitching strategy documented in DEMO_GUIDE.md.
- Clickable documentation links added to README.md.
- Verified functionality distinguished from planned implementation.

### Known Limitations

- Machine-specific configuration and parser paths.
- Empty Entity Framework migration snapshot.
- Application database tables contain no records.
- Authentication and authorization are not implemented.
- Parser author and reference extraction inaccuracies.
- Shared parser output file.
- No permanent PDF storage workflow.
- Reference matching requires further development.
- Database triggers require functional testing.
- Database backup restoration has not yet been tested.

### Notes

This version represents the original development baseline,
not a production-ready or fully implemented application.

Planned features must not be marked as completed until
implementation and relevant testing have been performed.

## Core Database Metadata Improvements — 2026-11-30

### Added

- AuthorOrder for original publication author sequence.
- Separate physical PDF page positions.
- Author sequence and page range validation constraints.
- Reproducible original database schema script.
- Database initialization documentation.

### Changed

- Printed academic page numbers are now nullable.
- Author sequence uniqueness enforced per article.
- Existing page range constraint updated.

### Verified

- Backend build successful.
- All 13 functional database tests passed.
- Migration rollback and reapplication successful.
- No pending EF Core model changes.

### Pending

- Final DBCC integrity confirmation.
- Latest migration verification on InitTest.
- Populated database metadata backfill strategy.

## Academic Classification — 2026-11-30

### Added

- Department and Area database entities.
- Optional article classification.
- Classification uniqueness and foreign key constraints.
- Area-based article filtering index.

### Verified

- Backend build successful.
- Structural verification passed.
- All 12 functional tests passed.
- Migration rollback and reapplication successful.
- No pending EF Core model changes.

## 2026-12-01 - Bibliographic Reference Storage

### Added

- BibliographicReference entity and table.
- BibliographicReferenceAuthor entity and table.
- Structured reference metadata storage.
- Original raw reference preservation.
- Ordered reference author storage.
- Reference review statuses.
- Optional internal article and author relationships.
- Reference integrity constraints and indexes.

### Verified

- Successful backend build.
- Successful EF Core migration.
- Structural database verification.
- 23 out of 23 functional tests passed.
- Successful migration rollback and reapplication.
- No pending model changes.

### Pending

- Citation synchronization.
- Reference matching services.
- Librarian review workflow.

## 2026-12-01 - Citation Integrity Improvements

### Improved

- Article citation count trigger.
- Author reference count trigger.
- UPDATE operation support.
- Old and new relationship count recalculation.

### Verified

- Single-row and multiple-row operations.
- All 18 functional tests passed.
- Aggregate count consistency.
- Migration rollback and reapplication.
- No pending EF Core model changes.

### Pending

- Automatic citation relationship synchronization.
- Concurrent transaction testing.
- Historical count repair.

### Database - User Integrity (2026-12-01)

- Added non-empty FullName, Email, and PasswordHash constraints.
- Preserved the existing Student/Librarian role constraint.
- Verified case-insensitive email uniqueness.
- Passed all 17 user integrity tests.
- Verified migration rollback and reapplication.
- Confirmed EF Core model synchronization.

### Database - Publication Metadata (2026-12-01)

- Added nullable DOI metadata to Article.
- Added reference source PDF page tracking.
- Added a non-unique DOI lookup index.
- Added positive source PDF page validation.
- Passed all 14 publication metadata tests.
- Verified migration rollback and reapplication.
- Confirmed EF Core model synchronization.

### Database - Final Structural Synchronization (2026-12-01)

- Completed comprehensive database structural verification.
- Synchronized seven legacy EF Core constraint mappings.
- Preserved all 22 existing SQL check constraints.
- Added a metadata-only synchronization migration.
- Verified all nine migrations in the test database.
- Confirmed EF Core model synchronization.

## 2026-12-01 - Database Schema Deployment

- Completed final database structural verification.
- Verified fresh database initialization.
- Applied all nine migrations to the original database.
- Verified database integrity and constraint health.
- Created and verified pre-migration and post-migration backups.
- Prepared the database foundation for frontend and API development.

## 2026-12-04 - Backend Connectivity and Parser Reliability

### Added

- Development CORS policy for Flutter web connectivity.
- Configurable Python executable and parser script path.
- Configurable parser execution timeout.
- Independent temporary files for parsing requests.
- PDF file signature validation.

### Improved

- Python process execution.
- Parser error handling.
- Temporary file cleanup.
- Backend portability.
- Isolation of parsing request output.

### Verified

- Successful Flutter web to backend connectivity.
- Successful SQL Server connectivity.
- Successful backend compilation.
- Real magazine PDF upload returned HTTP 200.
- Parser returned 33 extracted articles.
- Invalid file extension returned HTTP 400.
- Invalid PDF signature returned HTTP 400.
- Temporary parsing directory cleanup passed.

### Pending

- Concurrent upload testing.
- Runtime timeout verification.
- Complete JSON regression comparison.
- Parser extraction accuracy improvements.
- Permanent PDF storage.
- Flutter upload and parsing integration.
- Verified database persistence.