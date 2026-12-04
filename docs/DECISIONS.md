# BIIT Digital Library - Technical Decision Records

## 1. Document Purpose

Created: 28 November 2026

Last updated: 28 November 2026

This document records significant architectural,
technical and development decisions.

Each decision should explain:

- What was decided.
- Why the decision was made.
- What alternatives were considered.
- What benefits and limitations exist.
- Whether implementation has been completed.
- What practical verification has been performed.
- What implementation limitations remain.

An approved decision does not automatically
mean that its implementation is complete.

The original architectural decisions are preserved.

Subsequent implementation decisions are recorded
through additional Architecture Decision Records.

Database baseline synchronization decisions have
been documented following successful migration
application, rollback, reapplication and functional
testing on an isolated test database.

The original database remains unchanged.

## 2. Decision Status Definitions

APPROVED:
The technical approach has been accepted.

PROPOSED:
The approach requires further evaluation
or explicit approval.

IMPLEMENTED:
The approved approach has been implemented.

SUPERSEDED:
The decision has been replaced by a newer
documented decision.

## ADR-001 - Common Backend Architecture

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PARTIAL

### Decision

Use one common ASP.NET Core Web API for:

- Flutter mobile application.
- React Native mobile application.
- ReactJS web application.

### Reason

All three applications represent the same
academic digital library system.

A common backend ensures consistent:

- Academic records.
- Authentication.
- Authorization.
- Search results.
- Reference matching.
- Citation counts.
- APA 7 formatting.
- Business rules.

### Alternatives

- Separate backend for each frontend.
- Direct frontend database connections.

### Benefits

- Reduced duplication.
- Centralized business logic.
- Consistent academic information.
- Easier maintenance.
- Improved data integrity.

### Considerations

Backend availability affects all frontends.

API contract changes must be coordinated
with all team members.

## ADR-002 - ASP.NET Core Web API

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PARTIAL

### Decision

Continue using the existing ASP.NET Core
Web API targeting .NET 8.

### Reason

The existing backend already provides:

- Successful application startup.
- SQL Server connectivity.
- Entity Framework Core integration.
- Swagger documentation.
- Python parser integration.

Reusing the existing foundation reduces
unnecessary development work.

### Alternative

Replace the existing backend with another
backend framework.

### Considerations

Existing working functionality must be
preserved during improvements.

## ADR-003 - SQL Server Database

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PARTIAL

### Decision

Use SQL Server as the central relational
database with Entity Framework Core.

### Reason

Academic library information contains
multiple relational dependencies.

Examples:

- Magazines and articles.
- Articles and authors.
- Articles and references.
- Citing and cited articles.

SQL Server supports relational integrity,
constraints, transactions and indexing.

### Benefits

- Structured academic records.
- Foreign key enforcement.
- Duplicate prevention.
- Transactional persistence.
- Centralized citation relationships.

### Considerations

The existing migration inconsistency
must be resolved before schema changes.

## ADR-004 - Feature-Based Flutter Architecture

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Use lightweight feature-based modular
MVVM architecture.

MVVM stands for Model-View-ViewModel.

### Responsibilities

View:
User interface and user interactions.

ViewModel:
Presentation logic and screen state.

Model:
Structured application data.

Repository:
Data retrieval and API communication.

API Client:
Centralized HTTP communication.

### Alternatives Considered

- All application code in a few large files.
- Traditional layer-only folder structure.
- Full Clean Architecture.

### Reason

The project requires modularity without
unnecessary architectural complexity.

Feature-based organization allows related
screens, models, repositories and ViewModels
to remain logically grouped.

### Benefits

- Easier maintenance.
- Independent feature development.
- Improved code readability.
- Reusable components.
- Easier testing.
- Reduced impact of future changes.

### Considerations

Avoid unnecessary interfaces, classes
and abstraction layers.

## ADR-005 - Flutter State Management

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Use Provider with ChangeNotifier.

### Alternatives Considered

- setState.
- Provider.
- Riverpod.
- Cubit.
- BLoC.

### Reason

Provider offers an appropriate balance
between simplicity, maintainability and
the current project requirements.

It supports shared authentication state
and feature-specific ViewModels without
requiring extensive additional boilerplate.

### Usage Rules

- Use Provider for shared application state.
- Use feature-specific ChangeNotifier classes.
- Use setState for simple local widget state.
- Avoid unnecessary global state.
- Dispose resources correctly.

### Benefits

- Beginner-friendly implementation.
- Separation of UI and state.
- Improved testability.
- Reduced implementation complexity.

### Considerations

Poorly scoped providers may cause
unnecessary widget rebuilds.

Provider is selected for project suitability,
not because it is universally superior
to other state management approaches.

## ADR-006 - Lightweight Backend Layers

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Use the following backend request flow:

    Controller
        |
    Business Service
        |
    ApplicationDbContext
        |
    SQL Server

### Reason

Controllers should handle HTTP communication.

Services should contain shared business rules.

Entity Framework Core should manage
database access and entity relationships.

### Benefits

- Clear responsibilities.
- Reusable business logic.
- Smaller controllers.
- Improved maintainability.
- Easier functional testing.

### Considerations

An additional repository abstraction
will only be introduced if justified.

Avoid duplicating functionality already
provided by Entity Framework Core.

## ADR-007 - Centralized API Contracts

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Use consistent request and response DTOs
across all frontend applications.

### Reason

Database entities should not be exposed
directly as public API contracts.

DTOs allow the backend to control which
information is exchanged with clients.

### Benefits

- Consistent property names.
- Predictable data types.
- Reduced unnecessary data exposure.
- Avoidance of circular entity relationships.
- Easier frontend integration.

### Considerations

Exact DTO fields must be finalized
before frontend integration.

Contract changes must be communicated
to all frontend developers.

## ADR-008 - Centralized UI Design System

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Use a centralized Flutter theme and
reusable interface components.

Primary color:

#1D3B63

Design characteristics:

- Navy blue primary theme.
- White cards.
- Light grey or off-white backgrounds.
- Consistent typography.
- Consistent spacing.
- Rounded interface components.
- Simple and readable layouts.

### Reason

Centralized styling improves visual
consistency and reduces repeated code.

### Considerations

Exact typography, spacing and secondary
color values will be finalized during
Flutter foundation development.

## ADR-009 - Authentication and Authorization

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Implement secure password hashing,
JWT-based authentication and backend
role-based authorization.

Supported roles:

- Student.
- Librarian.

### Reason

All frontend applications require a
consistent authentication mechanism.

Librarian operations must be protected
from unauthorized users.

### Rules

- Public registration creates Student accounts.
- Librarian accounts require authorized creation.
- Passwords must never be stored as plain text.
- Password hashes must not appear in API responses.
- Protected APIs must enforce authorization.
- Mobile tokens must be stored securely.
- Authentication secrets must not enter Git.

### Considerations

Token expiry, refresh behavior and exact
session management remain to be finalized.

Frontend route protection alone is not
a sufficient security mechanism.

## ADR-010 - Preserve Existing Database Baseline

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PARTIAL

### Decision

Preserve the existing database structure
and improve it through controlled changes.

### Reason

The existing database already contains:

- Nine application tables.
- Primary and foreign keys.
- Unique constraints.
- Indexes.
- Citation count triggers.
- A reconciliation stored procedure.

A complete database rewrite is not
currently justified.

### Safeguards

- Create verified and recoverable backups.
- Inspect existing schema.
- Review affected relationships.
- Approve significant schema changes.
- Use an isolated test database.
- Review forward and rollback migration operations.
- Test data integrity.
- Synchronize Entity Framework models.
- Obtain separate approval before modifying
  the original database.

### Original Technical Problem

The original Entity Framework migration snapshot
contained no application entities despite the
existing nine application tables in SQL Server.

Applying an automatically generated migration
without reconciliation could attempt to recreate
existing database tables.

### Current Implementation Status

The original database backup was successfully
restored into an isolated test database.

The approved synchronization migration is:

20261128062520_SynchronizeExistingSchema

The migration was successfully applied,
rolled back and reapplied on the test database.

The current EF Core model and migration snapshot
are synchronized.

All 28 executed database functional tests passed.

The original database remains unchanged.

### Considerations

The existing database foundation has been preserved.

Further functional schema improvements remain pending.

The synchronization migration has not yet been
applied to the original database.

Fresh database initialization and populated
academic data preservation require separate testing.

### Related Decisions

- ADR-026 - Isolated Database Migration Testing.
- ADR-027 - Controlled EF Core Baseline Synchronization.
- ADR-028 - Unique Constraint and Index Alignment.
- ADR-029 - Existing Citation Count Default Mapping.
- ADR-030 - Migration Reversibility and Verification.
- ADR-031 - Reproducible Database Initialization.
- ADR-032 - Explicit Database Targeting.

## ADR-011 - Preserve Original Author Order

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Preserve the verified original author
sequence for each academic article.

### Reason

Author order is significant in academic
publication attribution and APA 7 formatting.

The current AuthorArticle table does not
explicitly preserve author sequence.

### Proposed Implementation

Introduce an AuthorOrder field in the
authorship relationship.

### Considerations

The final database constraint and column
design require explicit schema approval.

Existing identity values must not be
treated as verified author order.

## ADR-012 - Separate Printed and Physical Pages

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Store printed publication page numbers
separately from physical PDF page numbers.

### Reason

Academic printed page numbers may differ
from the actual PDF page positions.

Verified example:

- Printed pages: 6259 to 6271.
- Physical PDF pages: 1 to 13.

### Benefits

- Accurate APA 7 reference formatting.
- Reliable automatic PDF navigation.
- Correct article page identification.

### Considerations

The exact database field design remains
subject to schema approval.

A fixed page offset must not be assumed
for every PDF.

## ADR-013 - Backend-Managed PDF Storage

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Preserve original academic PDFs in
backend-managed storage.

Provide controlled PDF access through
the common backend.

### Reason

All frontend applications require access
to the same original academic publications.

Local Windows filesystem paths are not
directly usable by remote frontend clients.

### Benefits

- Consistent PDF availability.
- Integrated publication reading.
- Automatic article page navigation.
- Centralized access management.

### Considerations

Storage directory configuration,
authorization and PDF delivery behavior
must be finalized during implementation.

## ADR-014 - Incremental Python Parser Improvement

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Improve the existing rule-based Python
parser incrementally.

Continue using PyMuPDF where appropriate.

### Alternatives

- Complete parser rewrite.
- Immediate replacement with an AI model.

### Reason

The existing parser already executes
successfully and returns structured JSON.

However, extraction accuracy requires
significant improvement.

### Priorities

- Complete article author extraction.
- Original author sequence.
- Reference detection.
- Bibliographic metadata completeness.
- Printed page extraction.
- Multiple document layout support.
- Portable configuration.
- Independent output files.

### Considerations

Successful parser execution does not
establish extraction accuracy.

A complete rewrite should only be
considered if evidence justifies it.

## ADR-015 - Verified Academic Ground Truth

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Prepare manually verified academic data
from four to five real magazines.

### Reason

Parser accuracy cannot be reliably measured
without independently verified expected data.

### Evaluation Metrics

- Precision.
- Recall.
- F1 score.
- Field-level accuracy.

### Rules

- Use original academic publications.
- Preserve verified author names and order.
- Verify article and reference metadata.
- Do not invent missing information.
- Keep ground truth separate from parser output.

### Considerations

The selected dataset may not represent
every possible academic document layout.

Accuracy claims must identify the tested
dataset and evaluation criteria.

## ADR-016 - Reference Matching and Manual Review

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Use bibliographic metadata to identify
candidate publication matches.

Require librarian verification before
creating confirmed citation relationships.

### Matching Information

- DOI where available.
- Publication title.
- Author information.
- Publication year.
- Other verified bibliographic metadata.

### Reason

Author-name matching alone can produce
incorrect academic citation relationships.

Different authors may have identical names.

### Benefits

- Improved citation reliability.
- Reduced incorrect matches.
- Preservation of uncertain references.
- Better academic data integrity.

### Considerations

Exact normalization rules, candidate scoring,
review states and persistence design remain
to be finalized.

## ADR-017 - Internal Citation Metrics

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PARTIAL

### Decision

Use verified internal database citation
relationships for article citation counts.

Article citation counts represent distinct
verified citing articles.

### Reason

The project must not display invented
citation counts or depend on external
academic data scraping.

### Considerations

The existing ArticleCitation table and
citation trigger provide a structural
foundation.

Trigger behavior requires functional testing.

The final author citation metric remains
pending approval.

Distinct source articles referencing an
author and total citations across that
author's publications are different metrics.

## ADR-018 - Centralized APA 7 Formatting

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Generate consistent APA 7 reference and
in-text citation formatting in the
common backend.

### Reason

All three frontend applications must
display consistent citation formatting.

### Requirements

- Preserve original author order.
- Use verified bibliographic metadata.
- Apply correct author initials.
- Apply correct author separators.
- Support multiple-author formatting.
- Preserve printed publication pages.
- Include DOI where applicable.
- Support narrative and parenthetical
  in-text citations.

### Considerations

Formatting rules must be tested against
verified APA 7 examples.

Missing bibliographic information must
not be invented.

## ADR-019 - Department and Area Filtering

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Support department-based filtering with
dependent academic area options.

### Reason

Users should be able to discover
publications within relevant academic fields.

### Rules

- Area options depend on the department.
- Classification values must be verified.
- Search and filters must use common
  backend rules.

### Considerations

Exact database entities and relationships
remain pending evaluation of real data.

## ADR-020 - Relevant Publication Discovery

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Decision

Prioritize exact and meaningful publication
matches during academic search.

Related publications must first satisfy
relevance criteria before being sorted
by verified citation counts.

### Reason

Highly cited but unrelated publications
should not appear as meaningful related
results merely because of citation count.

### Considerations

The exact relevance algorithm remains
pending implementation and testing.

## ADR-021 - Git and GitHub Strategy

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PARTIAL

### Decision

Maintain separate private repositories
for the common backend and each frontend.

Planned repositories:

- biit-digital-library-backend
- biit-digital-library-flutter
- biit-digital-library-react-native
- biit-digital-library-react-web

### Branch Strategy

main:
Stable verified project state.

develop:
Active development and integration.

feature/*:
Individual feature development when needed.

fix/*:
Focused defect correction when needed.

### Reason

Separate repositories allow independent
frontend development while preserving
common backend compatibility.

### Rules

- Commit verified changes regularly.
- Use meaningful commit messages.
- Inspect staged changes before committing.
- Exclude generated build files.
- Exclude passwords and secrets.
- Exclude original academic PDFs.
- Exclude database backups.
- Exclude generated parser output.
- Exclude private local configuration overrides.
- Verify remote synchronization after pushing.
- Preserve historical baseline commits.

### Current Status

The private backend repository exists.

Original baseline commit:

d881806

Initial technical documentation commit:

f1b6cd1

Main and develop branches have been
created and synchronized.

A dedicated database improvement branch
has been created from develop:

feature/database-improvements

The feature branch has been synchronized
with GitHub.

Database baseline synchronization changes
are being finalized on this feature branch.

The new migration baseline commit and
remote synchronization remain pending.

Frontend repositories remain pending.

### Considerations

A feature branch provides source code isolation
but does not automatically isolate database changes.

Database connection targeting and isolated
database testing remain mandatory.

Significant changes must be reviewed before
integration into the develop branch.

The main branch must remain protected from
unverified development changes.

## ADR-022 - Backup Strategy

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PARTIAL

### Decision

Maintain source code and database backups
before significant technical changes.

### Reason

Database and parser improvements may
introduce unintended regressions.

Backups provide a recovery foundation.

Backup verification and actual restoration
must be treated as separate activities.

### Current Status

- Original backend backup created.
- Original database backup created.
- Database backup checksum verification successful.
- Original backend committed to GitHub.
- Initial technical documentation committed to GitHub.
- Original database backup successfully restored.
- Restored database structure verified.
- Restored database integrity verified.
- Pre-synchronization migration files backed up.
- Original ApplicationDbContext backed up.
- Forward and rollback migration SQL preserved.

### Verified Database Backup

Backup filename:

BIITDigitalLibraryDB_Original_2026-11-28.bak

Backup type:

Full copy-only backup with checksum.

Backup size:

4,968,448 bytes.

Local backup directory:

G:\FYP_Backups\Database

### Recovery Verification

The original database backup was successfully
restored into:

BIITDigitalLibraryDB_Test

Separate physical database and log files were used.

The original database was not overwritten.

Structural verification and SQL Server DBCC CHECKDB
completed successfully.

Actual recovery from the original backup
has therefore been demonstrated.

### Migration Safety Backup

Pre-synchronization migration files,
ApplicationDbContext and reviewed migration SQL
are preserved in:

G:\FYP_Backups\Migration_Baseline_2026-11-28

### Considerations

Local backups on partitions of the same
physical disk do not protect against
physical disk failure.

An independent external or approved private
cloud backup remains pending.

GitHub source code synchronization does not
replace SQL Server database backups.

Database backups and original academic PDFs
must remain outside the source code repository.

Future significant database changes require
current and recoverable backups.

## ADR-023 - Incremental Development Workflow

Date: 28 November 2026
Decision Status: APPROVED
Implementation: IN PROGRESS

### Decision

Develop the system incrementally rather
than generating the complete application
in one implementation step.

### Mandatory Workflow

1. Understand the requirement.
2. Identify affected modules.
3. Inspect existing implementation.
4. Identify reusable functionality.
5. Prepare an implementation plan.
6. Explain affected files.
7. Implement compatible code.
8. Test the implementation.
9. Understand the implemented logic.
10. Update documentation.
11. Commit verified changes.

### Reason

Incremental development improves debugging,
learning, maintainability and project control.

### Rules

- Preserve existing working functionality.
- Avoid unnecessary dependencies.
- Avoid unnecessary architectural complexity.
- Follow the DRY principle.
- Maintain consistent naming.
- Explain important technical changes.
- Obtain approval before major changes.
- Do not introduce unapproved project scope.

## ADR-024 - Evidence-Based Completion

Date: 28 November 2026
Decision Status: APPROVED
Implementation: IN PROGRESS

### Decision

Measure implementation progress using
the approved weighted module tracker.

A feature must be implemented, integrated,
tested, documented and understood before
being marked fully complete.

### Reason

UI mockups and successful compilation
alone do not establish functional readiness.

### Considerations

A numerical completion percentage must
not replace successful demonstration of
critical student and librarian workflows.

## ADR-025 - Development Schedule

Date: 28 November 2026
Decision Status: APPROVED
Implementation: IN PROGRESS

### Decision

Target core implementation completion
by 8 December 2026.

Reserve 9 to 11 December for detailed
testing, technical understanding and
demonstration preparation.

Working demonstration and pitching:

12 December 2026.

### Reason

The project requires dedicated preparation
time before the committee demonstration.

### Considerations

The schedule is ambitious.

Actual development progress and technical
dependencies may require adjustments.

Testing and code understanding must
continue throughout implementation.

## ADR-026 - Isolated Database Migration Testing

Date: 28 November 2026
Decision Status: APPROVED
Implementation: COMPLETED

### Context

The existing SQL Server database must be preserved
while migration synchronization and functional
schema improvements are developed.

### Alternatives Considered

- Apply migrations directly to the original database.
- Create an unrelated empty test database.
- Restore the original database into an isolated
  test database.

### Decision

Restore the verified original database backup
into a dedicated test database.

Original database:

BIITDigitalLibraryDB

Test database:

BIITDigitalLibraryDB_Test

Use separate physical database and log files.

Perform migration testing and synthetic record
functional testing against the test database.

### Reason

A restored database provides a representative
starting structure while protecting the original
database from experimental schema modifications.

It also demonstrates practical backup recovery.

### Benefits

- Original database preservation.
- Representative migration testing environment.
- Practical restoration verification.
- Controlled functional testing.
- Safe rollback and reapplication testing.

### Limitations

Both databases currently use the same local
SQL Server instance.

The original database remains accessible to
the development account.

Database isolation does not eliminate the risk
of incorrect connection targeting.

The restored database initially contained
no application records.

Populated academic data preservation requires
separate testing.

### Implementation Result

The original database backup was successfully
restored on 28 November 2026.

The restored database structure was compared
against the original database.

Both databases were verified as ONLINE.

Separate physical database files were verified.

SQL Server DBCC CHECKDB completed successfully.

All baseline migration operations were performed
on the isolated test database.

The original database remains unchanged.

### Related Decisions

ADR-010, ADR-022 and ADR-032.

## ADR-027 - Controlled EF Core Baseline Synchronization

Date: 28 November 2026
Decision Status: APPROVED
Implementation: COMPLETED ON TEST DATABASE

### Context

The original migration was:

20261122010117_InitialCreate

Its Up and Down methods were empty.

The original migration designer and model snapshot
contained no application entities.

However, SQL Server already contained nine
application tables.

### Problem

An automatically generated migration attempted
to create tables that already existed.

Applying that migration directly would not
provide safe schema reconciliation.

### Alternatives Considered

- Delete and recreate the existing database.
- Remove the original migration history.
- Apply an unmodified generated migration.
- Create a snapshot-only synchronization migration.
- Create a controlled reconciliation migration.

### Decision

Preserve the original migration files,
migration history and existing application tables.

Generate a new migration to synchronize
the current EF Core model snapshot.

Replace unsafe generated table creation and
deletion operations with explicitly reviewed
schema reconciliation operations.

The approved migration is:

20261128062520_SynchronizeExistingSchema

### Reason

The existing database structure is reusable.

Controlled reconciliation avoids an unnecessary
database rewrite while addressing verified
differences between SQL Server and EF Core.

A snapshot-only migration would not address
the identified uniqueness mechanism and
foreign key index differences.

### Implementation Details

The final migration Up method performs:

- Five DropUniqueConstraint operations.
- Five unique CreateIndex operations.
- Three additional non-unique CreateIndex operations.

The final migration Down method performs:

- Three DropIndex operations for additional indexes.
- Five DropIndex operations for standalone unique indexes.
- Five AddUniqueConstraint operations.

Neither method creates or drops application tables.

Neither method removes application columns
or explicitly deletes application records.

### Affected Files

- ApplicationDbContext.cs
- ApplicationDbContextModelSnapshot.cs
- 20261128062520_SynchronizeExistingSchema.cs
- 20261128062520_SynchronizeExistingSchema.Designer.cs

### Implementation Result

The migration was successfully applied,
rolled back and reapplied on the test database.

The current model snapshot contains nine
application entities.

No pending EF Core model changes remain.

The final backend build succeeded.

### Limitations

The original database has not received
the synchronization migration.

The migration assumes that the original
application schema already exists.

Fresh database initialization requires
a separate reproducible initialization strategy.

Populated data migration preservation
remains unverified.

### Related Decisions

ADR-028, ADR-029, ADR-030 and ADR-031.

## ADR-028 - Unique Constraint and Index Alignment

Date: 28 November 2026
Decision Status: APPROVED
Implementation: COMPLETED ON TEST DATABASE

### Context

SQL Server contained five unique constraints.

The existing EF Core model represented the
corresponding uniqueness rules using unique indexes.

Three foreign key indexes represented in the
EF Core model were absent from SQL Server.

### Alternatives Considered

- Preserve the existing differences without reconciliation.
- Modify the EF Core model to use alternate keys
  for all existing unique constraints.
- Convert the existing unique constraints into
  equivalent standalone unique indexes.

### Decision

Retain the existing EF Core unique index mappings.

Convert the following unique constraints into
equivalent standalone unique indexes:

| Index | Columns |
|---|---|
| UQ_Users_Email | Email |
| UQ_ArticlePageRange_arid | arid |
| UQ_AuthorArticle_Author_Article | aid, arid |
| UQ_ArticleReference_Author_Article | aid, arid |
| UQ_ArticleCitation_Pair | CitingArticleID, CitedArticleID |

Preserve existing names, indexed columns
and uniqueness enforcement.

Add the following non-unique indexes:

- IX_ArticleCitation_CitedArticleID
- IX_AuthorArticle_arid
- IX_MissedReferences_arid

### Reason

The selected approach aligns SQL Server
with the existing EF Core mappings.

The identified unique constraints were not
referenced by foreign keys.

No inspected SQL module explicitly depended
on the affected index names.

The additional indexes align the database
with the EF Core foreign key index conventions.

### Benefits

- Consistent EF Core and SQL Server index structures.
- Preserved uniqueness enforcement.
- Support for incoming citation lookups.
- Support for article authorship lookups.
- Support for missed reference retrieval.

### Limitations and Trade-offs

Unique constraints and standalone unique indexes
are different database objects.

The selected conversion preserves the required
uniqueness behavior but changes the database
metadata representation.

Additional indexes require storage and introduce
maintenance overhead during data modifications.

Performance improvements have not been measured
on populated academic datasets.

### Implementation Result

All five uniqueness conversions succeeded.

All three additional indexes were created.

All five duplicate insertion tests passed.

Duplicate insertion attempts returned
SQL Server error 2601.

Rollback restored the original unique constraints.

Reapplication restored the approved index structure.

The original database retains its original
unique constraints and indexes.

## ADR-029 - Existing Citation Count Default Mapping

Date: 28 November 2026
Decision Status: APPROVED
Implementation: COMPLETED

### Context

The existing SQL Server database contained
default constraints for:

- Article.CitationCount.
- Author.CitationCount.

Both existing default values were zero.

The corresponding EF Core model mappings
did not explicitly represent these defaults.

### Decision

Configure both CitationCount properties
using HasDefaultValue(0) in ApplicationDbContext.

Preserve the existing SQL Server default constraints.

### Reason

The EF Core model should accurately represent
the existing database default behavior.

The database defaults already exist.

Recreating or modifying the existing database
columns is unnecessary for this synchronization.

### Affected File

Data/ApplicationDbContext.cs

### Implementation Result

Both default value mappings were added.

The migration was regenerated after the
model mapping correction.

The updated migration snapshot represents
both default values.

The existing SQL Server default constraints
were preserved.

The final backend build succeeded.

No pending EF Core model changes remain.

### Limitations

Default values establish initial citation counts.

They do not replace citation count triggers
or establish correctness of citation matching.

Existing trigger UPDATE behavior and concurrent
operations require further development or testing.

## ADR-030 - Migration Reversibility and Verification

Date: 28 November 2026
Decision Status: APPROVED
Implementation: COMPLETED FOR CURRENT BASELINE

### Decision

Significant database migrations must be reviewed
and tested before approval for original database use.

The current baseline migration must demonstrate
successful application, rollback and reapplication
on the isolated test database.

### Required Verification

1. Verify the target database.
2. Review generated migration operations.
3. Review forward and rollback SQL.
4. Apply the approved migration.
5. Inspect affected database structures.
6. Execute relevant functional tests.
7. Roll back the migration.
8. Compare the restored baseline structure.
9. Reapply the migration.
10. Verify final database integrity.
11. Verify EF Core migration and model consistency.
12. Document observed results and limitations.

### Reason

A successful migration command does not
independently establish database correctness.

Rollback testing provides evidence that the
approved schema changes can be reversed
under the tested conditions.

Functional testing verifies that existing
database behavior remains operational.

### Implementation Result

| Verification | Result |
|---|---|
| Migration application | PASS |
| Unique index enforcement | 5/5 PASS |
| Article citation trigger | 7/7 PASS |
| Author citation trigger | 7/7 PASS |
| Stored procedure execution | 9/9 PASS |
| Total functional tests | 28/28 PASS |
| Migration rollback | PASS |
| Rollback structural checks | 11/11 PASS |
| Migration reapplication | PASS |
| Final structural checks | 13/13 PASS |
| SQL Server DBCC CHECKDB | PASS |
| Pending EF Core model changes | None |
| Final backend build | PASS |
| Remaining temporary application records | 0 |

### Limitations

The executed migration tests used an initially
empty application database.

Synthetic functional test records were inserted
and subsequently rolled back.

Populated academic data preservation has not
yet been demonstrated.

SQL Server identity counters may advance during
rolled-back insertions.

Identity counters were not reset.

Concurrent database operations remain unverified.

Existing citation triggers handle INSERT and DELETE
but not UPDATE operations.

Passing the executed tests does not establish
complete database module correctness.

### Related Documentation

- DATABASE.md
- TESTING.md
- PROGRESS.md
- CHANGELOG.md

## ADR-031 - Reproducible Database Initialization

Date: 28 November 2026
Decision Status: APPROVED
Implementation: PENDING

### Context

The original InitialCreate migration contains
no application table creation operations.

The baseline synchronization migration assumes
that the original database schema already exists.

### Problem

The current migration chain cannot independently
initialize a completely empty SQL Server database.

This creates a deployment and team environment
reproducibility limitation.

### Alternatives Considered

- Require every developer to restore the original backup.
- Rewrite the existing migration history.
- Introduce a reproducible original schema
  initialization script.

### Decision

Preserve the existing migration history.

Prepare a reproducible SQL Server initialization
script for the original database schema.

The initialization strategy must establish the
correct original migration baseline before
subsequent EF Core migrations are applied.

The script must include the required:

- Application tables.
- Column definitions.
- Identity configurations.
- Primary keys.
- Foreign keys.
- Original unique constraints.
- Original indexes.
- Default constraints.
- Database triggers.
- Stored procedure.
- Compatible original migration history.

### Reason

A reproducible initialization process enables
team members to establish compatible database
environments without rewriting historical migrations.

It also preserves database objects that are not
fully created through the current EF Core
migration chain.

### Required Verification

- Review the complete initialization script.
- Execute it against a separate empty database.
- Verify the original database structure.
- Verify migration history consistency.
- Apply the synchronization migration.
- Verify the final schema and SQL modules.
- Execute relevant functional tests.
- Verify database integrity.
- Document setup instructions.

### Current Status

The initialization strategy has been approved.

The initialization script has not yet been created
or practically verified.

The existing backup restoration process is
currently the verified recovery method.

### Limitations

The exact initialization script, deployment
procedure and fresh database test environment
require further preparation and review.

The existing migration chain must not be
represented as a complete fresh database
initialization solution.

## ADR-032 - Explicit Database Targeting

Date: 28 November 2026
Decision Status: APPROVED
Implementation: COMPLETED FOR CURRENT DEVELOPMENT SESSION

### Context

The backend default connection string targets
the original SQL Server database.

Migration testing must instead target the
isolated test database.

### Decision

Use a session-specific environment variable
to override the default database connection
during local migration testing.

Environment variable:

ConnectionStrings__DefaultConnection

Verify the active EF Core database target
before executing migration commands.

Use an explicit connection string with
database update commands.

Verify the selected database in SQL Server
Management Studio before running test scripts.

### Reason

Explicit targeting reduces the risk of applying
experimental migrations to the original database.

A session-specific override avoids committing
temporary test configuration changes.

### Required Safeguards

- Verify the current Git development branch.
- Verify the intended database name.
- Verify the EF Core database connection.
- Inspect pending migrations.
- Review migration operations.
- Use explicit database update connection targeting.
- Use database name guards in destructive
  or synthetic record test scripts.
- Obtain separate approval before modifying
  the original database.

### Implementation Result

The session-specific environment variable
was configured successfully.

EF Core DbContext information confirmed
BIITDigitalLibraryDB_Test as the active target.

Migration application, rollback and reapplication
used explicit test database connections.

SQL Server verification confirmed that the
original migration history remained unchanged.

### Limitations

The environment variable applies only to
the current command-line session and its
child processes.

A new command-line session requires
connection configuration and verification.

The environment override is a targeting safeguard,
not a permission-level security boundary.

The development account can still access
the original database.

Future migration operations require renewed
database target verification.

No temporary connection override or private
credentials should be committed to GitHub.


## 3. Pending Technical Decisions

Last updated: 28 November 2026.

### 3.1 Approved Database Decisions

The following technical approaches have
already been approved:

- Controlled EF Core migration synchronization.
- Isolated database migration testing.
- Existing uniqueness mechanism alignment.
- Existing citation count default mapping.
- Migration rollback and reapplication testing.
- Reproducible original schema initialization strategy.
- Explicit database connection targeting.
- Incremental database improvement sequence.
- Preservation of original author sequence.
- Separation of printed and physical page numbers.
- Department and area classification approach.
- Proposed bibliographic reference structures.
- Verified reference matching and manual review.

Approval does not establish complete implementation.

The detailed functional database design remains
subject to verified academic data requirements
and implementation review.

### 3.2 Pending Detailed Technical Decisions

The following decisions require further
evaluation or explicit approval:

- Final column definitions and constraints for
  functional database schema improvements.
- Exact original schema initialization script
  and deployment procedure.
- Original database migration application.
- Printed page number nullability and support
  for non-numeric page labels.
- Verified department and area classification values.
- Final academic classification cardinality.
- Bibliographic reference validation rules.
- Detailed referenced author identity resolution.
- Long-term role of existing ArticleReference
  and MissedReferences structures.
- Final author citation metric and ranking semantics.
- Reference matching scoring rules.
- Citation relationship UPDATE handling.
- Concurrent citation operation strategy.
- Exact API request and response DTOs.
- Flutter dependency selection.
- PDF viewer package selection.
- Authentication token lifecycle.
- Web authentication storage strategy.
- Parser execution and output configuration.
- Final PDF storage configuration.
- OCR support scope.

### 3.3 Pending Implementation and Verification

- Reproducible original database initialization script.
- Fresh database initialization testing.
- Original database migration after separate approval.
- Populated academic data migration preservation.
- Independent external backup.
- Approved functional database schema improvements.
- Verified academic data seeding.
- Database and API integration.
- Final database baseline Git commit and synchronization.

These items must not be treated as completed
implementation decisions.

Approved approaches, pending technical details
and practically verified implementation must
remain clearly distinguishable.

## 4. Future Decision Record Template

ADR Number:

Decision Title:

Date:

Decision Status:

Implementation Status:

Context:

Problem:

Alternatives Considered:

Selected Decision:

Reason:

Expected Benefits:

Limitations and Trade-offs:

Affected Modules:

Affected Files:

Required Tests:

Approval:

Implementation Result:

Related Git Commit:

## 5. Decision Change Policy

Do not silently replace approved
architectural decisions.

When a significant change is required:

1. Explain the existing decision.
2. Explain the new requirement.
3. Identify available alternatives.
4. Explain the expected impact.
5. Obtain explicit approval.
6. Implement and test the change.
7. Record the updated decision.
8. Reference the relevant Git commit.

Superseded decisions should remain
available as historical records.

The objective is to maintain a clear,
understandable and adaptable project
architecture.

## ADR-033 - Centralized API Connectivity

Date: 4 December 2026

Implementation: IMPLEMENTED

### Decision

Use centralized API configuration, a reusable HTTP client and consistent API exception handling in Flutter.

Allow the Flutter web development origin http://localhost:3000 through a development-only backend CORS policy.

### Reason

- Avoid duplicated HTTP communication logic.
- Simplify backend integration.
- Centralize request timeouts and error handling.
- Support configurable backend addresses.

### Verification

- Complete Flutter test suite: 10/10 passed.
- Live Flutter web, backend and SQL Server connectivity verified.
- Approved and unapproved CORS origins tested.

### Limitations

Physical Android API connectivity, production deployment and authentication integration remain pending.

CORS does not replace authentication or authorization.

## ADR-034 - Isolated Parser Execution

Date: 4 December 2026

Implementation: IMPLEMENTED

### Decision

Use configurable parser settings and independent temporary input and output files for each parsing request.

Configure a backend parser execution timeout of 480 seconds.

Preserve the existing Python extraction algorithm and JSON response structure.

### Reason

The previous implementation depended on machine-specific paths and a shared JSON output file.

Independent files reduce the risk of requests interfering with one another.

### Alternatives

- Continue using a shared JSON output file.
- Completely rewrite the Python parser.

### Verification

- Backend compilation passed.
- Real magazine upload returned HTTP 200.
- Parser extracted 33 articles.
- Invalid file extension and invalid PDF signature were rejected.
- Temporary directory cleanup passed.

### Limitations

Concurrent request isolation and timeout enforcement require dedicated runtime tests.

Extraction accuracy, permanent PDF storage and verified database persistence remain separate implementation tasks.