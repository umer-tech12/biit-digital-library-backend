# Changelog

All significant changes to the BIIT Digital Library backend
will be documented in this file.

## [Unreleased]

### Planned

- Database schema improvements
- Entity Framework migration synchronization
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