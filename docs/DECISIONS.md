# BIIT Digital Library - Technical Decision Records

## 1. Document Purpose

Created: 28 November 2026

This document records significant architectural,
technical and development decisions.

Each decision should explain:

- What was decided.
- Why the decision was made.
- What alternatives were considered.
- What benefits and limitations exist.
- Whether implementation has been completed.

An approved decision does not automatically
mean that its implementation is complete.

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

- Create verified backups.
- Inspect existing schema.
- Review affected relationships.
- Approve significant schema changes.
- Test data integrity.
- Synchronize Entity Framework models.

### Considerations

The migration snapshot is inconsistent
with the actual database schema.

A safe migration strategy remains pending.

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
- Exclude generated build files.
- Exclude passwords and secrets.
- Exclude original academic PDFs.
- Exclude database backups.
- Exclude generated parser output.

### Current Status

The private backend repository exists.

Original baseline commit:

d881806

Main and develop branches have been
created and synchronized.

Frontend repositories remain pending.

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

### Current Status

- Original backend backup created.
- Original database backup created.
- Database backup verification successful.
- Original backend committed to GitHub.

### Considerations

Actual database restoration remains untested.

Local backups on partitions of the same
physical disk do not protect against
physical disk failure.

An independent external backup is required
for stronger recovery protection.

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

## 3. Pending Technical Decisions

The following decisions require further
evaluation or explicit approval:

- Safe Entity Framework migration strategy.
- Final database schema changes.
- Department and area relationships.
- Complete bibliographic reference schema.
- Referenced author relationship design.
- Final author citation metric.
- Reference matching scoring rules.
- Exact API request and response DTOs.
- Flutter dependency selection.
- PDF viewer package selection.
- Authentication token lifecycle.
- Web authentication storage strategy.
- Parser execution and output configuration.
- Final PDF storage configuration.
- OCR support scope.

These items must not be treated as
finalized implementation decisions.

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