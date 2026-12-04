# BIIT Digital Library - Testing Documentation

## 1. Document Status

Last updated: 28 November 2026

This document records completed baseline tests,
database migration verification, functional testing,
observed results, known defects and planned
functional and integration testing.

The original database backup has been successfully
restored into an isolated test database.

Baseline migration application, rollback and
reapplication have been practically verified.

A total of 28 database functional tests have passed.

Structural verification and SQL Server database
integrity checks have also completed successfully.

Planned tests must not be reported as passed
until they have actually been executed.

Passing baseline tests does not establish complete
application functionality or production readiness.

## 2. Testing Objectives

- Verify functional correctness.
- Verify database integrity.
- Verify API communication.
- Evaluate parser extraction accuracy.
- Verify authentication and authorization.
- Verify frontend consistency.
- Prevent regression of existing functionality.
- Prepare reliable FYP demonstration workflows.

## 3. Test Status Definitions

PASS:
The test was executed and its expected result
was successfully observed.

FAIL:
The test was executed but the expected result
was not achieved.

PENDING:
The test has not yet been executed.

BLOCKED:
The test cannot proceed because a required
feature or dependency is unavailable.

PARTIAL:
Only part of the expected behavior has
been verified.

## 4. Development Environment Testing

### ENV-001 - Flutter SDK

Status: PASS

Flutter SDK and Dart installation verified.

Flutter Doctor confirmed that the required
Android and web development tools were available.

Windows desktop development is outside the
current Flutter application target.

### ENV-002 - Flutter Web Execution

Status: PASS

The default Flutter counter application
successfully executed in Google Chrome.

### ENV-003 - Physical Android Device

Status: PASS

The default Flutter application was built,
installed and executed on a physical Android device.

Counter interaction was verified.

This confirms the development environment,
not the BIIT Digital Library application.

### ENV-004 - Flutter Hot Reload

Status: PASS

Flutter hot reload executed successfully
during physical device testing.

### ENV-005 - Git and GitHub

Status: PASS

Verified:

- Git installation.
- Git identity configuration.
- Local repository initialization.
- Initial backend baseline commit.
- Private GitHub repository.
- Main and develop branches.
- Remote branch tracking.
- Successful source code push.

## 5. Backend Baseline Testing

### API-001 - Backend Build

Command:

    dotnet build

Expected Result:

Backend builds without compilation errors.

Actual Result:

Build succeeded.

Status: PASS

### API-002 - Backend Startup

Command:

    dotnet run

Expected Result:

Backend application starts successfully.

Actual Result:

Application started in Development environment.

Local URL:

http://localhost:5139

Status: PASS

### API-003 - Swagger Availability

Expected Result:

Swagger displays existing API endpoints.

Actual Result:

Swagger displayed:

- GET /api/DatabaseTest
- POST /api/Parsing/upload
- GET /WeatherForecast

Status: PASS

### API-004 - SQL Server Connectivity

Endpoint:

GET /api/DatabaseTest

Expected Result:

Successful SQL Server connectivity.

Actual Result:

HTTP 200

    {
      "databaseConnected": true,
      "message": "SQL Server connection successful."
    }

Status: PASS

This verifies connectivity only, not complete
database functionality.

### API-005 - PDF Parsing Integration

Endpoint:

POST /api/Parsing/upload

Test file:

2025_11_1.pdf

Expected Result:

The backend executes the Python parser
and returns structured JSON.

Actual Result:

- HTTP 200.
- 33 extracted articles.
- 1883 extracted references.
- Structured JSON response received.

Status: PASS

This test verifies integration and execution.

It does not establish complete extraction
accuracy or verified database persistence.

## 6. Database Baseline Testing

### DB-001 - Database Structure

Status: PASS

Verified:

- Nine application tables.
- 43 application columns.
- Nine application primary keys.
- Nine foreign keys.
- Unique constraints and indexes.
- Identity columns.
- Two citation count default constraints.
- Two database triggers.
- One stored procedure.
- Migration history table.

The original database structure was inspected.

The restored test database structure was compared
against the original database before migration.

Post-migration structural verification was also
completed successfully.

### DB-002 - Foreign Key Configuration

Status: PASS

All nine existing foreign keys were verified as
enabled and trusted.

Existing NO_ACTION behavior was preserved during
baseline synchronization.

Functional rejection of invalid foreign key records
requires separate testing.

### DB-003 - Citation Trigger Inspection and Execution

Status: PARTIAL

Both existing citation count triggers were inspected
and practically tested on the isolated test database.

Article citation trigger tests: 7/7 passed.

Author citation trigger tests: 7/7 passed.

Verified behavior:

- Initial citation count.
- Single record insertion.
- Multiple record insertion.
- Single record deletion.
- Deletion of all related records.
- Bulk insertion.
- Bulk deletion.

Existing triggers handle INSERT and DELETE events.

UPDATE behavior is not implemented in the existing
triggers.

Concurrent operations and more complex multi-target
scenarios require further testing.

### DB-004 - Stored Procedure Inspection and Execution

Status: PARTIAL

The existing missed reference reconciliation
stored procedure was inspected and practically tested.

Functional test results: 9/9 passed.

Verified behavior:

- Exact author name matching.
- Case and whitespace normalization.
- Fallback when normalized author name is NULL.
- Distinct author and article relationship creation.
- Preservation of unrelated missed references.
- Removal of matched missed reference records.
- Author citation count synchronization.
- Duplicate prevention during repeated execution.
- Invalid author ID rejection.

The existing procedure remains name-based.

Passing these tests does not establish academic
reference matching accuracy.

Name ambiguity and metadata loss risks remain.

### DB-005 - Migration Consistency

Original audit status: FAIL

Current test database status: PASS

The original Entity Framework migration snapshot
contained no application entities despite the
existing nine application tables in SQL Server.

The original inconsistency was addressed through
the approved baseline synchronization migration:

20261128062520_SynchronizeExistingSchema

Verified:

- Current EF Core model snapshot contains all nine entities.
- Existing citation count defaults are mapped.
- Five unique constraints were converted into
  equivalent unique indexes.
- Three additional foreign key indexes were created.
- Existing application tables and columns were preserved.
- Baseline migration application succeeded.
- Migration rollback succeeded.
- Migration reapplication succeeded.
- No pending EF Core model changes remain.

The synchronization migration has only been applied
to the isolated test database.

The original database migration remains pending.

### DB-006 - Database Backup Verification

Status: PASS

A full copy-only database backup with checksum
was created on 28 November 2026.

Verification command:

```sql
RESTORE VERIFYONLY
FROM DISK = N'G:\FYP_Backups\Database\BIITDigitalLibraryDB_Original_2026-11-28.bak'
WITH CHECKSUM;
```

The verification completed successfully.

Backup size: 4,968,448 bytes.

### DB-007 - Database Restoration

Status: PASS

The original database backup was successfully
restored into:

BIITDigitalLibraryDB_Test

The restored database uses separate physical data
and log files.

The original database was not overwritten.

Restoration verification included:

- Database availability.
- Table and column comparison.
- Primary and foreign key inspection.
- Unique constraint and index inspection.
- Identity column configuration.
- Migration history comparison.
- Trigger and stored procedure definition comparison.
- Application record counts.
- SQL Server DBCC CHECKDB.

All restoration verification steps completed
successfully.

Actual database recovery has been demonstrated.

Independent external backup remains recommended.

### 6.1 Baseline Migration Testing Environment

Test date: 28 November 2026.

Original database: BIITDigitalLibraryDB.

Test database: BIITDigitalLibraryDB_Test.

Database provider: Microsoft.EntityFrameworkCore.SqlServer.

Entity Framework Core version: 8.0.34.

Development branch: feature/database-improvements.

All migration operations and synthetic record
functional tests were executed against the
isolated test database.

The target database was explicitly verified
before migration execution.

### 6.2 Unique Index Enforcement Tests

| Test ID | Test Scenario | Result |
|---|---|---|
| UQ-001 | Duplicate user email rejection | PASS |
| UQ-002 | Duplicate author and article relationship rejection | PASS |
| UQ-003 | Duplicate author reference relationship rejection | PASS |
| UQ-004 | Duplicate article page range rejection | PASS |
| UQ-005 | Duplicate article citation pair rejection | PASS |

Expected result:

Duplicate records must be rejected by the
corresponding unique index.

Actual result:

All five duplicate insertion attempts were
rejected with SQL Server error 2601.

Total tests: 5.

Passed: 5.

Failed: 0.

### 6.3 Article Citation Trigger Tests

Trigger:

TR_ArticleCitation_UpdateArticleCount

| Test ID | Test Scenario | Expected Count | Actual Count | Result |
|---|---|---:|---:|---|
| ACT-001 | Initial citation count | 0 | 0 | PASS |
| ACT-002 | Insert first citation | 1 | 1 | PASS |
| ACT-003 | Insert second citation | 2 | 2 | PASS |
| ACT-004 | Delete one citation | 1 | 1 | PASS |
| ACT-005 | Delete remaining citation | 0 | 0 | PASS |
| ACT-006 | Bulk insert two citations | 2 | 2 | PASS |
| ACT-007 | Bulk delete citations | 0 | 0 | PASS |

Total tests: 7.

Passed: 7.

Failed: 0.

The trigger correctly maintained the tested
article citation counts during INSERT and DELETE
operations.

### 6.4 Author Citation Trigger Tests

Trigger:

TR_ArticleReference_UpdateAuthorCount

| Test ID | Test Scenario | Expected Count | Actual Count | Result |
|---|---|---:|---:|---|
| AUT-001 | Initial citation count | 0 | 0 | PASS |
| AUT-002 | Insert first reference relationship | 1 | 1 | PASS |
| AUT-003 | Insert second reference relationship | 2 | 2 | PASS |
| AUT-004 | Delete one relationship | 1 | 1 | PASS |
| AUT-005 | Delete remaining relationship | 0 | 0 | PASS |
| AUT-006 | Bulk insert two relationships | 2 | 2 | PASS |
| AUT-007 | Bulk delete relationships | 0 | 0 | PASS |

Total tests: 7.

Passed: 7.

Failed: 0.

The trigger correctly maintained the tested
author reference counts during INSERT and DELETE
operations.

The existing author citation count represents
distinct referencing article relationships.

It must not automatically be interpreted as the
sum of citations received by authored publications.

### 6.5 Stored Procedure Functional Tests

Stored procedure:

dbo.usp_ReconcileMissedReferencesForAuthor

| Test ID | Test Scenario | Expected | Actual | Result |
|---|---|---:|---:|---|
| SP-001 | Exact name matching | 1 | 1 | PASS |
| SP-002 | Case and whitespace normalization | 1 | 1 | PASS |
| SP-003 | NULL normalized name fallback | 1 | 1 | PASS |
| SP-004 | Distinct relationship creation | 3 | 3 | PASS |
| SP-005 | Unrelated missed reference preserved | 1 | 1 | PASS |
| SP-006 | Matched missed references remaining | 0 | 0 | PASS |
| SP-007 | Updated author citation count | 3 | 3 | PASS |
| SP-008 | Relationship count after repeated execution | 3 | 3 | PASS |
| SP-009 | Invalid author ID error number | 50001 | 50001 | PASS |

Total tests: 9.

Passed: 9.

Failed: 0.

The procedure behaved as expected for the tested
synthetic records.

These tests verify existing procedure behavior,
not verified publication-level reference matching.

### 6.6 Combined Functional Testing Results

| Testing Category | Executed | Passed | Failed |
|---|---:|---:|---:|
| Unique index enforcement | 5 | 5 | 0 |
| Article citation trigger | 7 | 7 | 0 |
| Author citation trigger | 7 | 7 | 0 |
| Stored procedure | 9 | 9 | 0 |
| Total | 28 | 28 | 0 |

Pass rate for executed functional tests: 100%.

This pass rate applies only to the 28 executed
baseline database functional tests.

It is not an overall application testing pass rate.

### 6.7 Migration Rollback Testing

Status: PASS

The baseline synchronization migration was rolled
back to:

20261122010117_InitialCreate

Verified rollback behavior:

- Three additional foreign key indexes removed.
- Five standalone unique indexes removed.
- Five original unique constraints restored.
- Original migration history restored.
- Existing application tables preserved.
- Existing application columns preserved.
- Trigger and stored procedure definitions preserved.
- Application record counts remained zero.

Rollback structural verification:

Checks executed: 11.

Passed: 11.

Failed: 0.

Additional column and index comparisons returned
no differences against the original database.

All three inspected SQL module definitions matched.

### 6.8 Migration Reapplication and Final Structural Checks

Status: PASS

The baseline synchronization migration was
successfully reapplied to the isolated test database.

| Structural Check | Expected | Actual | Result |
|---|---:|---:|---|
| Application tables | 9 | 9 | PASS |
| Application columns | 43 | 43 | PASS |
| Application primary keys | 9 | 9 | PASS |
| Application foreign keys | 9 | 9 | PASS |
| Unique constraints | 0 | 0 | PASS |
| Standalone unique indexes | 5 | 5 | PASS |
| Nonclustered application indexes | 12 | 12 | PASS |
| Citation count default constraints | 2 | 2 | PASS |
| Database triggers | 2 | 2 | PASS |
| Stored procedures | 1 | 1 | PASS |
| Test database migration history records | 2 | 2 | PASS |

The final verification script reported 13/13
checks passed, including the structural checks
summarized above.

The original database retained its original
migration history record.

All nine application tables in both databases
contained zero records.

### 6.9 SQL Server Database Integrity Check

Status: PASS

Verification command:

```sql
DBCC CHECKDB (N'BIITDigitalLibraryDB_Test')
WITH NO_INFOMSGS, ALL_ERRORMSGS;
```

Observed result:

Commands completed successfully.

No database integrity errors were reported.

### 6.10 Test Transaction Cleanup

Status: PASS

Synthetic application records were inserted using
controlled test transactions.

Test transactions were rolled back after verification.

Application record counts were checked following
functional testing and final migration reapplication.

All nine application tables contained zero records.

Transaction cleanup was separately checked during
functional testing.

SQL Server identity counters may advance during
rolled-back insertions.

Identity counters were not reset after testing.

### 6.11 Final EF Core and Backend Build Verification

Status: PASS

Commands executed:

```text
dotnet ef dbcontext info
dotnet ef migrations list
dotnet ef migrations has-pending-model-changes
dotnet build
```

Verified results:

- DbContext: ApplicationDbContext.
- Target database: BIITDigitalLibraryDB_Test.
- Applied migrations: 2.
- Pending migrations: 0.
- Pending model changes: None.
- Target framework: .NET 8.0.
- Backend build: Successful.
- Final build duration: 4.1 seconds.

### 6.12 Remaining Testing Limitations

The following scenarios remain unverified or
require additional implementation:

- Migration preservation of populated academic records.
- Fresh database initialization.
- Original database migration application.
- Functional invalid foreign key rejection.
- Citation relationship UPDATE behavior.
- Concurrent citation operations.
- Concurrent stored procedure execution.
- Complex multi-target trigger operations.
- Academic author identity resolution.
- Verified publication-level reference matching.
- Index performance on populated academic datasets.
- Full database and API integration.

Baseline testing results must not be used to
claim completion of these scenarios.

## 7. Parser Baseline Evaluation

### PAR-001 - PDF Processing

Status: PASS

The tested academic magazine was
successfully processed.

### PAR-002 - Article Extraction

Status: PARTIAL

33 articles were extracted from the
tested publication.

Complete independent article-level
ground truth validation remains pending.

### PAR-003 - Article Author Extraction

Status: FAIL

The first tested article contains six
verified authors.

The existing parser extracted only one
of those authors.

Observed author recall for this article:

1 / 6 x 100 = 16.67%

This is a sample-level result.

### PAR-004 - Reference Number Coverage

Status: FAIL

The first tested article contains
76 numbered references.

The parser extracted 72 references.

References numbered 1 through 4 were missing.

Observed reference-number coverage:

72 / 76 x 100 = 94.74%

This is not complete reference metadata accuracy.

### PAR-005 - Reference Page Validation

Status: FAIL

Three reversed reference page ranges
were identified in the tested JSON output.

### PAR-006 - Printed Page Extraction

Status: FAIL

The existing parser provides physical
PDF page ranges but does not separately
preserve printed publication page numbers.

### PAR-007 - Multiple Layout Support

Status: PENDING

Reliable extraction across multiple
publishers and layouts has not yet
been established.

### PAR-008 - Complete Accuracy Evaluation

Status: PENDING

A manually verified ground truth dataset
must be prepared before reporting
overall extraction accuracy.

## 8. Planned Authentication Tests

| Test ID | Test Scenario | Status |
|---|---|---|
| AUTH-001 | Valid student registration | Pending |
| AUTH-002 | Duplicate email rejection | Pending |
| AUTH-003 | Invalid registration input | Pending |
| AUTH-004 | Secure password hashing | Pending |
| AUTH-005 | Valid student login | Pending |
| AUTH-006 | Valid librarian login | Pending |
| AUTH-007 | Incorrect password rejection | Pending |
| AUTH-008 | Invalid or expired token | Pending |
| AUTH-009 | Unauthorized endpoint access | Pending |
| AUTH-010 | Student accessing librarian API | Pending |
| AUTH-011 | Prevent librarian self-registration | Pending |
| AUTH-012 | Logout and local session cleanup | Pending |
| AUTH-013 | Protected route navigation | Pending |

Authentication tests require the planned
authentication implementation.

## 9. Planned Student Functionality Tests

| Test ID | Test Scenario | Status |
|---|---|---|
| STU-001 | Student dashboard | Pending |
| STU-002 | Digital library browsing | Pending |
| STU-003 | Publication list retrieval | Pending |
| STU-004 | Exact publication title search | Pending |
| STU-005 | Author name search | Pending |
| STU-006 | Department filtering | Pending |
| STU-007 | Department-dependent area filtering | Pending |
| STU-008 | Publication year filtering | Pending |
| STU-009 | Combined search and filters | Pending |
| STU-010 | Empty search results | Pending |
| STU-011 | Publication details | Pending |
| STU-012 | Meaningful related publications | Pending |
| STU-013 | Citation-based related result sorting | Pending |
| STU-014 | Integrated PDF reader | Pending |
| STU-015 | Automatic article page navigation | Pending |
| STU-016 | APA 7 reference generation | Pending |
| STU-017 | APA 7 in-text citation generation | Pending |
| STU-018 | Copy formatted citation | Pending |
| STU-019 | Clickable citation count | Pending |
| STU-020 | Distinct citing article list | Pending |
| STU-021 | Citing article details | Pending |
| STU-022 | Author exploration | Pending |
| STU-023 | Author profile | Pending |
| STU-024 | Most cited publications | Pending |
| STU-025 | Most cited authors | Pending |
| STU-026 | Citation analytics | Pending |

## 10. Planned Librarian Functionality Tests

| Test ID | Test Scenario | Status |
|---|---|---|
| LIB-001 | Librarian dashboard | Pending |
| LIB-002 | Digital library management | Pending |
| LIB-003 | Valid PDF upload | Pending |
| LIB-004 | Empty file rejection | Pending |
| LIB-005 | Invalid extension rejection | Pending |
| LIB-006 | Invalid PDF content rejection | Pending |
| LIB-007 | Oversized file rejection | Pending |
| LIB-008 | Document type selection | Pending |
| LIB-009 | Parsing progress | Pending |
| LIB-010 | Extraction results display | Pending |
| LIB-011 | Magazine metadata review | Pending |
| LIB-012 | Article and author review | Pending |
| LIB-013 | Reference review | Pending |
| LIB-014 | Candidate reference matching | Pending |
| LIB-015 | Confirm correct match | Pending |
| LIB-016 | Reject incorrect match | Pending |
| LIB-017 | Preserve unmatched references | Pending |
| LIB-018 | Verified database persistence | Pending |
| LIB-019 | Duplicate publication prevention | Pending |
| LIB-020 | Updated citation counts | Pending |
| LIB-021 | Librarian analytics | Pending |
| LIB-022 | Permanent PDF storage | Pending |
| LIB-023 | Parsing failure recovery | Pending |
| LIB-024 | Simultaneous parsing requests | Pending |

## 11. Database Integrity Test Tracker

| Test ID | Test Scenario | Status |
|---|---|---|
| DB-008 | Insert valid magazine | PASS |
| DB-009 | Insert valid article | PASS |
| DB-010 | Preserve original author order | BLOCKED |
| DB-011 | Invalid foreign key rejection | PENDING |
| DB-012 | Duplicate authorship prevention | PASS |
| DB-013 | Duplicate citation prevention | PASS |
| DB-014 | Single citation insertion | PASS |
| DB-015 | Multiple citation insertion | PASS |
| DB-016 | Citation deletion | PASS |
| DB-017 | Multiple citation deletion | PASS |
| DB-018 | Citation relationship update | PENDING |
| DB-019 | Author citation count integrity | PARTIAL |
| DB-020 | Transaction rollback | PASS |
| DB-021 | Reference review persistence | BLOCKED |
| DB-022 | Printed and physical page integrity | BLOCKED |
| DB-023 | Department and area relationships | BLOCKED |
| DB-024 | Migration synchronization | PARTIAL |
| DB-025 | Duplicate user email rejection | PASS |
| DB-026 | Duplicate article page range rejection | PASS |
| DB-027 | Duplicate author reference rejection | PASS |
| DB-028 | Existing reconciliation procedure behavior | PASS |
| DB-029 | Migration rollback on test database | PASS |
| DB-030 | Migration reapplication on test database | PASS |
| DB-031 | Final test database integrity check | PASS |
| DB-032 | Populated data migration preservation | PENDING |
| DB-033 | Fresh database initialization | PENDING |
| DB-034 | Concurrent citation operations | PENDING |
| DB-035 | Concurrent reference reconciliation | PENDING |
| DB-036 | Temporary application record cleanup | PASS |
| DB-037 | Original database migration application | PENDING |
| DB-038 | Index performance evaluation | PENDING |

### 11.1 Test Status Clarifications

DB-008 and DB-009:

Valid synthetic magazine and article records were
successfully inserted as prerequisites for the
executed database functional tests.

This does not establish complete publication
creation API functionality.

DB-019:

Existing author reference count INSERT and DELETE
behavior passed the executed tests.

UPDATE behavior, concurrency and future citation
ranking semantics remain unverified.

DB-024:

Migration synchronization passed on the isolated
test database.

Original database migration and fresh database
initialization remain pending.

Blocked tests require the corresponding functional
schema improvements or application features.

The tracker includes overlapping verification
scenarios and must not be added to the 28 executed
functional tests as additional independent tests.

Database integrity tests should use an isolated
test database or controlled test transactions
wherever appropriate.

Verified academic records must not be damaged
during testing.

## 12. APA 7 Testing

Required scenarios:

- Single author.
- Two authors.
- Three or more authors.
- Twenty authors.
- Twenty-one or more authors.
- Original author order.
- Author surname and initials.
- Correct author separators.
- Publication year.
- Article title formatting.
- Journal title formatting.
- Volume and issue formatting.
- Printed page ranges.
- DOI formatting where available.
- Parenthetical in-text citation.
- Narrative in-text citation.
- Missing bibliographic information.

Reference list formatting and in-text
citation formatting must be tested separately.

Expected results must be based on
verified APA 7 rules and real publication data.

## 13. PDF Reader Testing

Required scenarios:

- Open a valid original magazine PDF.
- Navigate to the first article.
- Navigate to an article in the middle.
- Navigate to the final article.
- Handle printed and physical page differences.
- Reject invalid physical page numbers.
- Handle missing PDF files.
- Handle unavailable backend connection.
- Handle unauthorized PDF requests.
- Verify navigation on a physical Android device.

The PDF reader must navigate using verified
physical PDF page numbers.

## 14. Parser Accuracy Testing

The parser must be evaluated using manually
verified academic publications.

Required evaluation categories:

- Article detection.
- Article title extraction.
- Author extraction.
- Author sequence.
- Physical PDF page ranges.
- Printed publication page ranges.
- Reference detection.
- Referenced author extraction.
- Reference title extraction.
- Publication year extraction.
- Reference page extraction.
- DOI extraction where available.

Evaluation metrics:

- Precision.
- Recall.
- F1 score.
- Field-level accuracy.

Matching criteria and evaluation datasets
must be documented before reporting results.

See PARSER.md for additional details.

## 15. Reference Matching Tests

Required scenarios:

- Exact verified publication match.
- Matching DOI where available.
- Matching title and publication year.
- Different authors with identical names.
- Similar titles representing different works.
- Incomplete author information.
- Missing publication year.
- Ambiguous candidate matches.
- Incorrect candidate rejection.
- Manual librarian confirmation.
- Duplicate citation relationship prevention.
- Preservation of unresolved references.
- Prevention of invalid self-referencing
  article relationships.

An author name match alone must not
establish a verified article citation.

## 16. Flutter Testing Strategy

### Unit Tests

Test independent logic such as:

- Input validation.
- Model serialization.
- ViewModel state transitions.
- Error handling.
- Utility functions.

### Widget Tests

Test important interface behavior:

- Login form.
- Form validation.
- Loading indicators.
- Error states.
- Empty states.
- Publication cards.
- Search filters.
- Navigation interactions.

### Integration Tests

Test complete user workflows involving:

- Screens.
- State management.
- Repositories.
- API communication.
- Authentication.
- Backend responses.

### Physical Device Tests

Verify:

- Android application installation.
- Screen responsiveness.
- Navigation.
- Network communication.
- PDF reader functionality.
- Complete student and librarian workflows.

## 17. Cross-Platform Consistency Testing

All three frontend applications must be
tested against the same backend.

Platforms:

- Flutter.
- React Native.
- ReactJS.

Verify consistent:

- Authentication behavior.
- User roles.
- Publication records.
- Search results.
- Department and area filters.
- Author information.
- APA 7 formatting.
- Citation counts.
- Citing article lists.
- Reference review behavior.
- Database persistence.

Visual layouts may differ according to
platform requirements.

Core functionality and academic data
must remain consistent.

## 18. Error and Recovery Testing

Required scenarios:

- Backend unavailable.
- Network connection failure.
- Invalid API response.
- Empty database results.
- Invalid user input.
- Unauthorized request.
- Expired authentication token.
- Missing PDF file.
- Parser execution failure.
- Invalid generated JSON.
- Database operation failure.
- Interrupted upload.
- Safe retry behavior.

Users must receive understandable error
messages without exposure of internal
implementation details.

## 19. Student End-to-End Demo Test

Required workflow:

    Login
      |
    Student Dashboard
      |
    Digital Library
      |
    Search and Filters
      |
    Publication Details
      |
    Integrated PDF Reader
      |
    Automatic Article Page Navigation
      |
    APA 7 Reference
      |
    Click Citation Count
      |
    View Citing Articles

Current status: PENDING

## 20. Librarian End-to-End Demo Test

Required workflow:

    Librarian Login
      |
    Dashboard
      |
    Upload PDF
      |
    Document Type Selection
      |
    Parsing
      |
    Extraction Results
      |
    Reference Matching
      |
    Manual Review
      |
    Confirm Verified Match
      |
    Save to SQL Server
      |
    Updated Library and Citation Records

Current status: PENDING

## 21. Test Execution Record Template

For each executed test, record:

Test ID:
Feature:
Date:
Tester:
Application version:
Git commit:
Environment:
Preconditions:
Test input:
Execution steps:
Expected result:
Actual result:
Status:
Evidence:
Identified defect:
Retest result:

Test evidence may include screenshots,
API responses, database query results
or relevant application logs.

Sensitive information must be removed
from shared test evidence.

## 22. Defect Priority

Critical:

Prevents a core demonstration workflow
or causes serious data or security issues.

High:

Major functionality fails or produces
incorrect academic information.

Medium:

Functionality works partially but
requires correction.

Low:

Minor visual or usability issue that
does not prevent core functionality.

Critical and high-priority defects
must receive priority before the demo.

## 23. Regression Testing

After significant changes, retest relevant existing
functionality:

- Backend build.
- Database connectivity.
- Existing API endpoints.
- Authentication.
- Publication retrieval.
- Search functionality.
- PDF navigation.
- Citation integrity.
- Parser integration.
- Affected frontend workflows.

Previously working features must not be broken
by new implementations.

### 23.1 Database Regression Baseline

The following verified baseline tests must be
considered during subsequent database improvements:

- Database structure verification.
- Unique index enforcement.
- Article citation trigger behavior.
- Author citation trigger behavior.
- Existing stored procedure behavior.
- Migration application.
- Migration rollback.
- Migration reapplication.
- Database integrity verification.
- EF Core model and migration consistency.

The current baseline contains 28 successfully
executed database functional tests.

Future changes to citation semantics or reference
matching may require corresponding test updates.

Expected behavior must not be changed merely to
make failing tests pass.

### 23.2 Migration Regression Requirements

Before approving a significant database migration:

1. Verify the intended test database.
2. Review the generated migration operations.
3. Verify a recoverable backup exists.
4. Execute the approved migration on the test database.
5. Inspect affected database structures.
6. Retest affected constraints and relationships.
7. Retest affected triggers and stored procedures.
8. Verify relevant existing data preservation.
9. Test rollback where appropriate.
10. Verify migration history and model consistency.
11. Record observed results and remaining limitations.

Fresh database initialization must be tested
separately from existing database migration.

Successful compilation alone is insufficient
evidence of database correctness.

### 23.3 Test Evidence Requirements

Record the following information for significant
test executions:

- Test date.
- Target database or environment.
- Test scenario.
- Expected result.
- Actual result.
- PASS, FAIL, PARTIAL, PENDING or BLOCKED status.
- Relevant error details.
- Cleanup verification.
- Remaining coverage limitations.

Do not report planned or unexecuted regression
tests as completed.

## 24. Testing Schedule

Testing must be performed throughout
development, not only at the end.

8 December 2026:

- Internal implementation target.
- Integration and critical defect review.

9 December 2026:

- Detailed technical and functional testing.
- Database and API testing.
- Cross-platform consistency testing.

10 December 2026:

- Code understanding.
- Technical explanation preparation.
- Viva questions and defect correction.

11 December 2026:

- Complete mock demonstration.
- Timed pitching practice.
- Final regression testing.
- Final backup verification.

12 December 2026:

- Final environment checks.
- Working demonstration.
- FYP pitching.

These dates are planning targets,
not guarantees of successful completion.

## 25. Feature Completion Criteria

A feature should only be marked complete
when:

1. Its requirements are understood.
2. Implementation is complete.
3. Relevant tests have passed.
4. Backend integration is verified.
5. Data integrity is maintained.
6. Error handling is implemented.
7. Documentation is updated.
8. The responsible developer understands
   the implementation.
9. Verified changes are committed to Git.

A high numerical completion percentage
must not replace successful verification
of critical demonstration workflows.

## 26. Current Testing Conclusion

Last updated: 28 November 2026.

The development environment and original backend
integration have been practically verified.

The original database structure has been inspected.

The original database backup has been verified
and successfully restored into an isolated
test database.

The original Entity Framework migration snapshot
inconsistency has been addressed through an
approved baseline synchronization migration.

Baseline migration application, rollback and
reapplication have been successfully verified
on the isolated test database.

### 26.1 Verified Database Testing Summary

| Verification | Result |
|---|---|
| Unique index enforcement | 5/5 PASS |
| Article citation trigger | 7/7 PASS |
| Author citation trigger | 7/7 PASS |
| Stored procedure execution | 9/9 PASS |
| Total functional tests | 28/28 PASS |
| Rollback structural checks | 11/11 PASS |
| Final structural checks | 13/13 PASS |
| Database restoration | PASS |
| SQL Server database integrity check | PASS |
| Pending EF Core model changes | None |
| Final backend build | PASS |
| Remaining temporary application records | 0 |

### 26.2 Remaining Testing Requirements

Significant parser accuracy limitations remain.

Further database schema improvements require
implementation and testing.

The original database has not received the
baseline synchronization migration.

Fresh database initialization and populated
academic data migration preservation remain
unverified.

Citation UPDATE behavior, concurrent database
operations and verified academic reference
matching require further development or testing.

Complete application functionality, authentication,
publication APIs, reference review, PDF navigation
and frontend integration remain subject to
implementation and verification.

### 26.3 Completion Assessment

The executed baseline database tests establish
a verified foundation for subsequent development.

The 100 percent pass rate applies only to the
28 executed baseline database functional tests.

Structural verification checks are recorded
separately from functional test totals.

No unsupported claim of complete database module
completion, overall FYP completion or production
readiness should be made.

## 27. Connectivity and Parser Reliability Testing - 4 December 2026

### Verified Results

| Test Scenario | Actual Result | Status |
|---|---|---|
| Flutter API client automated tests | 9/9 passed | PASS |
| Complete Flutter automated test suite | 10/10 passed | PASS |
| Flutter web to backend connectivity | Successful | PASS |
| Approved development CORS origin | Accepted | PASS |
| Unapproved CORS origin | No permission headers | PASS |
| Improved backend compilation | Successful | PASS |
| Real PDF upload: 2025_11_1.pdf | HTTP 200 | PASS |
| Article extraction count | 33 articles | PASS |
| Invalid file extension | HTTP 400 | PASS |
| Invalid PDF signature | HTTP 400 | PASS |
| Temporary parsing directory cleanup | No remaining entries | PASS |
| SQL Server connectivity regression | Connected | PASS |

### Pending Verification

- Concurrent PDF parsing requests.
- Runtime timeout enforcement.
- Complete JSON baseline comparison.
- Oversized and empty file rejection.
- Parser accuracy across different publication layouts.
- Complete Flutter upload and parsing workflow.
- Permanent PDF storage and database persistence.

The existing parser accuracy limitations remain unresolved.

These results verify connectivity and basic parser execution reliability, not complete academic extraction accuracy.

The revised evaluation schedule is recorded in PROGRESS.md. Earlier testing schedules are retained as historical planning records.