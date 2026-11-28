# BIIT Digital Library - Database Documentation

## 1. Document Status

Date: 28 November 2026

This document records the inspected database baseline,
existing relationships, identified limitations and
proposed database improvements.

Proposed improvements have not yet been implemented.

## 2. Database Environment

Database Engine: Microsoft SQL Server
Database Name: BIITDigitalLibraryDB
Database Access: Entity Framework Core 8
Backend Framework: ASP.NET Core Web API (.NET 8)

All frontend applications must communicate with
SQL Server through the common backend API.

Direct frontend database access is prohibited.

## 3. Existing Database Tables

The database contains nine application tables
and one Entity Framework migration history table.

Application tables:

1. Users
2. Magazine
3. Article
4. ArticlePageRange
5. Author
6. AuthorArticle
7. ArticleReference
8. ArticleCitation
9. MissedReferences

System table:

- __EFMigrationsHistory

## 4. Existing Table Structures

### 4.1 Users

Purpose:
Store application user accounts.

Columns:

| Column | Data Type | Constraint |
|---|---|---|
| UserID | INT | Primary Key |
| FullName | NVARCHAR(150) | Required |
| Email | NVARCHAR(150) | Required, Unique |
| PasswordHash | NVARCHAR(255) | Required |
| Role | NVARCHAR(20) | Required |

Supported application roles:

- Student
- Librarian

Secure password hashing and role authorization
must be implemented in the backend.

The existence of PasswordHash does not establish
that secure authentication is already implemented.

### 4.2 Magazine

Purpose:
Store parent academic publication issue information.

| Column | Data Type | Constraint |
|---|---|---|
| mid | INT | Primary Key |
| Name | NVARCHAR(255) | Required |
| Volume | INT | Nullable |
| Issue | INT | Nullable |
| Editor | NVARCHAR(150) | Nullable |
| Publisher | NVARCHAR(150) | Nullable |
| Year | INT | Nullable |
| PdfFilePath | NVARCHAR(500) | Nullable |

One magazine may contain multiple articles.

### 4.3 Article

Purpose:
Store individual academic articles.

| Column | Data Type | Constraint |
|---|---|---|
| arid | INT | Primary Key |
| mid | INT | Foreign Key |
| Title | NVARCHAR(500) | Required |
| Topic | NVARCHAR(150) | Nullable |
| CitationCount | INT | Default 0 |

Foreign Key:

- mid references Magazine.mid

Article metadata must remain associated with
its original parent publication.

### 4.4 ArticlePageRange

Purpose:
Store article page range information.

| Column | Data Type | Constraint |
|---|---|---|
| pageRangeId | INT | Primary Key |
| arid | INT | Foreign Key, Unique |
| pgStart | INT | Required |
| pgEnd | INT | Required |

Foreign Key:

- arid references Article.arid

The unique article identifier establishes a
maximum of one page range record per article.

The current schema does not separately represent
printed and physical PDF page numbers.

### 4.5 Author

Purpose:
Store academic author information.

| Column | Data Type | Constraint |
|---|---|---|
| Aid | INT | Primary Key |
| Name | NVARCHAR(150) | Required |
| NormalizedName | NVARCHAR(150) | Nullable |
| CitationCount | INT | Default 0 |

NormalizedName supports author lookup and matching.

Identical or similar names do not necessarily
represent the same academic author.

### 4.6 AuthorArticle

Purpose:
Represent article authorship relationships.

| Column | Data Type | Constraint |
|---|---|---|
| id | INT | Primary Key |
| aid | INT | Foreign Key |
| arid | INT | Foreign Key |

Foreign Keys:

- aid references Author.Aid
- arid references Article.arid

Unique combination:

- aid and arid

This table establishes a many-to-many relationship
between authors and articles.

The current schema does not preserve author order.

### 4.7 ArticleReference

Purpose:
Associate a source article with a referenced author.

| Column | Data Type | Constraint |
|---|---|---|
| id | INT | Primary Key |
| aid | INT | Foreign Key |
| arid | INT | Foreign Key |

Foreign Keys:

- aid references Author.Aid
- arid references Article.arid

Unique combination:

- aid and arid

This table represents author-level reference
relationships rather than complete bibliographic
reference records.

Multiple references to different works by the
same author within one source article are represented
by a single author-article relationship.

### 4.8 ArticleCitation

Purpose:
Represent article-to-article citation relationships.

| Column | Data Type | Constraint |
|---|---|---|
| ArticleCitationID | INT | Primary Key |
| CitingArticleID | INT | Foreign Key |
| CitedArticleID | INT | Foreign Key |

Foreign Keys:

- CitingArticleID references Article.arid
- CitedArticleID references Article.arid

Unique combination:

- CitingArticleID and CitedArticleID

CitingArticleID identifies the source article.

CitedArticleID identifies the article being cited.

The unique pair prevents duplicate citation
relationships between the same two articles.

### 4.9 MissedReferences

Purpose:
Store unresolved reference information.

| Column | Data Type | Constraint |
|---|---|---|
| missedId | INT | Primary Key |
| arid | INT | Foreign Key |
| ReferredAuthorName | NVARCHAR(150) | Required |
| NormalizedAuthorName | NVARCHAR(150) | Nullable |
| Title | NVARCHAR(500) | Nullable |
| Year | INT | Nullable |
| PFrom | INT | Nullable |
| PTo | INT | Nullable |

Foreign Key:

- arid references Article.arid

Unresolved references require further verification
before reliable citation relationships are created.

## 5. Existing Database Relationships

Magazine to Article:

- One-to-many relationship.

Article to ArticlePageRange:

- One-to-zero-or-one relationship.

Author to Article:

- Many-to-many through AuthorArticle.

Referenced Author to Source Article:

- Many-to-many through ArticleReference.

Article to Article:

- Citation relationships through ArticleCitation.

Article to MissedReferences:

- One-to-many relationship.

Users currently have no mapped relationships
with other application tables.

## 6. Conceptual Relationship Diagram

    Magazine
        |
        | 1:N
        |
      Article -------- ArticlePageRange
        |
        +------------- AuthorArticle ----- Author
        |
        +------------- ArticleReference -- Author
        |
        +------------- MissedReferences
        |
        +------------- ArticleCitation
                           |
                           +-------------- Article

This is a simplified conceptual representation.
ArticleCitation contains two foreign keys to Article.

## 7. Existing Database Constraints

Verified structural audit:

- 9 application primary keys.
- 9 foreign keys.
- 5 unique constraints.
- 19 indexes including the migration history table.
- All application primary keys use identity columns.
- Foreign keys are enabled and trusted.
- Existing foreign keys use NO_ACTION behavior.

Existing unique constraints:

- UQ_Users_Email
- UQ_ArticlePageRange_arid
- UQ_AuthorArticle_Author_Article
- UQ_ArticleReference_Author_Article
- UQ_ArticleCitation_Pair

These constraints must be preserved or deliberately
updated through an approved schema change.

## 8. Existing Database Indexes

Additional non-unique indexes:

- IX_Article_mid
- IX_ArticleReference_arid
- IX_Author_NormalizedName
- IX_MissedReferences_NormalizedAuthorName

Future indexes must be introduced according to
actual query requirements and performance testing.

Potential candidates include:

- Incoming article citation lookup.
- Article authorship lookup.
- Publication search and filtering.
- Citation-based ranking.

Avoid unnecessary indexing before query patterns
and performance requirements are established.

## 9. Existing Database Triggers

### 9.1 Article Citation Count Trigger

Trigger:

TR_ArticleCitation_UpdateArticleCount

Table:

ArticleCitation

Events:

- AFTER INSERT
- AFTER DELETE

Purpose:

Recalculate the CitationCount of affected cited
articles using existing ArticleCitation records.

The unique citation pair means the count represents
distinct citing articles.

The trigger uses inserted and deleted records
to identify affected articles.

Current limitations:

- UPDATE events are not handled.
- Functional behavior has not yet been tested.
- Citation matching accuracy depends on the records
  inserted by the application.

### 9.2 Author Citation Count Trigger

Trigger:

TR_ArticleReference_UpdateAuthorCount

Table:

ArticleReference

Events:

- AFTER INSERT
- AFTER DELETE

Purpose:

Recalculate the CitationCount of affected authors
using existing ArticleReference records.

The current count represents distinct source
articles referencing an author.

It does not necessarily represent the total number
of citations received by all of that author's works.

Current limitations:

- UPDATE events are not handled.
- Functional behavior has not yet been tested.
- The final author citation metric requires approval.

## 10. Existing Stored Procedure

Procedure:

dbo.usp_ReconcileMissedReferencesForAuthor

Parameter:

@aid INT

Purpose:

Reconcile unresolved references when an author
record is available.

Existing workflow:

1. Retrieve the selected author's information.
2. Normalize the author's name.
3. Find matching unresolved author names.
4. Insert missing ArticleReference relationships.
5. Delete matching MissedReferences records.
6. Commit the transaction.

Existing safeguards:

- Author identifier validation.
- Duplicate relationship checking.
- Transaction management.
- Error handling and rollback.

Identified limitations:

- Matching relies on normalized author names.
- Different authors may have identical names.
- Publication title and year are not used.
- ArticleCitation relationships are not created.
- Unresolved bibliographic metadata may be lost
  when matching records are deleted.
- Librarian confirmation is not implemented.
- Review history is not preserved.

The procedure must be reviewed and improved
before use in the final reference matching workflow.

## 11. Current Database Record Status

Verified on 28 November 2026:

| Table | Records |
|---|---|
| Users | 0 |
| Magazine | 0 |
| Article | 0 |
| ArticlePageRange | 0 |
| Author | 0 |
| AuthorArticle | 0 |
| ArticleReference | 0 |
| ArticleCitation | 0 |
| MissedReferences | 0 |
| __EFMigrationsHistory | 1 |

The existing database schema is available,
but academic and user records have not been seeded.

## 12. Entity Framework Migration Status

Existing migration:

20261122010117_InitialCreate

Entity Framework version:

8.0.34

Identified issues:

- Initial migration Up method is empty.
- Initial migration Down method is empty.
- Migration designer contains no application entities.
- Model snapshot contains no application entities.
- Existing SQL Server schema contains nine
  application tables.

The migration history record exists in SQL Server.

The current migration snapshot is inconsistent
with the existing application database schema.

Generating and applying migrations without
reconciliation may attempt to recreate tables
that already exist.

Do not execute Update-Database or apply new
migrations until a safe migration strategy
has been approved.

## 13. Proposed Database Improvements

### 13.1 Author Sequence

Preserve the original author order of every article.

Proposed field:

- AuthorOrder in AuthorArticle.

Author order must originate from verified academic
publication information.

Do not assign arbitrary author order.

### 13.2 Printed and Physical Page Numbers

Maintain separate values for:

- Printed publication starting page.
- Printed publication ending page.
- Physical PDF starting page.
- Physical PDF ending page.

Proposed additional fields:

- PdfPageStart
- PdfPageEnd

The final meaning and nullability of existing
pgStart and pgEnd must be explicitly established.

Example from the inspected magazine:

- Printed starting page: 6259
- Printed ending page: 6271
- Physical PDF starting page: 1
- Physical PDF ending page: 13

Physical page numbers support PDF navigation.

Printed page numbers support bibliographic
reference formatting.

### 13.3 Department and Area Classification

Support department-based and area-based filtering.

Potential database entities:

- Department
- Area

The final relationships and classification structure
must be based on verified project data.

Area options must depend on the selected department.

Do not invent academic classifications.

### 13.4 Complete Bibliographic References

Preserve complete extracted reference information.

Proposed reference attributes:

- ReferenceId
- SourceArticleId
- ReferenceNumber
- RawReference
- Title
- Year
- PublicationName
- Volume
- Issue
- PageStart
- PageEnd
- DOI
- MatchedArticleId
- ReviewStatus

Referenced author names and their original sequence
must also be preserved where available.

The final table design and field names require
approval before implementation.

### 13.5 Reference Review Status

Proposed review states:

- Pending
- Confirmed
- Rejected
- Unmatched

Uncertain references must remain available
for librarian verification.

Confirmed matches must preserve sufficient
bibliographic information for future review.

### 13.6 Permanent PDF Storage

Maintain a reliable association between original
magazine PDFs and database publication records.

PDF access must be managed through the backend.

Frontend applications must not depend on local
Windows filesystem paths.

### 13.7 Citation Count Integrity

Review and test existing citation count triggers.

Required test scenarios:

- Single citation insertion.
- Multiple citation insertion.
- Citation deletion.
- Multiple citation deletion.
- Duplicate citation prevention.
- Citation relationship modification.
- Invalid foreign key rejection.
- Transaction rollback.

Citation counts must be calculated from verified
internal database relationships.

## 14. Verified Academic Data Seeding

The initial dataset should contain four to five
real academic magazines provided for the project.

Manually verified data should include:

- Magazine metadata.
- Article titles.
- Original author names and order.
- Printed publication page ranges.
- Physical PDF page ranges.
- Bibliographic references.
- Verified citation relationships.

Manual ground truth must remain distinguishable
from unverified parser output.

Do not invent authors, article titles, publication
years, DOI values or citation counts.

## 15. Database Security Requirements

- Secure password hashing.
- Unique user email validation.
- Backend-enforced role authorization.
- Student-only public registration.
- Authorized librarian account creation.
- Parameterized database operations.
- Input validation.
- Transactional data persistence.
- Duplicate prevention.
- Restricted access to database configuration.
- No direct frontend database connections.

These are target security requirements.

## 16. Database Backup Status

Original database backup created on:

28 November 2026

Backup type:

Full, copy-only backup.

Backup filename:

BIITDigitalLibraryDB_Original_2026-11-28.bak

Verification:

RESTORE VERIFYONLY
FROM DISK = N'G:\FYP_Backups\Database\BIITDigitalLibraryDB_Original_2026-11-28.bak'
WITH CHECKSUM;

Verified result:

The backup set on file 1 is valid.

The backup file is stored locally outside
the GitHub repository.

Actual database restoration has not yet been tested.

An independent external backup is recommended.

## 17. Safe Database Modification Workflow

Before every significant schema modification:

1. Understand the approved requirement.
2. Inspect affected tables and relationships.
3. Review constraints, triggers and procedures.
4. Verify that a current backup exists.
5. Prepare the proposed schema changes.
6. Obtain explicit approval.
7. Apply changes using a controlled strategy.
8. Synchronize Entity Framework models.
9. Verify database integrity.
10. Perform relevant functional testing.
11. Update database and API documentation.
12. Commit approved source and SQL script changes.

Database backups and original academic PDFs
must not be committed to GitHub.

## 18. Current Database Development Status

Completed:

- Database connectivity verification.
- Existing table inspection.
- Column and data type inspection.
- Primary and foreign key inspection.
- Unique constraint inspection.
- Index inspection.
- Identity column inspection.
- Trigger inspection.
- Stored procedure inspection.
- Migration history inspection.
- Database backup and backup verification.

Pending:

- Safe migration synchronization.
- Approved schema improvements.
- Verified academic data seeding.
- Authentication data operations.
- Reference matching implementation.
- Citation integrity testing.
- Database integration testing.
- Database restoration testing.

No schema modification has been performed
during the baseline inspection phase.