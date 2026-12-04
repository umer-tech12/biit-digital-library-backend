# BIIT Digital Library - API Contracts

## 1. Document Status

Date: 28 November 2026

This document records existing API endpoints and
proposed API contracts for future implementation.

Proposed endpoints are not currently operational.
Exact request and response DTOs will be finalized
during implementation and testing.

## 2. Purpose

All three frontend applications must communicate
with the same ASP.NET Core Web API.

- Flutter - Umer
- React Native - Hashir
- ReactJS - Itrat

All platforms must use consistent API contracts,
business rules, validation and database records.

## 3. Local Development Base URL

Current backend URL:

http://localhost:5139

Swagger documentation:

http://localhost:5139/swagger/index.html

The localhost address is suitable for applications
running on the backend development computer.

Physical mobile devices require a reachable backend
network address and appropriate network configuration.

Production communication must use HTTPS.

Frontend base URLs must be centrally configurable.

## 4. Communication Standards

- REST-based HTTP communication.
- JSON request and response bodies where applicable.
- Multipart form data for PDF uploads.
- Consistent HTTP status codes.
- Typed request and response models.
- Centralized API error handling.
- Backend-enforced authorization.
- No direct frontend access to SQL Server.

## 5. Existing Verified API Endpoints

### 5.1 Database Connectivity

Method: GET

Endpoint: /api/DatabaseTest

Purpose:
Verify SQL Server database connectivity.

Verified successful response:

    {
      "databaseConnected": true,
      "message": "SQL Server connection successful."
    }

Verified HTTP status: 200

This endpoint verifies connectivity only.
It does not verify complete database functionality.

### 5.2 PDF Upload and Parsing

Method: POST

Endpoint: /api/Parsing/upload

Content Type: multipart/form-data

Request field:

- file: PDF file

Current request size limit: 250000000 bytes.

Existing validation:

- File must not be empty.
- File extension must be .pdf.

Current processing workflow:

1. Receive uploaded PDF.
2. Save temporary PDF.
3. Execute Python parser.
4. Read generated JSON.
5. Return extraction results.
6. Delete temporary PDF.

Existing response structure:

    {
      "Magazine": {
        "Name": "...",
        "Volume": 0,
        "Issue": 0,
        "Editor": "...",
        "Publisher": "...",
        "Year": 0
      },
      "TotalArticlesExtracted": 0,
      "Articles": []
    }

The values above are structural placeholders,
not actual academic publication records.

Each extracted article currently contains:

- Title
- PFrom
- PTo
- Authors
- ArticleReferences

Each extracted reference currently contains:

- ref_no
- ReferredAuthors
- Title
- Year
- PFrom
- PTo

Verified HTTP status: 200

The current endpoint returns extracted data.
It does not automatically save verified publication
records into SQL Server.

Current limitations:

- No librarian authorization.
- Machine-specific parser paths.
- Shared JSON output file.
- No permanent PDF storage.
- No complete reference matching workflow.
- Extraction accuracy requires improvement.

### 5.3 Default Development Endpoint

Method: GET

Endpoint: /WeatherForecast

This is a default ASP.NET Core development endpoint.

It is not part of the academic library functionality.

## 6. Proposed Authentication APIs

POST /api/auth/register

Purpose:
Register a student account.

POST /api/auth/login

Purpose:
Authenticate a registered user.

GET /api/auth/me

Purpose:
Retrieve the authenticated user's profile and role.

Public registration must not allow users to assign
themselves the Librarian role.

Authentication response contracts and token lifecycle
will be finalized during implementation.

## 7. Proposed Publication APIs

GET /api/publications

Purpose:
Retrieve available academic publications.

GET /api/publications/{id}

Purpose:
Retrieve verified publication details.

GET /api/publications/{id}/related

Purpose:
Retrieve meaningfully related publications.

GET /api/publications/{id}/citations

Purpose:
Retrieve distinct verified articles citing the
selected publication.

GET /api/publications/{id}/reference

Purpose:
Retrieve formatted APA 7 reference and in-text
citation information.

The publication identifier and DTO structure must
be finalized before frontend integration.

## 8. Proposed Search API

GET /api/search

Planned search and filtering capabilities:

- Publication title
- Author name
- Department
- Area
- Publication year

Department and area values must originate from
verified database records.

Area filtering must depend on the selected department.

Search must prioritize relevant results.

Related publications must first satisfy meaningful
relevance criteria before citation-based sorting.

Exact query parameter names will be finalized
during implementation.

## 9. Proposed Author APIs

GET /api/authors

Purpose:
Retrieve available academic authors.

GET /api/authors/{id}

Purpose:
Retrieve author details and associated publications.

Author citation metrics must be clearly defined
and consistently applied across all frontends.

## 10. Proposed PDF API

GET /api/pdf/{magazineId}

Purpose:
Provide authorized access to the original magazine PDF.

Publication details must include verified physical
PDF page information for automatic article navigation.

Printed publication page numbers must remain
distinct from physical PDF page numbers.

Frontend applications must not receive or depend
on local Windows filesystem paths.

## 11. Proposed Analytics APIs

GET /api/analytics/most-cited-authors

GET /api/analytics/most-cited-publications

GET /api/analytics/overview

Analytics must use verified internal database records.

Citation counts must not be invented or retrieved
through unauthorized external scraping.

## 12. Proposed Librarian APIs

POST /api/parsing/upload

Purpose:
Extend the existing upload and parsing workflow
with appropriate librarian authorization.

GET /api/references/missed

Purpose:
Retrieve unresolved references requiring review.

POST /api/references/match

Purpose:
Find possible matching academic publications.

POST /api/references/confirm

Purpose:
Confirm a verified reference match.

POST /api/references/reject

Purpose:
Reject an incorrect reference match.

POST /api/library/import

Purpose:
Persist reviewed and verified academic records.

The exact parsing job, review and import contracts
will be finalized during implementation.

Uncertain references must remain available for review.

## 13. Proposed HTTP Status Code Standards

200 OK
Successful request.

201 Created
Resource successfully created.

400 Bad Request
Invalid request or input validation failure.

401 Unauthorized
Missing or invalid authentication.

403 Forbidden
Authenticated user lacks required permission.

404 Not Found
Requested resource does not exist.

409 Conflict
Duplicate record or conflicting operation.

413 Content Too Large
Uploaded file exceeds the permitted size.

500 Internal Server Error
Unexpected backend failure.

These are target API standards.
Existing endpoints do not yet implement all of them.

## 14. Authentication and Authorization

Planned authentication mechanism:

JWT Bearer authentication.

Protected requests will include:

    Authorization: Bearer ACCESS_TOKEN

The backend must enforce Student and Librarian
permissions independently of frontend navigation.

Passwords, password hashes and authentication
secrets must never be exposed in API responses.

## 15. API Error Handling

The target backend must provide consistent and
user-friendly error responses.

Errors should communicate:

- Appropriate HTTP status.
- Safe error message.
- Validation details when applicable.

Internal exception details, database connection
information and filesystem paths must not be exposed
to application users.

The final error response format will be agreed
before frontend integration.

## 16. API Contract Management Rules

- Define DTOs before frontend integration.
- Use consistent property names and data types.
- Clearly define nullable and required fields.
- Do not expose unnecessary database entities.
- Do not invent API response fields.
- Document request and response examples.
- Test endpoints using Swagger.
- Communicate contract changes to all team members.
- Update frontend models when contracts change.
- Avoid unnecessary breaking changes.

## 17. API Implementation Status

Currently verified:

- Database connectivity endpoint.
- PDF upload and parsing endpoint.

Existing but unrelated to library functionality:

- WeatherForecast endpoint.

All other endpoints in this document are proposed.

An endpoint must only be marked as implemented
after development and relevant testing.

## 18. Integration Workflow

1. Confirm feature requirements.
2. Define request and response DTOs.
3. Implement backend endpoint.
4. Test using Swagger.
5. Document verified request and response examples.
6. Share the contract with frontend developers.
7. Integrate all three frontend applications.
8. Verify consistent behavior across platforms.
9. Update documentation and commit changes.

## 19. Updated PDF Parsing API Contract - 4 December 2026

This section supersedes outdated parser implementation details in Section 5.2.

### Endpoint

POST /api/Parsing/upload

Development base URL:

http://localhost:5139

Content-Type: multipart/form-data

Required request field: file

Request size limit: 250000000 bytes, including applicable multipart request limits.

### Successful Response

HTTP 200 OK

The existing JSON response structure remains unchanged.

Root properties:

- Magazine
- TotalArticlesExtracted
- Articles

Magazine properties:

- Name
- Volume
- Issue
- Editor
- Publisher
- Year

Article properties:

- Title
- PFrom
- PTo
- Authors
- ArticleReferences

Reference properties:

- ref_no
- ReferredAuthors
- Title
- Year
- PFrom
- PTo

Article PFrom and PTo represent one-based physical PDF page numbers.

Reference page values represent extracted bibliographic page information.

### Verified Validation Responses

HTTP 400 Bad Request - Invalid extension:

```json
{
  "message": "Only PDF files are allowed."
}
```

HTTP 400 Bad Request - Invalid PDF signature:

```json
{
  "message": "The selected file is not a valid PDF."
}
```

### Backend Execution

- Configurable Python executable.
- Relative parser script path.
- Independent temporary input and output files.
- Configured parser execution timeout: 480 seconds.
- Temporary file cleanup.

### Frontend Integration Requirements

- Send the selected PDF using the multipart field named file.
- Display a loading state during parsing.
- Handle unsuccessful HTTP responses.
- Use typed models for extraction results.
- Preserve actual extracted values.
- Do not invent missing academic metadata.
- Do not report successful database persistence after parsing alone.

### Current Limitations

- Librarian authorization is not yet implemented.
- Document type is not currently an API request field.
- Permanent PDF storage is not implemented.
- Parsing results are not automatically saved to SQL Server.
- Verified citation matching is not yet integrated.
- Extraction accuracy requires improvement.

The endpoint has been verified using Swagger and command-line HTTP requests. Actual Flutter PDF upload integration remains pending.