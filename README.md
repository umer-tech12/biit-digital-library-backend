# BIIT Digital Library - Reference & Citation Management System

## Latest Team Backend Setup

For Flutter, React Native and ReactJS developers, follow the
[Team Backend Setup Guide](docs/TEAM_BACKEND_SETUP.md).

Updated on 9 December 2026.

This guide contains the latest verified database initialization
sequence, Python dependencies, parser configuration, development
CORS settings, API integration instructions and current limitations.

Where older setup instructions differ, follow the latest team guide.



## Project Overview

BIIT Digital Library is a Final Year Project (FYP) developed for the Barani Institute of Information Technology (BIIT).

The system aims to provide a centralized academic digital library with publication discovery, PDF reading, reference extraction, citation management, and citation analytics.

## Development Team

| Member | Responsibility |
|---|---|
| Umer | Flutter, Backend, Database and Python Parser |
| Hashir Aftab Khattak | React Native |
| Itrat Raza | ReactJS |

## Technology Stack

- Flutter and Dart - Mobile Application
- React Native - Mobile Application
- ReactJS - Web Application
- ASP.NET Core Web API (.NET 8) - Common Backend
- SQL Server - Database
- Entity Framework Core - Database Access
- Python and PyMuPDF - PDF Parsing
- Git and GitHub - Version Control

## System Architecture

All three frontend applications are designed to communicate with a common ASP.NET Core Web API.

The backend is designed to manage database operations, authentication, publication management, reference matching, citation processing, and Python parser integration. Currently, database connectivity and Python parser integration have been verified; the remaining functionality requires implementation and testing.

Frontend applications must not access SQL Server directly.

## User Roles

### Student (Planned)

- Registration and authentication
- Digital library browsing
- Publication search and filtering
- Integrated PDF reading
- APA 7 reference and in-text citation generation
- Author exploration
- Citation analytics
- Related publications and citing articles

### Librarian (Planned)

- Secure authentication
- Digital library management
- PDF upload and parsing
- Extracted metadata review
- Reference matching and confirmation
- Missed reference management
- Verified data persistence
- Citation analytics

## Current Development Status

Baseline verified on 28 November 2026.

### Verified

- ASP.NET Core Web API builds and runs successfully.
- SQL Server database connectivity is operational.
- Python PDF parser integration is operational.
- PDF upload and JSON extraction work through Swagger.
- Nine application database tables exist.
- Original backend and database backups have been created.
- Private GitHub repository and development branches are configured.

### Pending Improvements

- Database schema improvements and migration synchronization
- Verified academic data seeding
- Authentication and role-based authorization
- Publication search and filtering APIs
- Permanent PDF storage and secure access
- Printed and physical page number management
- APA 7 citation formatting
- Reference matching and confirmation
- Parser accuracy improvements
- Frontend integration and functional testing

The existing parser produces structured JSON but its extraction accuracy is not yet fully validated.

## Existing API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/DatabaseTest | Verify database connectivity |
| POST | /api/Parsing/upload | Upload and parse a PDF |
| GET | /WeatherForecast | Default development endpoint |

## Backend Setup

### Prerequisites

- .NET SDK compatible with .NET 8
- ASP.NET Core 8 Runtime
- SQL Server
- Python
- PyMuPDF
- Git

### Running the Backend

Open a terminal in the BIITDigitalLibrary.API directory.

```bash
dotnet restore
dotnet build
dotnet run
```

Current local Swagger URL:

http://localhost:5139/swagger/index.html

The SQL Server connection string and Python parser paths must match the local development environment.

## Git Branching Strategy

- main: Stable and tested versions
- develop: Active development and integration
- feature/*: Individual feature development when required
- fix/*: Bug fixes when required



## Documentation

Technical documentation is maintained in the docs directory.

| Document | Purpose |
|---|---|
| [System Architecture](docs/ARCHITECTURE.md) | System design and architectural structure |
| [API Contracts](docs/API_CONTRACTS.md) | Existing and proposed API specifications |
| [Database Documentation](docs/DATABASE.md) | Database structure and improvement strategy |
| [Parser Documentation](docs/PARSER.md) | Python parser functionality and accuracy evaluation |
| [Testing Documentation](docs/TESTING.md) | Test results and planned testing strategy |
| [Development Progress](docs/PROGRESS.md) | Development roadmap and progress tracking |
| [Technical Decisions](docs/DECISIONS.md) | Architecture and technical decision records |
| [Demonstration Guide](docs/DEMO_GUIDE.md) | FYP demonstration and pitching preparation |
| [Changelog](CHANGELOG.md) | Significant project changes |

Documentation distinguishes verified functionality from
approved plans and pending implementation.

## Development Milestones

- Internal implementation target: 8 December 2026
- Testing and demo preparation: 9-11 December 2026
- FYP working demonstration and pitching: 12 December 2026

## Repository Privacy

This is a private academic project repository.

Passwords, authentication secrets, database backups, original academic PDFs, and generated parser output must not be committed.

## Project Status

Under active development.
