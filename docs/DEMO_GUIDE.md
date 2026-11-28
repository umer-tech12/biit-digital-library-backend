# BIIT Digital Library - Demonstration and Pitching Guide

## 1. Document Status

Created: 28 November 2026

Project:
BIIT Digital Library - Reference & Citation Management System

Institute:
Barani Institute of Information Technology (BIIT)

Project Stage:
Final Year Project - FYP-1

Demonstration Date:
12 December 2026

Internal Implementation Target:
8 December 2026

This document defines the planned demonstration
and preparation strategy.

The complete application is not yet ready
for demonstration.

This guide must be updated according to actual
implementation and testing results.

## 2. Demonstration Objectives

The demonstration should establish that:

- The project is a functional academic digital library.
- Three frontend applications use one common backend.
- Academic information originates from verified data.
- Students can discover and read publications.
- Students can access accurate citation information.
- Librarians can upload and process academic PDFs.
- Extracted references can be reviewed and matched.
- Verified records are persisted in SQL Server.
- Citation counts originate from internal relationships.
- Each team member understands their implementation.

The demonstration must prioritize working functionality
rather than static UI mockups.

## 3. Development Team

### Umer

Primary demonstration responsibilities:

- Flutter mobile application.
- Common backend architecture.
- ASP.NET Core Web API.
- SQL Server database.
- Python parser.
- Reference matching.
- Citation management.
- APA 7 formatting.
- PDF integration.

### Hashir Aftab Khattak

Primary demonstration responsibilities:

- React Native mobile application.
- Student and librarian interfaces.
- Navigation and state management.
- Common backend integration.
- React Native implementation explanation.

### Itrat Raza

Primary demonstration responsibilities:

- ReactJS web application.
- Student and librarian interfaces.
- Navigation and state management.
- Common backend integration.
- ReactJS implementation explanation.

All members must understand the overall system,
even when their primary responsibilities differ.

## 4. System Architecture Explanation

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

The three frontend applications represent
different interfaces of the same system.

The common backend manages shared business
rules and academic information.

SQL Server provides centralized data storage.

The Python parser extracts academic metadata
and bibliographic references from PDFs.

Frontend applications do not communicate
directly with SQL Server.

## 5. Demonstration Environment

Required components:

- Development laptop.
- Physical Android device.
- USB cable and charger.
- Flutter application.
- React Native application.
- ReactJS web application.
- ASP.NET Core Web API.
- SQL Server database.
- Python environment.
- Required Python dependencies.
- Original academic PDFs.
- Verified academic dataset.
- Student demonstration account.
- Librarian demonstration account.
- Reliable local network configuration.

Actual demonstration account credentials
must not be committed to GitHub.

## 6. Backend Startup Procedure

Current backend project location:

    D:\FYP\Backend-ASP.net-core-web-api\
    BIITDigitalLibrary\BIITDigitalLibrary.API

Open a terminal in the backend project directory.

Execute:

    dotnet build
    dotnet run

Current development URL:

    http://localhost:5139

Current Swagger URL:

    http://localhost:5139/swagger/index.html

Verify that the application starts successfully.

The final demonstration network configuration
must be tested before the meeting.

Physical mobile devices cannot access the
laptop backend through their own localhost address.

## 7. Database Startup Verification

Before starting the demonstration:

- Verify SQL Server service availability.
- Verify the correct database is accessible.
- Verify the backend connection string.
- Verify academic records are available.
- Verify student and librarian accounts.
- Verify citation relationships.
- Verify original PDF associations.
- Verify required database constraints.
- Verify the latest database backup.

Current database name:

    BIITDigitalLibraryDB

Database connectivity alone does not establish
complete database functionality.

## 8. Flutter Startup Procedure

Planned Flutter project location:

    G:\FlutterProjects\biit_digital_library

The actual Flutter project must be created
and configured before this procedure is used.

Planned startup commands:

    flutter pub get
    flutter devices
    flutter run

For physical Android testing:

- Connect the Android device.
- Enable USB debugging.
- Authorize the development computer.
- Verify device availability.
- Verify backend network connectivity.
- Launch the application.

A tested demonstration APK should also
be prepared before the meeting.

## 9. React Native Startup Procedure

The final startup commands must be documented
by the responsible React Native developer.

Required verification:

- Dependencies installed.
- Application builds successfully.
- Application launches successfully.
- Backend base URL configured.
- Authentication works.
- Student functionality works.
- Librarian functionality works.
- Physical device or approved demo environment
  is available.

Current status: PENDING

## 10. ReactJS Startup Procedure

The final startup commands must be documented
by the responsible ReactJS developer.

Required verification:

- Dependencies installed.
- Application starts successfully.
- Backend base URL configured.
- CORS configuration works.
- Authentication works.
- Student functionality works.
- Librarian functionality works.
- Browser demonstration is ready.

Current status: PENDING

## 11. Student Demonstration Workflow

### Step 1 - Student Login

Demonstrate:

- Valid student credentials.
- Successful authentication.
- Student dashboard navigation.

Expected result:

The authenticated student receives access
to permitted student functionality.

### Step 2 - Digital Library

Demonstrate:

- Available academic publications.
- Verified publication information.
- Associated authors and metadata.

Expected result:

Academic records are retrieved from
the common backend.

### Step 3 - Publication Search

Demonstrate:

- Exact publication title search.
- Author-based search.
- Department selection.
- Dependent area selection.
- Publication year filtering.

Expected result:

Relevant publications are displayed
according to the selected criteria.

### Step 4 - Publication Details

Demonstrate:

- Verified article title.
- Original author sequence.
- Publication year.
- Parent magazine information.
- Verified page information.
- Citation count.

Expected result:

Publication details match verified
academic database records.

### Step 5 - Integrated PDF Reader

Open the original magazine PDF.

Expected result:

The reader automatically navigates to
the verified physical starting page
of the selected article.

Explain the difference between printed
publication pages and physical PDF pages.

### Step 6 - APA 7 Formatting

Demonstrate:

- Formatted APA 7 reference.
- Parenthetical in-text citation.
- Narrative in-text citation.
- Copy citation functionality.

Expected result:

Citation formatting uses verified
bibliographic metadata and author order.

### Step 7 - Clickable Citation Count

Select the article citation count.

Expected result:

The application displays distinct
verified articles citing the selected
publication.

Open a citing article and its publication
details or original PDF where available.

### Step 8 - Related Publications

Demonstrate:

- Meaningfully related publications.
- Citation-based sorting of relevant results.

Expected result:

Related results satisfy relevance criteria
before being ranked by citation count.

### Step 9 - Authors and Analytics

Demonstrate where implemented and verified:

- Author exploration.
- Author profile.
- Most cited authors.
- Most cited publications.
- Citation analytics.

All displayed statistics must originate
from verified internal database records.

## 12. Librarian Demonstration Workflow

### Step 1 - Librarian Login

Authenticate using an authorized librarian account.

Expected result:

The librarian receives access to permitted
library management functionality.

### Step 2 - Librarian Dashboard

Demonstrate available library management
and reference processing options.

### Step 3 - Upload Academic PDF

Select a verified academic PDF.

Demonstrate document type selection
and upload validation.

### Step 4 - Parsing

Start the Python parsing workflow
through the common backend.

Demonstrate the actual processing state.

Do not display fabricated progress percentages.

### Step 5 - Extraction Results

Display extracted information:

- Magazine metadata.
- Article titles.
- Article authors.
- Page ranges.
- Bibliographic references.

Explain that extracted data requires
validation before verified persistence.

### Step 6 - Reference Matching

Demonstrate candidate publication matching.

Explain how verified titles, authors,
publication years and DOI values can
support matching.

Author-name similarity alone is not
sufficient for confirmed article matching.

### Step 7 - Librarian Review

Demonstrate:

- Review extracted information.
- Correct inaccurate information.
- Confirm a valid candidate.
- Reject an incorrect candidate.
- Preserve unresolved references.

### Step 8 - Verified Database Persistence

Save approved academic records.

Expected result:

Verified records are persisted through
the backend into SQL Server.

### Step 9 - Citation Count Verification

Demonstrate the effect of a newly
confirmed citation relationship.

Expected result:

The appropriate article citation count
is updated according to verified
database relationships.

### Step 10 - Cross-Platform Verification

Retrieve the updated publication
through another frontend application.

Expected result:

All frontend applications display
consistent academic information.

## 13. Demonstration Dataset Preparation

Prepare four to five real academic magazines
provided for the project.

The dataset should include:

- Verified magazine metadata.
- Verified article titles.
- Complete author lists.
- Original author sequence.
- Printed page ranges.
- Physical PDF page ranges.
- Verified bibliographic references.
- Verified citation relationships.

Select demonstration examples that clearly
show the implemented system capabilities.

Where available, include:

- An article with multiple authors.
- An article with different printed and
  physical PDF page numbers.
- An article with verified citing articles.
- A reference with a valid internal match.
- An unresolved reference requiring review.
- Publications with verified related topics.

Do not invent academic records or
citation relationships for demonstration.

Use a controlled test dataset or
restorable demonstration database for
operations that modify records.

## 14. Parser Demonstration and Accuracy

Explain the existing parser as a
rule-based PDF extraction system.

The parser uses:

- Python.
- PyMuPDF.
- Regular expressions.
- Text normalization.
- Document layout analysis.
- Font and text positioning information.

Explain the difference between:

- Successful PDF processing.
- Correct article detection.
- Correct author extraction.
- Correct reference extraction.
- Complete bibliographic accuracy.

Prepare a comparison between manually
verified data and parser-generated output.

Report precision, recall, F1 score and
field-level accuracy only when supported
by documented evaluation results.

Do not claim complete accuracy across
all academic magazines without evidence.

## 15. Individual Pitching Strategy

Planned duration:

Approximately two minutes per member.

Suggested time allocation:

| Section | Duration |
|---|---|
| Introduction | 15 seconds |
| Technology and architecture | 20 seconds |
| Functional demonstration | 50 seconds |
| Individual contribution | 25 seconds |
| Conclusion | 10 seconds |
| Total | 120 seconds |

The exact allocation should be adjusted
according to committee instructions.

Final pitching scripts must be prepared
after implementation and testing.

## 16. Umer Pitching Outline

Explain:

- The Flutter application.
- Feature-based MVVM architecture.
- Provider state management.
- Common backend communication.
- Verified academic publication discovery.
- Integrated PDF navigation.
- APA 7 formatting.
- Reference matching and citation management.

Demonstrate selected working features.

Explain personal technical contributions
without claiming unfinished functionality.

Final script status: PENDING

## 17. Hashir Pitching Outline

Explain:

- React Native application.
- Mobile interface implementation.
- Navigation and state management.
- Common backend API communication.
- Student and librarian workflows.
- Cross-platform data consistency.

Demonstrate selected working features.

Explain personal implementation decisions.

Final script status: PENDING

## 18. Itrat Pitching Outline

Explain:

- ReactJS web application.
- Web interface implementation.
- Component organization.
- State management and navigation.
- Common backend integration.
- Student and librarian workflows.
- Cross-platform data consistency.

Demonstrate selected working features.

Explain personal implementation decisions.

Final script status: PENDING

## 19. Expected Committee Questions

### System Architecture

- What problem does the project solve?
- Why are there three frontend applications?
- Why is there one common backend?
- How do the frontends communicate with the API?
- How is cross-platform consistency maintained?

### Flutter

- Why was Flutter selected?
- What is MVVM?
- Why use feature-based architecture?
- Why use Provider?
- What is ChangeNotifier?
- How is application state maintained?
- How are API errors handled?
- How are protected routes implemented?

### Backend

- Why use ASP.NET Core Web API?
- What is a REST API?
- What is a controller?
- What is a service?
- What is a DTO?
- What is Entity Framework Core?
- How does the backend execute Python?
- How are API requests validated?

### Database

- Why use SQL Server?
- What is a primary key?
- What is a foreign key?
- What is a many-to-many relationship?
- How are articles associated with authors?
- How is author order preserved?
- How are duplicate citations prevented?
- How do citation count triggers work?
- What is the purpose of a transaction?
- What is a database migration?

### Parser

- How does the Python parser work?
- Why use PyMuPDF?
- How are article boundaries detected?
- How are authors extracted?
- How are references identified?
- How are multiple layouts handled?
- How is extraction accuracy measured?
- What happens when extraction is incorrect?
- What are the current parser limitations?

### Search and Filtering

- How does exact publication search work?
- How are related publications identified?
- How does department and area filtering work?
- Why is relevance checked before citation sorting?
- How are most cited publications determined?

### PDF and APA 7

- How is the original PDF stored?
- How does automatic page navigation work?
- What is the difference between printed
  and physical PDF pages?
- How is APA 7 formatting generated?
- Why is author sequence important?
- How are missing bibliographic fields handled?

### Reference Matching and Citations

- What is a bibliographic reference?
- What is an article citation relationship?
- How are candidate matches identified?
- Why is author-name matching insufficient?
- What happens to unmatched references?
- How are incorrect matches rejected?
- How are citation counts calculated?
- How is the author citation metric defined?

### Security

- How are passwords stored?
- What is JWT authentication?
- What is role-based authorization?
- How are librarian operations protected?
- Why is frontend route protection insufficient?

### Testing and Development

- How was the application tested?
- How was parser accuracy evaluated?
- How was the database verified?
- What are the current system limitations?
- What was each member's contribution?
- How will future requirements be accommodated?

Detailed answers must be prepared according
to the final verified implementation.

## 20. Demonstration Backup Plan

Prepare:

- Latest verified backend source code.
- Latest verified frontend source code.
- Tested Flutter APK.
- React Native demonstration build.
- ReactJS demonstration environment.
- Verified SQL Server database backup.
- Original academic PDFs.
- Verified academic dataset.
- Required dependency information.
- Startup instructions.
- Relevant technical documentation.
- Emergency demonstration recording.

The emergency recording is a contingency
resource, not a substitute for the required
working demonstration.

Maintain an independent backup where possible.

## 21. Emergency Recovery Scenarios

### Backend Startup Failure

- Inspect terminal error messages.
- Verify project dependencies.
- Verify configuration.
- Verify database connectivity.
- Restart the backend if appropriate.

### Database Connection Failure

- Verify SQL Server service.
- Verify database availability.
- Verify the connection string.
- Use the tested recovery procedure if needed.

### Mobile Network Failure

- Verify the backend is running.
- Verify the configured backend address.
- Verify local network connectivity.
- Verify firewall and development settings.
- Use a previously tested fallback environment.

### PDF Access Failure

- Verify the original PDF exists.
- Verify its database association.
- Verify backend access permissions.
- Verify the PDF endpoint.

### Parser Failure

- Inspect the actual parser error.
- Verify Python dependencies.
- Verify PDF compatibility.
- Use a previously tested sample if appropriate.
- Explain the observed limitation accurately.

Do not present cached or preprocessed results
as newly generated live results.

## 22. Final Preparation Schedule

### 8 December 2026

- Target completion of core implementation.
- Complete integration.
- Resolve critical defects.
- Freeze unnecessary feature additions.

### 9 December 2026

- Execute detailed functional tests.
- Verify backend and database behavior.
- Verify parser accuracy.
- Verify all three frontend applications.

### 10 December 2026

- Understand important source files.
- Prepare architecture explanations.
- Prepare database explanations.
- Prepare parser explanations.
- Practice technical questions.

### 11 December 2026

- Conduct complete mock demonstration.
- Practice timed individual pitches.
- Conduct cross-question sessions.
- Execute final regression tests.
- Prepare and verify backups.

### 12 December 2026

- Verify demonstration environment.
- Start required services.
- Verify application connectivity.
- Verify demonstration accounts.
- Conduct working demonstration.
- Deliver individual pitches.

## 23. Final Readiness Checklist

### Backend

- [ ] Backend builds successfully.
- [ ] Backend starts successfully.
- [ ] Required APIs are operational.
- [ ] Authentication is verified.
- [ ] Role authorization is verified.
- [ ] Error handling is verified.

### Database

- [ ] Schema improvements are complete.
- [ ] EF Core models are synchronized.
- [ ] Verified academic data is available.
- [ ] Citation relationships are verified.
- [ ] Citation count integrity is tested.
- [ ] Latest backup is verified.
- [ ] Recovery procedure is tested.

### Flutter

- [ ] Application builds successfully.
- [ ] Physical Android execution is verified.
- [ ] Student workflow is verified.
- [ ] Librarian workflow is verified.
- [ ] Backend integration is verified.
- [ ] Demonstration APK is prepared.

### React Native

- [ ] Application builds successfully.
- [ ] Student workflow is verified.
- [ ] Librarian workflow is verified.
- [ ] Backend integration is verified.
- [ ] Demonstration environment is ready.

### ReactJS

- [ ] Application starts successfully.
- [ ] Student workflow is verified.
- [ ] Librarian workflow is verified.
- [ ] Backend integration is verified.
- [ ] Demonstration environment is ready.

### Academic Functionality

- [ ] Exact publication search works.
- [ ] Department and area filters work.
- [ ] Related publications are meaningful.
- [ ] Original PDFs are accessible.
- [ ] Automatic article navigation works.
- [ ] APA 7 references are accurate.
- [ ] In-text citations are accurate.
- [ ] Clickable citation counts work.
- [ ] Citing articles are verified.
- [ ] Author and publication rankings are verified.

### Parser and Librarian

- [ ] PDF upload works.
- [ ] Parsing workflow works.
- [ ] Extraction results are reviewable.
- [ ] Parser accuracy evaluation is documented.
- [ ] Reference matching works.
- [ ] Incorrect matches can be rejected.
- [ ] Unmatched references are preserved.
- [ ] Verified database persistence works.

### Team Preparation

- [ ] All members understand system architecture.
- [ ] All members understand their own code.
- [ ] Individual pitching scripts are prepared.
- [ ] Technical questions are practiced.
- [ ] Mock demonstration is completed.
- [ ] Cross-platform consistency is verified.
- [ ] Final backups are available.

## 24. Demonstration Conduct

During the demonstration:

- Explain implemented functionality clearly.
- Use verified academic information.
- Demonstrate actual application behavior.
- Answer questions according to the implementation.
- Acknowledge genuine technical limitations.
- Avoid unsupported accuracy claims.
- Avoid presenting planned features as completed.
- Explain individual contributions accurately.

If a feature is incomplete, explain its
current status and remaining implementation.

## 25. Current Demonstration Readiness

Status: NOT READY

The original backend and development
environment have been verified.

The complete academic digital library
requires further implementation,
integration and functional testing.

This guide will be updated as the
project progresses toward the
12 December 2026 demonstration.