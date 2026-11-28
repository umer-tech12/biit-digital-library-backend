# BIIT Digital Library - System Architecture

## 1. Architecture Status

Date: 28 November 2026

This document defines the approved target architecture
and records the existing backend baseline.

The target architecture is not yet fully implemented.

## 2. System Overview

BIIT Digital Library consists of three frontend
applications connected to one common backend.

- Flutter Mobile Application - Umer
- React Native Mobile Application - Hashir
- ReactJS Web Application - Itrat
- ASP.NET Core Web API - Common Backend
- SQL Server - Central Database
- Python Parser - PDF Metadata and Reference Extraction

All frontend applications must use the same backend,
database, business rules and API contracts.

## 3. High-Level Architecture

    Flutter       React Native       ReactJS
       |               |                |
       +---------------+----------------+
                       |
                 REST API / JSON
                       |
             ASP.NET Core Web API
                       |
          +------------+------------+
          |            |            |
      SQL Server   Python Parser  PDF Storage

Frontend applications must never communicate directly
with SQL Server or execute the Python parser directly.

## 4. Flutter Architecture

The approved Flutter architecture is a lightweight,
feature-based modular MVVM architecture.

MVVM stands for Model-View-ViewModel.

### Responsibilities

- View: User interface and user interactions.
- ViewModel: Screen state and presentation logic.
- Model: Structured application data.
- Repository: Data retrieval and API communication.
- API Client: Centralized HTTP communication.

### Data Flow

    Screen
      |
    ViewModel
      |
    Repository
      |
    Central API Client
      |
    ASP.NET Core Web API
      |
    SQL Server

### Proposed Flutter Directory Structure

    lib/
      main.dart
      app.dart
      core/
        config/
        constants/
        theme/
        network/
        routes/
        storage/
        errors/
        utils/
      shared/
        models/
        widgets/
      features/
        auth/
        student_dashboard/
        librarian_dashboard/
        digital_library/
        search/
        publication_details/
        pdf_reader/
        authors/
        citations/
        analytics/
        library_management/
        upload_parse/
        reference_management/

    assets/
      images/
      icons/

    test/
    integration_test/
    docs/

Feature-specific folders may contain:

- models
- repositories
- viewmodels
- screens
- widgets

Folders and abstractions should only be introduced
when they provide meaningful architectural value.

## 5. State Management

Provider with ChangeNotifier is the approved Flutter
state management approach.

- Global authentication and session state.
- Feature-specific ViewModels.
- Local setState for simple widget-level UI state.
- Centralized loading, success and error handling.
- Avoid unnecessary global state.
- Dispose resources correctly.

## 6. UI Design System

The Flutter application will use a centralized theme.

- Primary color: Navy Blue (#1D3B63)
- Cards: White
- Background: Light grey or off-white
- Consistent typography
- Consistent spacing and border radius
- Reusable buttons, cards and form fields
- Consistent loading, empty and error states
- Mobile-first responsive layouts

Avoid duplicating styling across individual screens.

## 7. Navigation Architecture

Navigation must be centrally managed.

The system supports two user roles:

- Student
- Librarian

Authenticated routes must be protected.

Frontend route protection improves user experience,
but actual authorization must be enforced by the API.

## 8. Backend Architecture

The common backend uses ASP.NET Core Web API
targeting .NET 8.

The approved target architecture is lightweight
layered architecture.

### Request Flow

    API Controller
         |
    Business Service
         |
    ApplicationDbContext
         |
    SQL Server

### Proposed Backend Structure

    BIITDigitalLibrary.API/
      Controllers/
      Data/
      Models/
      DTOs/
        Auth/
        Publications/
        Authors/
        Citations/
        Parsing/
      Services/
      Helpers/
      PythonParser/
      Migrations/
      Properties/
      Program.cs
      appsettings.json

### Responsibilities

Controllers:
- Receive HTTP requests.
- Validate request structure.
- Return appropriate HTTP responses.
- Delegate business operations to services.

Services:
- Implement shared business rules.
- Manage publication operations.
- Perform reference matching.
- Coordinate citation processing.
- Coordinate parser execution.
- Generate consistent citation formatting.

DTOs:
- Define API request and response contracts.
- Prevent unnecessary database entity exposure.
- Maintain consistent frontend communication.

ApplicationDbContext:
- Manage Entity Framework Core database access.
- Define entity relationships and mappings.

Models:
- Represent database entities and relationships.

## 9. Database Architecture

SQL Server is the central relational database.

The existing database contains nine application tables:

- Users
- Magazine
- Article
- ArticlePageRange
- Author
- AuthorArticle
- ArticleReference
- ArticleCitation
- MissedReferences

Existing constraints, relationships, triggers and
stored procedures must be reviewed before modification.

Database schema changes require:

- Verified requirements.
- Backup before modification.
- Safe migration or SQL script strategy.
- Data integrity validation.
- Functional testing.
- Documentation updates.

## 10. Python Parser Architecture

The Python parser uses PyMuPDF and rule-based
extraction techniques.

Current extraction capabilities include:

- Magazine metadata
- Article titles
- Article authors
- Physical PDF page ranges
- Numbered references
- Referenced authors
- Reference titles
- Publication years
- Reference page ranges

The parser produces structured JSON.

The backend is responsible for validation, matching,
review coordination and verified database persistence.

Extracted data must not automatically be considered
accurate or verified.

Parser improvements must be evaluated against
manually verified academic publications.

## 11. PDF Management

The target system will preserve original academic PDFs
in backend-managed storage.

The system must distinguish between:

- Printed publication page numbers.
- Physical PDF page numbers.

The integrated PDF reader must navigate to the
verified physical starting page of an article.

Frontend applications must not depend on local
Windows file paths.

## 12. Reference and Citation Management

The target reference management workflow is:

    Upload PDF
        |
    Extract Metadata and References
        |
    Validate Extracted Data
        |
    Find Matching Publications
        |
    Librarian Review
        |
    Confirm or Reject Match
        |
    Save Verified Records
        |
    Update Citation Counts

Uncertain references must remain available for review.

Matching must not rely exclusively on author names.

Verified titles, authors, publication years and DOI
values should be considered when available.

Article citation counts represent distinct verified
citing articles.

The author citation metric requires final validation
before being exposed consistently across frontends.

APA 7 formatting must preserve verified author order
and accurate publication metadata.

## 13. Security Architecture

The planned security implementation includes:

- Secure password hashing.
- JWT-based authentication.
- Backend-enforced role authorization.
- Student-only public registration.
- Authorized librarian account creation.
- Secure mobile token storage.
- Input validation.
- PDF content and size validation.
- Safe API error responses.
- Restricted CORS configuration.
- Environment-specific configuration.
- No hardcoded authentication secrets.

These controls are planned and are not yet fully
implemented in the existing backend.

## 14. Development Principles

- Keep code simple, readable and maintainable.
- Separate UI, business logic and data access.
- Follow the DRY principle.
- Reuse existing components where appropriate.
- Avoid unnecessary dependencies.
- Avoid premature optimization.
- Avoid overengineering.
- Use meaningful names.
- Maintain null safety.
- Use verified academic data.
- Never invent publication metadata.
- Maintain consistent API contracts.
- Preserve existing working functionality.
- Support future requirement changes.
- Document significant technical decisions.

## 15. Mandatory Development Workflow

For every new feature or modification:

1. Understand the requirement.
2. Identify affected modules.
3. Inspect existing implementation.
4. Identify reusable components.
5. Prepare an implementation plan.
6. Explain files to be created or modified.
7. Implement compatible and complete code.
8. Test functionality and integration.
9. Understand the implemented code.
10. Update relevant documentation.
11. Commit verified changes to Git.

Major architectural and database changes require
explicit approval before implementation.

## 16. Testing Strategy

Testing will include:

- Backend API testing.
- Database integrity testing.
- Citation trigger testing.
- Parser accuracy testing.
- Flutter unit testing where appropriate.
- Flutter widget testing.
- Integration testing.
- Physical Android device testing.
- Cross-platform functionality verification.
- Complete student and librarian workflow testing.

## 17. Existing Baseline Limitations

The original backend baseline contains:

- Three existing API endpoints.
- Nine application database tables.
- Operational database connectivity.
- Operational Python parser integration.
- Machine-specific parser paths.
- Shared parser output file.
- Empty migration snapshot.
- No implemented authentication workflow.
- No permanent PDF storage workflow.
- No complete publication management APIs.
- No complete reference matching workflow.

The application database currently contains no
academic or user records.

These limitations will be addressed incrementally.

## 18. Architecture Change Policy

The architecture must remain flexible enough to
support future approved FYP requirements.

Changes should minimize their impact on unrelated
features and preserve common backend compatibility.

Significant changes must be explained, approved,
tested and recorded in DECISIONS.md.