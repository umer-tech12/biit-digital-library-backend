# BIIT Digital Library - Development Progress

## 1. Project Information

Project:
BIIT Digital Library - Reference & Citation Management System

Institute:
Barani Institute of Information Technology (BIIT)

Project Stage:
Final Year Project - FYP-1

Last Updated:
28 November 2026

Internal Implementation Target:
8 December 2026

Working Demonstration and Pitching:
12 December 2026

## 2. Development Team

### Umer

Primary responsibilities:

- Flutter mobile application.
- Common backend development.
- SQL Server database development.
- Python parser improvements.
- Authentication and authorization.
- Reference matching and citation management.
- APA 7 formatting.
- PDF management and integration.
- Common API contracts.
- System architecture.
- Integration supervision.
- Primary technical documentation.

### Hashir Aftab Khattak

Primary responsibilities:

- React Native mobile application.
- Student functionality.
- Librarian functionality.
- Navigation and state management.
- Common backend API integration.
- Frontend testing.
- Technical explanation and pitching.

### Itrat Raza

Primary responsibilities:

- ReactJS web application.
- Student functionality.
- Librarian functionality.
- Navigation and state management.
- Common backend API integration.
- Frontend testing.
- Technical explanation and pitching.

All team members should contribute to verified
academic data preparation, testing, documentation
and demonstration preparation where appropriate.

## 3. Previous FYP Progress Meeting

Meeting Date:
24 November 2026

The Flutter UI presentation was reviewed
by Sir Shahid Jameel.

The presentation contained proposed UI designs
and did not establish complete functional
implementation of the application.

The next milestone requires a working system
demonstration and technical pitching.

## 4. Important Committee Requirements

- Use Google Scholar as functional inspiration.
- Use verified internal academic data.
- Do not depend on external data scraping.
- Support department and area filtering.
- Support exact publication searching.
- Display meaningfully related publications.
- Sort relevant publications by citation count.
- Display most cited authors and publications.
- Integrate the original magazine PDF reader.
- Automatically navigate to the article start page.
- Provide clickable article citation counts.
- Display verified citing articles.
- Generate accurate APA 7 references.
- Generate accurate APA 7 in-text citations.
- Preserve original author sequence.
- Prepare manually verified academic data.
- Compare parser output against ground truth.
- Improve parser accuracy across document layouts.

## 5. Phase 1 - Development Environment

Status: COMPLETED

Completed activities:

- Flutter SDK installation.
- Dart environment verification.
- Git installation.
- VS Code configuration.
- Flutter and Dart extensions.
- Android Studio installation.
- Android SDK configuration.
- Android command-line tools installation.
- Android SDK license acceptance.
- Android NDK installation.
- Flutter Doctor verification.
- Flutter web application testing.
- Physical Android device testing.
- Flutter hot reload testing.

The default Flutter test application was
successfully executed.

This does not establish implementation of
the BIIT Digital Library Flutter application.

## 6. Phase 2 - Existing Project Audit

Status: COMPLETED

### Backend Audit

- Existing project structure inspected.
- Controllers inspected.
- Program.cs inspected.
- Project dependencies inspected.
- Database configuration inspected.
- ApplicationDbContext inspected.
- All nine application models inspected.
- Existing migration files inspected.

### Python Parser Audit

- Existing parser source inspected.
- Existing JSON output inspected.
- Original academic PDF identified.
- Sample author extraction evaluated.
- Reference extraction issues identified.
- Physical and printed page differences verified.
- Parser limitations documented.

### Database Audit

- Existing tables inspected.
- Columns and data types inspected.
- Primary keys inspected.
- Foreign keys inspected.
- Unique constraints inspected.
- Indexes inspected.
- Identity columns inspected.
- Record counts inspected.
- Migration history inspected.
- Citation triggers inspected.
- Stored procedure inspected.

### Practical Backend Verification

- Backend build successful.
- Backend startup successful.
- Swagger available.
- SQL Server connectivity successful.
- PDF upload and parsing successful.
- Structured JSON response received.

The audit established the existing technical
baseline and identified required improvements.

## 7. Phase 3 - Planning and Preparation

Status: COMPLETED

Completion date: 28 November 2026.

### Approved Planning Tasks

- Development roadmap.
- Functional requirements.
- Weighted implementation checklist.
- Flutter modular architecture.
- Provider state management.
- Common backend architecture.
- Database improvement strategy.
- Team responsibilities.
- Git and backup strategy.

### Practical Preparation

| Task                                                    | Status    |
| ------------------------------------------------------- | --------- |
| Backup directory creation                               | Completed |
| Original backend backup                                 | Completed |
| Original database backup                                | Completed |
| Database backup verification                            | Completed |
| Git identity configuration                              | Completed |
| Existing repository inspection                          | Completed |
| Local backend repository setup                          | Completed |
| Private GitHub repository setup                         | Completed |
| Original baseline commit                                | Completed |
| Main and develop branches                               | Completed |
| Remote synchronization                                  | Completed |
| Technical documentation creation                        | Completed |
| Initial documentation review and corrections            | Completed |
| Initial documentation commit and remote synchronization | Completed |
| Database improvement preparation                        | Completed |
| EF Core command-line tool installation                  | Completed |
| Safe migration synchronization strategy                 | Approved  |
| Proposed database improvement design                    | Approved  |
| Controlled database modification sequence               | Approved  |

The original application source and database schema
were preserved throughout the preparation phase.

Subsequent source and test database modifications
belong to the actual database implementation phase.

### 7.1 Actual Database Implementation

Status: IN PROGRESS

Development started: 28 November 2026.

The approved database improvement strategy is being
implemented incrementally using an isolated test
database and a dedicated Git feature branch.

### 7.2 Database Implementation Phase 1 - Safety and Recovery

| Step | Task                                       | Status    |
| ---- | ------------------------------------------ | --------- |
| 1.1  | Verify Git repository baseline             | Completed |
| 1.2  | Create database improvement feature branch | Completed |
| 1.3  | Inspect database backup file information   | Completed |
| 1.4  | Restore isolated test database             | Completed |
| 1.5  | Verify restored database structure         | Completed |
| 1.6  | Configure safe test database targeting     | Completed |
| 1.7  | Synchronize and verify migration baseline  | Completed |

Completed major steps: 7 of 7.

### 7.3 Migration Baseline Synchronization

| Step  | Task                                           | Status    |
| ----- | ---------------------------------------------- | --------- |
| 1.7.1 | Verify active migration files and Git status   | Completed |
| 1.7.2 | Inspect model and snapshot differences         | Completed |
| 1.7.3 | Generate baseline migration                    | Completed |
| 1.7.4 | Review generated migration and SQL operations  | Completed |
| 1.7.5 | Prepare safe baseline synchronization          | Completed |
| 1.7.6 | Apply approved migration to test database      | Completed |
| 1.7.7 | Verify schema and functional behavior          | Completed |
| 1.7.8 | Finalize documentation and Git synchronization | Completed |

Completed migration baseline steps: 8 of 8.

### 7.4 Baseline Finalization

| Task                               | Status    |
| ---------------------------------- | --------- |
| Final EF Core verification         | Completed |
| Preliminary source code review     | Completed |
| Project documentation updates      | Completed |
| Final staged review and Git commit | Completed |
| GitHub push and final verification | Completed |

The baseline migration has been successfully applied,
rolled back and reapplied on the isolated test database.

All 28 executed database functional tests passed.

Rollback structural verification reported 11/11
checks passed.

Final structural verification reported 13/13
checks passed.

SQL Server DBCC CHECKDB completed successfully.

The original database remains unchanged.

### 7.5 Remaining Database Implementation

- Reproducible original database initialization.
- Fresh database initialization testing.
- Original database migration after separate approval.
- Author sequence implementation.
- Printed and physical page number separation.
- Academic department and area classification.
- Complete bibliographic reference storage.
- Reference review and confirmation support.
- Citation integrity improvements.
- User data integrity and authentication support.
- Verified academic data seeding.
- Database and API integration testing.

The current baseline synchronization establishes
a foundation for these improvements.

It does not establish completion of the full
database module.

## 8. Approved Functional Requirements

Total documented requirements: 68

| Requirement Category                  | Count |
| ------------------------------------- | ----- |
| Student requirements                  | 21    |
| Librarian requirements                | 19    |
| Backend and database requirements     | 16    |
| Quality and architecture requirements | 12    |
| Total                                 | 68    |

These requirements include functional,
technical and quality requirements.

They do not represent 68 independent
application screens or features.

## 9. Weighted Implementation Tracker

| Module                                   | Weight | Priority | Completion   |
| ---------------------------------------- | -----: | -------- | ------------ |
| Architecture and Foundation              |     7% | Critical | Not Assessed |
| Database and Verified Data               |    12% | Critical | Not Assessed |
| Authentication                           |     7% | Critical | Not Assessed |
| Student Digital Library                  |     8% | Critical | Not Assessed |
| Search, Filters and Related Publications |    12% | Critical | Not Assessed |
| PDF Reader and Page Navigation           |     9% | Critical | Not Assessed |
| APA 7 Formatting                         |     7% | Critical | Not Assessed |
| Reference Matching and Citations         |    10% | Critical | Not Assessed |
| Authors and Analytics                    |     6% | High     | Not Assessed |
| Python Parser                            |    10% | High     | Not Assessed |
| Librarian Functionality                  |     9% | High     | Not Assessed |
| Integration and Documentation            |     3% | Critical | Not Assessed |
| Total                                    |   100% |          | Not Assessed |

### 9.1 Current Assessment Status

The approved module weights and completion criteria
remain unchanged.

The existing backend functionality, parser behavior
and database implementation must be evaluated against
the approved completion criteria before assigning
implementation percentages.

The database baseline synchronization and functional
testing provide verified evidence of foundational
database development.

However, the required functional database improvements,
verified academic dataset and application integration
remain incomplete.

### 9.2 Separate Preparation and Implementation Tracking

| Activity                                 | Completion      |
| ---------------------------------------- | --------------- |
| Development environment setup            | Completed       |
| Existing project audit                   | Completed       |
| Planning and practical preparation       | Completed       |
| Database implementation                  | In Progress     |
| Database safety and recovery preparation | 7/7 major steps |
| Migration baseline synchronization       | 8/8 steps       |
| Post-migration testing                   | 8/8 steps       |
| Executed database functional tests       | 28/28 passed    |

These activity counts must not be interpreted as
weighted overall FYP implementation percentages.

Preparation progress must not be confused with
functional implementation progress.

A formal module-by-module assessment is required
before reporting overall implementation completion.

## 10. Module Completion Criteria

0%:
Implementation has not started.

25%:
Initial implementation or foundation exists.

50%:
Partial functionality has been implemented.

75%:
Core functionality is implemented and integrated,
but final testing or corrections remain.

100%:
The module is implemented, integrated, tested,
documented and understood by the responsible
developer.

Weighted contribution formula:

Module Weight x Module Completion / 100

Overall implementation progress is the sum
of all weighted module contributions.

A numerical completion percentage alone
does not establish demonstration readiness.

Both student and librarian critical workflows
must be successfully verified.

## 11. Approved Development Roadmap

### 28 November 2026

Original plan:

Planning and project preparation.

- Finalize requirements.
- Approve architecture.
- Approve state management.
- Prepare backups.
- Configure Git and GitHub.
- Prepare technical documentation.
- Prepare database improvement strategy.

Planning and preparation status: COMPLETED.

Additional implementation progress:

- Created the database improvement feature branch.
- Restored the original database into an isolated
  test database.
- Verified restored database structure and integrity.
- Configured safe test database targeting.
- Prepared and reviewed the baseline migration.
- Applied the migration to the test database.
- Executed 28 successful database functional tests.
- Successfully rolled back the migration.
- Successfully reapplied the migration.
- Completed final database integrity verification.
- Completed final EF Core and backend build verification.
- Baseline documentation updates completed and reviewed.

- Completed final staged source and documentation review.
- Committed the approved database baseline changes.
- Successfully pushed and verified the feature branch on GitHub.

Database implementation Phase 1: COMPLETED.

Daily development status: COMPLETED.

### 29 November 2026

Database improvements.

Original planned activities:

- Establish safe migration strategy.
- Synchronize database and EF Core models.
- Preserve author sequence.
- Separate printed and physical page numbers.
- Finalize department and area classification.
- Improve bibliographic reference structure.
- Review citation triggers.

Progress achieved ahead of the original schedule:

- Safe migration strategy approved.
- EF Core model snapshot synchronized.
- Baseline migration tested on the isolated database.
- Existing citation triggers inspected and tested
  for INSERT and DELETE behavior.

Remaining priorities:

- Finalize the tested migration baseline if required.
- Prepare and verify reproducible database initialization.
- Implement approved author sequence improvements.
- Implement printed and physical page metadata.
- Implement approved academic classification.
- Implement bibliographic reference structures.
- Improve citation and user data integrity.
- Perform relevant migration and regression testing.

Status: PLANNED.

Remaining priorities are subject to actual development
progress, technical dependencies and explicit approval.

### 30 November 2026

Verified academic dataset.

- Select four to five real academic magazines.
- Prepare manually verified publication data.
- Verify authors and author sequence.
- Verify article page ranges.
- Prepare reference ground truth.
- Seed approved database records.
- Compare parser output with verified data.

Status: PLANNED

### 1 December 2026

Authentication and Flutter foundation.

- Create Flutter project.
- Establish modular folder structure.
- Configure centralized theme.
- Configure Provider state management.
- Establish navigation.
- Implement authentication APIs.
- Implement login and student registration.
- Implement role-based navigation.

Status: PLANNED

### 2 December 2026

Student digital library.

- Student dashboard.
- Publication retrieval APIs.
- Digital library interface.
- Magazine and article information.
- Publication details.
- Loading, empty and error states.

Status: PLANNED

### 3 December 2026

Search and filtering.

- Exact publication title search.
- Author search.
- Department filtering.
- Department-dependent area filtering.
- Publication year filtering.
- Meaningfully related publications.
- Citation-based sorting of relevant results.

Status: PLANNED

### 4 December 2026

PDF reader and APA 7.

- Backend PDF access.
- Integrated PDF reader.
- Automatic article page navigation.
- Printed and physical page handling.
- APA 7 reference formatting.
- APA 7 in-text citation formatting.
- Copy citation functionality.

Status: PLANNED

### 5 December 2026

Citation management and authors.

- Verified citation relationships.
- Clickable article citation counts.
- Citing article lists.
- Author exploration.
- Author profiles.
- Most cited publications.
- Most cited authors.
- Citation analytics.

Status: PLANNED

### 6 December 2026

Python parser improvements.

- Improve article author extraction.
- Improve reference extraction.
- Preserve original author sequence.
- Extract printed page information.
- Preserve raw reference metadata.
- Improve validation.
- Test multiple publication layouts.
- Compare results against ground truth.

Status: PLANNED

Parser investigation and testing should
also continue during earlier development days.

### 7 December 2026

Librarian functionality.

- Librarian dashboard.
- Library management.
- PDF upload.
- Document type selection.
- Parsing progress.
- Extraction results.
- Metadata and reference review.
- Candidate reference matching.
- Match confirmation and rejection.
- Missed reference management.
- Verified database persistence.

Status: PLANNED

### 8 December 2026

Integration and implementation target.

- Complete frontend and backend integration.
- Verify all three frontend applications.
- Resolve critical implementation defects.
- Verify core demonstration workflows.
- Update technical documentation.
- Freeze unnecessary feature additions.

Status: PLANNED

### 9 December 2026

Detailed technical testing.

- Backend API testing.
- Database integrity testing.
- Citation trigger testing.
- Parser accuracy testing.
- PDF reader testing.
- Physical Android device testing.
- Cross-platform consistency testing.
- Complete functional workflow testing.

Status: PLANNED

### 10 December 2026

Technical understanding and viva preparation.

- Understand important source files.
- Understand architecture.
- Understand state management.
- Understand API communication.
- Understand database relationships.
- Understand parser logic.
- Understand reference matching.
- Understand citation count calculation.
- Prepare expected technical questions.

Status: PLANNED

### 11 December 2026

Mock demonstration and final preparation.

- Complete student workflow rehearsal.
- Complete librarian workflow rehearsal.
- Timed two-minute individual pitching practice.
- Cross-question preparation.
- Final regression testing.
- Final defect correction.
- Final backup preparation.
- Verify demonstration environment.

Status: PLANNED

### 12 December 2026

Working demonstration and pitching.

- Verify backend availability.
- Verify database availability.
- Verify frontend applications.
- Verify original academic PDFs.
- Verify demonstration accounts.
- Perform working system demonstration.
- Deliver individual technical pitches.
- Answer committee questions.

Status: PLANNED

The roadmap is an ambitious planning target.

Actual implementation progress, testing
results and technical dependencies must
determine daily adjustments.

## 12. Critical Demonstration Workflows

### Student Workflow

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

Status: NOT YET VERIFIED

### Librarian Workflow

    Login
      |
    Librarian Dashboard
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

Status: NOT YET VERIFIED

## 13. Current Technical Risks

### 13.1 Critical and High-Priority Risks

- Limited development time.
- Significant workload concentrated on one developer.
- Empty application database.
- Original database baseline migration remains pending.
- Fresh database initialization is not yet reproducible
  through the current migration chain alone.
- Populated academic data migration preservation
  remains unverified.
- Incomplete functional database schema improvements.
- Incomplete authentication implementation.
- Incomplete publication and search APIs.
- Significant parser author extraction errors.
- Missing bibliographic reference metadata.
- Incomplete reference matching workflow.
- Name ambiguity in existing author reconciliation.
- Metadata loss risk in existing reconciliation logic.
- No permanent PDF storage workflow.
- Citation triggers do not handle UPDATE operations.
- Concurrent database operations remain unverified.
- Pending frontend implementation and integration.
- Limited laptop hardware resources.
- Independent external backup remains pending.

### 13.2 Risks Mitigated During Baseline Synchronization

| Original Risk                                      | Current Status                      |
| -------------------------------------------------- | ----------------------------------- |
| Empty EF Core model snapshot                       | Synchronized with nine-entity model |
| Unverified database backup recovery                | Actual restoration successful       |
| Unsafe migration testing against original database | Isolated test database established  |
| Untested uniqueness enforcement after migration    | 5/5 tests passed                    |
| Untested article citation trigger behavior         | 7/7 INSERT and DELETE tests passed  |
| Untested author citation trigger behavior          | 7/7 INSERT and DELETE tests passed  |
| Untested stored procedure behavior                 | 9/9 synthetic tests passed          |
| Unverified migration rollback                      | Rollback successfully tested        |
| Unverified migration reapplication                 | Reapplication successfully tested   |
| Unverified test database integrity                 | DBCC CHECKDB successful             |

These mitigations apply to the tested baseline
and executed scenarios.

They do not establish complete database correctness
under all future workloads.

### 13.3 Risk Management

- Prioritize critical demonstration workflows.
- Preserve the original backend and database baseline.
- Maintain regular source code backups.
- Maintain verified and recoverable database backups.
- Establish an independent external backup.
- Use isolated databases for migration testing.
- Review migration operations before execution.
- Obtain approval before modifying the original database.
- Test each feature during implementation.
- Retest affected existing functionality.
- Share stable API contracts with team members.
- Delegate academic data verification where possible.
- Avoid unnecessary scope expansion.
- Record technical blockers immediately.
- Adjust the roadmap according to actual progress.
- Distinguish verified results from planned functionality.

## 14. Git Repository Status

Backend repository:

https://github.com/umer-tech12/biit-digital-library-backend

Visibility: Private.

### 14.1 Existing Verified Commits

| Commit  | Description                                                |
| ------- | ---------------------------------------------------------- |
| d881806 | Preserve original backend baseline before FYP development  |
| f1b6cd1 | Establish FYP architecture and development documentation   |
| 4426917 | Synchronize and verify existing EF Core migration baseline |

### 14.2 Repository Branches

| Branch                        | Purpose                          |
| ----------------------------- | -------------------------------- |
| main                          | Stable original baseline         |
| develop                       | Development integration          |
| feature/database-improvements | Controlled database improvements |

Current development branch:

feature/database-improvements

The feature branch was created from develop and
successfully synchronized with GitHub.

The original baseline and initial documentation
commits have been preserved.

### 14.3 Current Database Improvement Changes

Source files created or modified:

- BIITDigitalLibrary.API/Data/ApplicationDbContext.cs
- BIITDigitalLibrary.API/Migrations/ApplicationDbContextModelSnapshot.cs
- BIITDigitalLibrary.API/Migrations/20261128062520_SynchronizeExistingSchema.cs
- BIITDigitalLibrary.API/Migrations/20261128062520_SynchronizeExistingSchema.Designer.cs

Documentation updates:

- CHANGELOG.md
- docs/DATABASE.md
- docs/TESTING.md
- docs/PROGRESS.md
- docs/DECISIONS.md

The migration baseline changes have completed
documentation and source review.

The approved changes were committed with the following
Git commit:

4426917eaab84efc70ed58c0100c3391302fc22e

Commit message:

feat(database): synchronize and verify existing EF Core migration baseline

The feature/database-improvements branch was successfully
pushed to GitHub on 28 November 2026.

The local and remote commit hashes were verified to match.

The original main and develop branches remain preserved.

### 14.4 Repository Safety

Database backups, original academic PDFs, generated
parser output, credentials and machine-specific
private configuration must not be committed.

All staged changes must be inspected before
creating future development commits.

The active development branch must be synchronized
and verified after committing approved changes.

Frontend repositories will be prepared during
their respective setup stages.

## 15. Daily Development Report Template

Date:

Developer:

Planned Tasks:

Completed Tasks:

Partially Completed Tasks:

Pending Tasks:

Files Created:

Files Modified:

APIs Implemented:

Database Changes:

Tests Executed:

Test Results:

Identified Defects:

Technical Blockers:

Important Concepts Learned:

Documentation Updated:

Git Commit:

Backup Status:

Next Day Priorities:

## 16. Daily Progress Log

### 28 November 2026

Developer: Umer.

Status: IN PROGRESS.

### 16.1 Completed Planning and Preparation

- Existing backend and database audit.
- Practical backend verification.
- Parser integration verification.
- Development roadmap approval.
- Functional requirements approval.
- Weighted implementation tracker approval.
- Flutter architecture approval.
- Provider state management approval.
- Backend architecture approval.
- Database improvement planning.
- Team responsibility planning.
- Original backend backup.
- Original database backup.
- Database backup verification.
- Git identity configuration.
- Private backend repository creation.
- Original baseline commit.
- Main and develop branch setup.
- Remote repository synchronization.
- EF Core command-line tool installation.
- Safe database synchronization strategy approval.
- Proposed relational database design approval.
- Controlled database modification sequence approval.

### 16.2 Initial Documentation Setup

- README.md created, reviewed and corrected.
- CHANGELOG.md created and updated.
- ARCHITECTURE.md created.
- API_CONTRACTS.md created.
- DATABASE.md created.
- PARSER.md created.
- TESTING.md created.
- PROGRESS.md created and updated.
- DECISIONS.md created.
- DEMO_GUIDE.md created.
- All ten Markdown documentation files verified.
- Document headings and file structure verified.
- Selected architectural terminology and milestones verified.
- Clickable documentation links added to README.md.
- Initial documentation consistency checks completed.
- Initial documentation committed and pushed to develop.

Documentation commit:

f1b6cd1

### 16.3 Database Safety and Recovery Implementation

- Verified the existing Git repository baseline.
- Created feature/database-improvements.
- Synchronized the feature branch with GitHub.
- Inspected original database backup file information.
- Verified proposed test database file locations.
- Restored the original database backup into
  BIITDigitalLibraryDB_Test.
- Verified separate physical database files.
- Verified restored database tables and columns.
- Verified primary keys, foreign keys and indexes.
- Verified identity column configuration.
- Compared trigger and stored procedure definitions.
- Verified migration history and application record counts.
- Completed restored database integrity verification.
- Configured a session-specific test database connection.
- Verified the active EF Core database target.

### 16.4 Migration Baseline Implementation

Migration:

20261128062520_SynchronizeExistingSchema

Completed activities:

- Inspected original migration files.
- Confirmed the empty original model snapshot.
- Generated and inspected the initial reconciliation migration.
- Identified unsafe generated table creation operations.
- Backed up existing migration files and DbContext.
- Reviewed actual SQL Server constraints and indexes.
- Approved controlled uniqueness mechanism conversion.
- Configured existing citation count default mappings.
- Regenerated the synchronization migration.
- Prepared controlled Up and Down migration methods.
- Generated and reviewed forward and rollback SQL.
- Applied the approved migration to the test database.
- Verified database structure after migration.
- Executed database functional tests.
- Successfully rolled back the migration.
- Verified rollback structure.
- Successfully reapplied the migration.
- Completed final database integrity checks.
- Verified EF Core migration and model consistency.
- Completed final backend build.

### 16.5 Verified Database Changes

Changes applied to the isolated test database:

- Converted five unique constraints into equivalent
  standalone unique indexes.
- Added three foreign key indexes.
- Added the synchronization migration history record.

Source changes:

- Synchronized the EF Core model snapshot.
- Added the synchronization migration and designer.
- Configured existing Article and Author CitationCount
  default mappings.

Preserved:

- Nine application tables.
- 43 application columns.
- Nine application primary keys.
- Nine foreign keys.
- Two existing citation count default constraints.
- Two database triggers.
- One stored procedure.
- Original migration history record.

The original database was not modified.

### 16.6 Testing Results

| Verification                              | Result     |
| ----------------------------------------- | ---------- |
| Database backup restoration               | PASS       |
| Restored database structural verification | PASS       |
| Unique index enforcement                  | 5/5 PASS   |
| Article citation trigger                  | 7/7 PASS   |
| Author citation trigger                   | 7/7 PASS   |
| Stored procedure execution                | 9/9 PASS   |
| Total functional tests                    | 28/28 PASS |
| Migration rollback                        | PASS       |
| Rollback structural verification          | 11/11 PASS |
| Migration reapplication                   | PASS       |
| Final structural verification             | 13/13 PASS |
| SQL Server DBCC CHECKDB                   | PASS       |
| EF Core pending model changes             | None       |
| Final backend build                       | PASS       |
| Remaining temporary application records   | 0          |

All baseline functional tests were executed on
the isolated test database.

The original database retains its original
migration history.

### 16.7 Technical Concepts Covered

- SQL Server backup verification and restoration.
- Isolated database migration testing.
- Entity Framework migration snapshots.
- Schema reconciliation.
- Unique constraints and unique indexes.
- Foreign key indexing.
- Default value mappings.
- Forward and rollback migration SQL.
- Transaction-based functional testing.
- Citation count trigger behavior.
- Stored procedure execution.
- Database integrity verification.
- Git feature branch development.

These topics require continued practical understanding
and technical explanation preparation before the FYP demo.

### 16.8 Documentation Finalization

| Documentation File | Status               |
| ------------------ | -------------------- |
| CHANGELOG.md       | Updated and reviewed |
| docs/DATABASE.md   | Updated and reviewed |
| docs/TESTING.md    | Updated and reviewed |
| docs/PROGRESS.md   | Updated and reviewed |
| docs/DECISIONS.md  | Updated and reviewed |

Completed verification activities:

- Individual documentation content reviews.
- Combined repository inspection.
- Documentation formatting corrections.
- Heading spacing verification.
- End-of-file newline verification.
- Git whitespace verification.
- Migration identifier consistency inspection.
- Database testing result consistency inspection.
- Original database preservation status verification.
- Remaining technical limitation consistency inspection.

All five planned documentation files have been
updated and individually reviewed.

The cross-document keyword-based consistency
inspection has been completed.

Final staged source and documentation review has been
completed.

The approved database baseline changes were committed
with Git commit 4426917.

GitHub synchronization and local-to-remote commit hash
verification have been completed successfully.

Database Implementation Phase 1 - Safety and Recovery
Preparation is complete.

### 16.9 Identified Limitations

- Original database migration requires separate approval.
- Fresh database initialization requires a reproducible
  original schema creation script and testing.
- Populated academic data preservation remains unverified.
- Existing citation triggers do not handle UPDATE events.
- Concurrent database operations remain unverified.
- Existing author reconciliation is name-based.
- Verified publication-level matching is not implemented.
- Parser accuracy improvements remain pending.
- Verified academic records have not been seeded.
- Independent external backup remains pending.

### 16.10 Next Development Priorities

- Review reproducible database initialization prerequisites.
- Begin Database Implementation Phase 2.
- Implement original article author sequence.
- Separate printed and physical PDF page ranges.
- Generate and review the corresponding EF Core migration.
- Apply approved changes to the isolated test database.
- Perform relevant structural, functional and regression testing.
- Document verified implementation results.
- Commit and synchronize approved changes with GitHub.

Development resumed on 30 November 2026 from the
verified database baseline commit 4426917.

Database Implementation Phase 1 is complete.

Database Implementation Phase 2 - Core Database Metadata
Improvements is in progress.

## 17. Development Completion Policy

A task must only be marked completed
when its expected result has been verified.

A feature must not be marked fully
implemented based only on:

- UI mockups.
- Planned architecture.
- Generated source code.
- Successful compilation.
- Successful API execution.
- Unverified parser output.

Functional implementation must include
appropriate testing, integration, data
validation and developer understanding.

## 18. Progress Update Policy

Update this document regularly.

Record actual progress rather than
estimated or unsupported completion.

Keep planned tasks separate from
implemented and verified functionality.

Significant technical decisions must
also be recorded in DECISIONS.md.

Test results must be recorded in TESTING.md.

API changes must be recorded in API_CONTRACTS.md.

Database changes must be recorded in DATABASE.md.

Significant implementation changes must
be recorded in CHANGELOG.md.

## 18. Core Database Metadata Improvements — 30 November 2026

### Completed Implementation

- Reproducible original database initialization verified.
- Added AuthorOrder to preserve original publication author sequence.
- Enforced positive and unique author positions within each article.
- Separated printed academic pages from physical PDF page positions.
- Allowed unavailable printed page ranges to remain null.
- Enforced valid physical PDF page ranges.
- Generated and reviewed ImproveAuthorAndPageMetadata migration.
- Successfully applied the migration to BIITDigitalLibraryDB_Test.
- Successfully rolled back and reapplied the migration.

### Verification Results

- Backend build: Passed.
- Functional database tests: 13/13 passed.
- Failed functional tests: 0.
- Temporary test records: Removed through rollback.
- All nine application tables: Empty after test cleanup.
- EF Core pending model changes: None.
- Original application database: Unmodified.

### Remaining Activities

- Final database integrity verification.
- Verify the latest migration on the initialization test database.
- Finalize documentation and Git synchronization.
- Implement academic classification using Department and Area.
- Prepare verified academic data for database import.

### Current Status

Core author sequence and page metadata implementation is
complete on the isolated development database.

Final verification and Git synchronization remain pending.

## 19. Academic Classification — 30 November 2026

- Department and Area models implemented.
- Article classification relationship implemented.
- EF Core migration generated, reviewed and applied.
- Structural verification passed.
- All 12 functional tests passed.
- Temporary test records rolled back successfully.
- Migration rollback and reapplication verified.
- EF Core model synchronized.
- Original database remains unchanged.

Status: Database-level implementation and testing complete.

Pending:

- Git synchronization.
- Final database integrity and initialization verification.
- Verified classification data import.
- Search API and frontend integration.

Next phase: Bibliographic Reference Storage.

## 20. Bibliographic Reference Storage

Status: Completed on test database.

Completion Date: 2026-12-01

Completed:

- Created bibliographic reference entity models.
- Configured navigation properties and relationships.
- Implemented metadata storage and author ordering.
- Configured unique indexes and check constraints.
- Generated and reviewed EF Core migration.
- Generated forward and rollback SQL scripts.
- Applied migration to the isolated test database.
- Verified database structure.
- Passed all 23 functional tests.
- Verified transaction cleanup.
- Successfully tested rollback and reapplication.
- Confirmed EF Core model synchronization.

The original database remains unchanged.

Next Phase: Citation Integrity.

## 21. Citation Integrity Improvements

Status: Completed on test database.
Completion Date: 2026-12-01

Completed:

- Audited existing citation triggers.
- Reviewed legacy reconciliation procedure.
- Added UPDATE support to both citation triggers.
- Preserved existing citation metric definitions.
- Generated and reviewed migration scripts.
- Applied migration to isolated test database.
- Passed all 18 functional tests.
- Verified aggregate count consistency.
- Successfully tested rollback and reapplication.
- Confirmed EF Core model synchronization.

The original database remains unchanged.

Next Phase: User and Authentication Integrity.

## 22. Database Improvement Phase 6 - User Integrity

Date: 2026-12-01

Status: Implementation and testing completed.

Completed:

- Existing User model and database structure reviewed.
- User entity configuration improved.
- Existing role constraint preserved.
- Three non-empty field constraints implemented.
- Forward and rollback SQL scripts reviewed.
- Migration applied to the isolated test database.
- All 17 functional test cases passed.
- Temporary test records removed.
- Migration rollback and reapplication verified.
- EF Core model synchronization verified.

Current test database:

- Application tables: 13
- Applied migrations: 7
- User check constraints: 4
- Remaining synthetic users: 0
- Pending model changes: None

The original database has not been migrated.

Next phase: Final Database Verification.

## 23. Database Improvement Phase 7 - Publication Metadata

Date: 2026-12-01

Status: Publication metadata implementation and testing completed.

Completed:

- Reviewed remaining publication metadata gaps.
- Added nullable Article DOI.
- Added nullable reference source PDF page.
- Added DOI lookup index.
- Added positive source PDF page constraint.
- Reviewed forward and rollback SQL scripts.
- Applied migration to the isolated test database.
- Passed all 14 functional tests.
- Verified migration rollback and reapplication.
- Confirmed EF Core model synchronization.

Current verified test database structure:

- Application tables: 13
- Application columns: 73
- Primary keys: 13
- Foreign keys: 15
- Applied migrations: 8
- Pending model changes: None

The original database remains unchanged.

Next step: Comprehensive database structural verification.

## 24. Comprehensive Database Structural Verification

Date: 2026-12-01

Status: Completed.

- Verified the complete improved database structure.
- Confirmed all 13 application tables were empty.
- Verified indexes, constraints, triggers and migration history.
- Synchronized seven legacy check constraint mappings.
- Reviewed forward and rollback SQL scripts.
- Applied the ninth migration successfully.
- Confirmed no disabled or untrusted check constraints.
- Confirmed no pending EF Core model changes.

The original database remains unchanged.

Next step: Fresh database initialization verification.

## Final Database Deployment - 2026-12-01

Status: Schema implementation and deployment completed.

Completed:
- All planned database schema improvements.
- Legacy constraint metadata synchronization.
- Test and fresh initialization database verification.
- Original database migration.
- Final structural and integrity verification.
- Pre-migration and post-migration backups.

Next priorities:
- Final Git integration.
- Flutter application foundation.
- Authentication and publication APIs.
- Verified magazine data seeding.
- Student and librarian functional workflows.

Database module estimated completion: 85%.

Remaining database work primarily concerns real data
seeding and application-level integration testing.

## Development Progress Update - 4 December 2026

### Revised FYP Evaluation Schedule

- Demonstration: 14 and 15 December 2026.
- Pitching: 14, 15, 18, 21 and 22 December 2026.
- Individual pitching duration: Two minutes.
- Technical implementation questions will be included.
- No group or student will be scheduled for both demonstration and pitching on the same day.
- Individual group allocation remains pending.

This schedule supersedes the previously documented evaluation date.

### Supervisor and Committee Feedback

The following functionalities must receive priority for the working demonstration:

- Real academic magazine PDF uploading.
- Automatic article extraction through the Python parser.
- Automatic reference extraction and citation management.
- Publication searching by title and author.
- Meaningful academic area filtering instead of an unexplained department filter.
- Reading the original PDF article through an integrated PDF viewer.
- Automatic navigation to the selected article's physical PDF start page.

### Flutter Foundation

Completed:

- Original Flutter application backup.
- Private GitHub repository setup.
- Feature-based modular architecture.
- Centralized navy and light-mode design system.
- Reusable UI components.
- Centralized API configuration.
- Reusable HTTP API client.
- API error handling.
- Ten automated tests passed.
- Live Flutter web, ASP.NET Core API and SQL Server connectivity verified.

Existing student and librarian interfaces remain partially dependent on mock data.

### Backend Parser Reliability

Completed:

- Portable backend parser configuration.
- Independent parsing files per request.
- Configurable execution timeout.
- Improved process execution and error handling.
- PDF extension and signature validation.
- Successful real magazine upload through Swagger.
- Extraction of 33 articles from the tested magazine.
- Successful invalid file rejection.
- Successful temporary directory cleanup.
- Successful SQL Server connectivity regression test.

### Immediate Implementation Priorities

1. Real PDF selection in Flutter.
2. Typed parsing response models.
3. Actual Flutter PDF upload and parsing integration.
4. Display real extracted magazine, article, author and reference information.
5. Librarian review and verified database persistence.
6. Real publication search and academic area filtering.
7. Original PDF reader and automatic article page navigation.
8. Verified citation matching and citation management.

### Current Limitations

The complete student and librarian workflows have not yet been verified.

Parser extraction accuracy, real academic data seeding, authentication, publication search, PDF reading and citation management require further implementation and testing.

Overall project completion must be assessed against the approved weighted implementation tracker.