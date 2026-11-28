# BIIT Digital Library - Testing Documentation

## 1. Document Status

Date: 28 November 2026

This document records completed baseline tests,
observed results, known defects and planned
functional and integration testing.

Planned tests must not be reported as passed
until they have actually been executed.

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
- Primary keys.
- Foreign keys.
- Unique constraints.
- Identity columns.
- Existing indexes.
- Migration history table.

This was a structural inspection.

### DB-002 - Foreign Key Configuration

Status: PASS

All nine existing foreign keys were
enabled and trusted.

Functional rejection of invalid records
requires separate testing.

### DB-003 - Citation Trigger Inspection

Status: PARTIAL

Both existing citation count triggers
were inspected.

Runtime insertion, deletion and update
behavior has not yet been tested.

### DB-004 - Stored Procedure Inspection

Status: PARTIAL

The existing missed reference reconciliation
stored procedure was inspected.

Functional execution has not yet been tested.

Name-only matching and metadata loss risks
were identified.

### DB-005 - Migration Consistency

Status: FAIL

The existing Entity Framework migration
snapshot contains no application entities.

The SQL Server database contains nine
application tables.

Safe migration reconciliation is required.

### DB-006 - Database Backup Verification

Status: PASS

A full copy-only database backup was created.

Verification command:

RESTORE VERIFYONLY
FROM DISK = N'G:\FYP_Backups\Database\BIITDigitalLibraryDB_Original_2026-11-28.bak'
WITH CHECKSUM;

The verification completed successfully.

### DB-007 - Database Restoration

Status: PENDING

An actual restoration test has not yet
been performed.

Backup verification must not be treated
as a successful restoration test.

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

## 11. Planned Database Integrity Tests

| Test ID | Test Scenario | Status |
|---|---|---|
| DB-008 | Insert valid magazine | Pending |
| DB-009 | Insert valid article | Pending |
| DB-010 | Preserve original author order | Pending |
| DB-011 | Invalid foreign key rejection | Pending |
| DB-012 | Duplicate authorship prevention | Pending |
| DB-013 | Duplicate citation prevention | Pending |
| DB-014 | Single citation insertion | Pending |
| DB-015 | Multiple citation insertion | Pending |
| DB-016 | Citation deletion | Pending |
| DB-017 | Multiple citation deletion | Pending |
| DB-018 | Citation relationship update | Pending |
| DB-019 | Author citation count integrity | Pending |
| DB-020 | Transaction rollback | Pending |
| DB-021 | Reference review persistence | Pending |
| DB-022 | Printed and physical page integrity | Pending |
| DB-023 | Department and area relationships | Pending |
| DB-024 | Migration synchronization | Pending |

Database integrity tests should use an
isolated test database or controlled
test transactions wherever appropriate.

Verified academic records must not be
damaged during testing.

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

After significant changes, retest:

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

Previously working features must not
be broken by new implementations.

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

The development environment and original
backend integration are operational.

Database structure has been inspected
and the original backup has been verified.

Significant parser accuracy limitations
and migration inconsistencies remain.

Complete application functionality,
authentication, database operations,
reference matching and frontend integration
require implementation and testing.

No unsupported claim of complete system
readiness should be made.