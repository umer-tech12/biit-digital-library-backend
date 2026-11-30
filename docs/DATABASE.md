# BIIT Digital Library - Database Documentation

## 1. Document Status

Last updated: 28 November 2026

This document records the original database baseline,
existing relationships, verified schema synchronization,
database testing results, identified limitations and
proposed database improvements.

The baseline migration has been successfully applied,
rolled back and reapplied on an isolated test database.

The original database remains unchanged.

Further functional schema improvements and academic
data seeding have not yet been implemented.

## 2. Database Environment

Database Engine: Microsoft SQL Server

Original Database: BIITDigitalLibraryDB

Test Database: BIITDigitalLibraryDB_Test

Database Access: Entity Framework Core 8.0.34

Backend Framework: ASP.NET Core Web API (.NET 8)

Both databases are hosted on the same local SQL Server
instance and use separate physical database files.

The test database was restored from a verified backup
of the original database.

All baseline migration operations and functional
database tests were performed on the test database.

The test database must be explicitly verified before
executing migration or database modification commands.

A session-specific environment variable is used to
override the default connection string during testing.

Database update commands must explicitly specify
the intended test database connection.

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

- \_\_EFMigrationsHistory

## 4. Existing Table Structures

### 4.1 Users

Purpose:
Store application user accounts.

Columns:

| Column       | Data Type     | Constraint       |
| ------------ | ------------- | ---------------- |
| UserID       | INT           | Primary Key      |
| FullName     | NVARCHAR(150) | Required         |
| Email        | NVARCHAR(150) | Required, Unique |
| PasswordHash | NVARCHAR(255) | Required         |
| Role         | NVARCHAR(20)  | Required         |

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

| Column      | Data Type     | Constraint  |
| ----------- | ------------- | ----------- |
| mid         | INT           | Primary Key |
| Name        | NVARCHAR(255) | Required    |
| Volume      | INT           | Nullable    |
| Issue       | INT           | Nullable    |
| Editor      | NVARCHAR(150) | Nullable    |
| Publisher   | NVARCHAR(150) | Nullable    |
| Year        | INT           | Nullable    |
| PdfFilePath | NVARCHAR(500) | Nullable    |

One magazine may contain multiple articles.

### 4.3 Article

Purpose:
Store individual academic articles.

| Column        | Data Type     | Constraint  |
| ------------- | ------------- | ----------- |
| arid          | INT           | Primary Key |
| mid           | INT           | Foreign Key |
| Title         | NVARCHAR(500) | Required    |
| Topic         | NVARCHAR(150) | Nullable    |
| CitationCount | INT           | Default 0   |

Foreign Key:

- mid references Magazine.mid

Article metadata must remain associated with
its original parent publication.

### 4.4 ArticlePageRange

Purpose:
Store article page range information.

| Column      | Data Type | Constraint          |
| ----------- | --------- | ------------------- |
| pageRangeId | INT       | Primary Key         |
| arid        | INT       | Foreign Key, Unique |
| pgStart     | INT       | Required            |
| pgEnd       | INT       | Required            |

Foreign Key:

- arid references Article.arid

The unique article identifier establishes a
maximum of one page range record per article.

The current schema does not separately represent
printed and physical PDF page numbers.

### 4.5 Author

Purpose:
Store academic author information.

| Column         | Data Type     | Constraint  |
| -------------- | ------------- | ----------- |
| Aid            | INT           | Primary Key |
| Name           | NVARCHAR(150) | Required    |
| NormalizedName | NVARCHAR(150) | Nullable    |
| CitationCount  | INT           | Default 0   |

NormalizedName supports author lookup and matching.

Identical or similar names do not necessarily
represent the same academic author.

### 4.6 AuthorArticle

Purpose:
Represent article authorship relationships.

| Column | Data Type | Constraint  |
| ------ | --------- | ----------- |
| id     | INT       | Primary Key |
| aid    | INT       | Foreign Key |
| arid   | INT       | Foreign Key |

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

| Column | Data Type | Constraint  |
| ------ | --------- | ----------- |
| id     | INT       | Primary Key |
| aid    | INT       | Foreign Key |
| arid   | INT       | Foreign Key |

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

| Column            | Data Type | Constraint  |
| ----------------- | --------- | ----------- |
| ArticleCitationID | INT       | Primary Key |
| CitingArticleID   | INT       | Foreign Key |
| CitedArticleID    | INT       | Foreign Key |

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

| Column               | Data Type     | Constraint  |
| -------------------- | ------------- | ----------- |
| missedId             | INT           | Primary Key |
| arid                 | INT           | Foreign Key |
| ReferredAuthorName   | NVARCHAR(150) | Required    |
| NormalizedAuthorName | NVARCHAR(150) | Nullable    |
| Title                | NVARCHAR(500) | Nullable    |
| Year                 | INT           | Nullable    |
| PFrom                | INT           | Nullable    |
| PTo                  | INT           | Nullable    |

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

## 7. Database Constraints

### 7.1 Original Database Baseline

Verified structural audit:

- 9 application primary keys.
- 9 foreign keys.
- 5 unique constraints.
- 19 indexes including the migration history table.
- All application primary keys use identity columns.
- Foreign keys are enabled and trusted.
- Existing foreign keys use NO_ACTION behavior.

Original unique constraints:

- UQ_Users_Email
- UQ_ArticlePageRange_arid
- UQ_AuthorArticle_Author_Article
- UQ_ArticleReference_Author_Article
- UQ_ArticleCitation_Pair

### 7.2 Test Database After Baseline Synchronization

The approved baseline migration converted the five
original unique constraints into equivalent unique
indexes with the same names and indexed columns.

| Unique Index                       | Indexed Columns                 |
| ---------------------------------- | ------------------------------- |
| UQ_Users_Email                     | Email                           |
| UQ_ArticlePageRange_arid           | arid                            |
| UQ_AuthorArticle_Author_Article    | aid, arid                       |
| UQ_ArticleReference_Author_Article | aid, arid                       |
| UQ_ArticleCitation_Pair            | CitingArticleID, CitedArticleID |

This change aligns the existing database uniqueness
mechanism with Entity Framework Core model mappings.

Uniqueness enforcement was verified through five
duplicate insertion tests.

All five tests passed with SQL Server error 2601.

The original nine application primary keys and nine
foreign keys remain unchanged.

All foreign keys remain enabled and trusted.

The original database retains its five unique
constraints because the baseline migration has
not been applied to it.

## 8. Database Indexes

### 8.1 Original Non-Unique Indexes

- IX_Article_mid
- IX_ArticleReference_arid
- IX_Author_NormalizedName
- IX_MissedReferences_NormalizedAuthorName

### 8.2 Additional Test Database Indexes

The baseline synchronization migration introduced:

| Index                             | Table            | Column         |
| --------------------------------- | ---------------- | -------------- |
| IX_ArticleCitation_CitedArticleID | ArticleCitation  | CitedArticleID |
| IX_AuthorArticle_arid             | AuthorArticle    | arid           |
| IX_MissedReferences_arid          | MissedReferences | arid           |

These indexes align the database with the foreign key
index conventions represented in the EF Core model.

They also support incoming citation lookups, article
authorship lookups and missed reference retrieval.

### 8.3 Verified Index Counts

| Index Category                            | Original Database | Test Database |
| ----------------------------------------- | ----------------: | ------------: |
| Application clustered primary key indexes |                 9 |             9 |
| Unique constraint indexes                 |                 5 |             0 |
| Standalone unique indexes                 |                 0 |             5 |
| Non-unique nonclustered indexes           |                 4 |             7 |
| Total application indexes                 |                18 |            21 |
| Migration history primary key index       |                 1 |             1 |
| Total indexes                             |                19 |            22 |

All inspected application indexes are enabled.

The baseline migration was successfully rolled back
and reapplied, restoring the expected index structures
at each stage.

Future indexes must be introduced according to actual
query requirements and performance testing.

Potential future candidates include publication
search, academic classification filtering and
citation-based ranking.

Avoid unnecessary indexing before query patterns
and performance requirements are established.

No performance benchmark has yet been conducted
on populated academic datasets.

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

Verified on 28 November 2026 after baseline migration
reapplication and functional database testing:

| Table                   | Original Database | Test Database |
| ----------------------- | ----------------: | ------------: |
| Users                   |                 0 |             0 |
| Magazine                |                 0 |             0 |
| Article                 |                 0 |             0 |
| ArticlePageRange        |                 0 |             0 |
| Author                  |                 0 |             0 |
| AuthorArticle           |                 0 |             0 |
| ArticleReference        |                 0 |             0 |
| ArticleCitation         |                 0 |             0 |
| MissedReferences        |                 0 |             0 |
| \_\_EFMigrationsHistory |                 1 |             2 |

Both databases contain the existing nine application
tables and the Entity Framework migration history table.

Synthetic records were temporarily inserted into the
test database during functional testing.

All temporary application records were removed through
transaction rollback.

No verified academic or user records have been seeded.

SQL Server identity counters may advance even when
inserted records are rolled back. Identity counters
were not reset after testing.

Migration data preservation has not yet been verified
against populated academic datasets.

## 12. Entity Framework Migration Status

Entity Framework Core version: 8.0.34

### 12.1 Original Migration

Migration ID:

20261122010117_InitialCreate

Original limitations:

- Initial migration Up method is empty.
- Initial migration Down method is empty.
- Original migration designer contains no application entities.
- Original model snapshot contained no application entities.
- SQL Server already contained nine application tables.

This created an inconsistency between the existing
database schema and the Entity Framework migration model.

The original migration files and migration history
have been preserved.

### 12.2 Baseline Synchronization Migration

Migration ID:

20261128062520_SynchronizeExistingSchema

Development branch:

feature/database-improvements

The approved migration reconciles the existing database
schema with the current nine-entity EF Core model.

The generated migration initially attempted to create
existing application tables because the previous model
snapshot was empty.

The generated Up and Down methods were deliberately
replaced with controlled reconciliation operations.

The final migration Up method performs:

- Five DropUniqueConstraint operations.
- Five unique CreateIndex operations.
- Three additional non-unique CreateIndex operations.

The final migration Down method performs:

- Three DropIndex operations for additional indexes.
- Five DropIndex operations for standalone unique indexes.
- Five AddUniqueConstraint operations to restore the
  original unique constraints.

Neither method creates or drops application tables,
removes application columns or explicitly deletes
application records.

Existing Article and Author CitationCount defaults
were mapped in ApplicationDbContext using
HasDefaultValue(0).

The corresponding default constraints already existed
in SQL Server, so no database column modification
was required.

### 12.3 Migration Verification

The baseline migration was:

1. Generated without applying it to the database.
2. Reviewed against the existing SQL Server schema.
3. Modified to preserve existing application tables.
4. Reviewed through generated forward and rollback SQL.
5. Applied to the isolated test database.
6. Verified through structural and functional tests.
7. Rolled back to the original migration.
8. Verified against the original database structure.
9. Reapplied to the test database.
10. Verified through final integrity checks.

### 12.4 Current Migration History

| Migration                                | Original Database | Test Database |
| ---------------------------------------- | ----------------- | ------------- |
| 20261122010117_InitialCreate             | Applied           | Applied       |
| 20261128062520_SynchronizeExistingSchema | Not applied       | Applied       |

### 12.5 Final Entity Framework Verification

- DbContext: ApplicationDbContext.
- Provider: Microsoft.EntityFrameworkCore.SqlServer.
- Verified target: BIITDigitalLibraryDB_Test.
- Applied test database migrations: 2.
- Pending test database migrations: 0.
- Pending model changes: None.
- Final backend build: Successful.
- Final build duration: 4.1 seconds.

The current model and migration snapshot are synchronized.

The test database structure was separately verified
through SQL Server catalog inspection and functional
testing.

### 12.6 Fresh Database Initialization Limitation

The original InitialCreate migration is empty.

The synchronization migration assumes that the original
application tables and constraints already exist.

Consequently, the current migration chain cannot
independently initialize a completely empty database.

A reproducible original schema initialization script,
including required triggers and stored procedures,
must be prepared and practically verified.

Original database migration requires separate approval.

Future migrations must first be reviewed and tested
against an isolated database before being applied
to the original database.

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

## 16. Database Backup and Recovery Status

### 16.1 Original Database Backup

Backup date: 28 November 2026

Backup type: Full, copy-only backup with checksum.

Backup filename:

BIITDigitalLibraryDB_Original_2026-11-28.bak

Backup size: 4,968,448 bytes.

Local backup location:

G:\FYP_Backups\Database\BIITDigitalLibraryDB_Original_2026-11-28.bak

Verification command:

```sql
RESTORE VERIFYONLY
FROM DISK = N'G:\FYP_Backups\Database\BIITDigitalLibraryDB_Original_2026-11-28.bak'
WITH CHECKSUM;
```

Verified result:

The backup set on file 1 is valid.

### 16.2 Practical Database Restoration

The original backup was successfully restored into:

BIITDigitalLibraryDB_Test

Restoration date: 28 November 2026.

The restoration used separate physical data and log
files through the SQL Server MOVE option.

The original database was not overwritten.

Both databases were verified as ONLINE.

Restored database verification included:

- Application tables and column definitions.
- Primary keys and foreign keys.
- Unique constraints and indexes.
- Identity column configuration.
- Migration history.
- Trigger and stored procedure definitions.
- Application record counts.
- SQL Server DBCC CHECKDB.

The restored database successfully passed the
structural and integrity verification.

Actual backup recovery has therefore been demonstrated.

### 16.3 Migration Safety Backups

Pre-synchronization migration files and the original
ApplicationDbContext were backed up locally.

Forward and rollback SQL scripts were generated
and reviewed before migration application.

These files are stored in:

G:\FYP_Backups\Migration_Baseline_2026-11-28

### 16.4 Backup Limitations

Database backups are stored locally outside GitHub.

An independent external or approved private cloud
backup is still recommended.

The current local backup does not provide complete
protection against physical disk failure.

Database backups and original academic PDFs must
not be committed to GitHub.

## 17. Safe Database Modification Workflow

Before every significant schema modification:

1. Understand the approved requirement.
2. Inspect affected tables and relationships.
3. Review constraints, indexes, triggers and procedures.
4. Verify that a current recoverable backup exists.
5. Verify the active Git development branch.
6. Prepare the proposed schema and model changes.
7. Generate and inspect the migration.
8. Review forward and rollback SQL operations.
9. Obtain explicit approval.
10. Verify the isolated test database connection.
11. Apply the approved migration to the test database.
12. Verify schema and EF Core model consistency.
13. Perform structural and functional testing.
14. Test rollback and reapplication where appropriate.
15. Verify database integrity and temporary data cleanup.
16. Update relevant technical documentation.
17. Review and commit approved source changes.
18. Obtain separate approval before applying changes
    to the original database.

Never assume that a successful application build
proves database schema correctness.

Never assume that an empty database migration test
proves populated data preservation.

A session-specific connection string override is
a targeting safeguard, not a permission-level
security boundary.

Always verify the actual database name before
executing database modification commands.

Database backups and original academic PDFs must
not be committed to GitHub.

## 18. Current Database Development Status

Last updated: 28 November 2026

### 18.1 Completed

- Database connectivity verification.
- Existing table and column inspection.
- Primary and foreign key inspection.
- Unique constraint and index inspection.
- Identity column inspection.
- Trigger and stored procedure inspection.
- Original migration history inspection.
- Original database backup and checksum verification.
- Successful restoration into an isolated test database.
- Restored database structural verification.
- Dedicated database improvement Git branch.
- Safe test database connection configuration.
- EF Core model snapshot synchronization.
- Existing citation count default mappings.
- Five unique constraint conversions on the test database.
- Three additional foreign key indexes on the test database.
- Forward and rollback migration SQL review.
- Baseline migration application.
- Functional database testing.
- Migration rollback and structural verification.
- Baseline migration reapplication.
- Final SQL Server integrity verification.
- Final EF Core migration and model verification.
- Successful final backend build.

### 18.2 Verified Testing Results

| Testing Category                          | Result       |
| ----------------------------------------- | ------------ |
| Unique index enforcement                  | 5/5 passed   |
| Article citation trigger                  | 7/7 passed   |
| Author citation trigger                   | 7/7 passed   |
| Missed reference reconciliation procedure | 9/9 passed   |
| Total functional tests                    | 28/28 passed |
| Rollback structural checks                | 11/11 passed |
| Final structural checks                   | 13/13 passed |
| SQL Server DBCC CHECKDB                   | Successful   |
| Pending EF Core model changes             | None         |
| Temporary application records remaining   | 0            |

The baseline migration preserves the existing nine
application tables, 43 application columns, nine
primary keys, nine foreign keys, two citation count
default constraints, two triggers and one stored procedure.

The original database remains at its original migration.

### 18.3 Current Technical Limitations

- Baseline migration is verified only on the test database.
- Populated academic data migration testing is pending.
- Fresh database initialization is not yet supported
  by the current migration chain alone.
- Existing citation triggers handle INSERT and DELETE
  but not UPDATE operations.
- Concurrent database operations require further testing.
- Existing author reconciliation is name-based.
- Verified publication-level reference matching is
  not yet implemented.
- Index performance on populated academic datasets
  has not yet been measured.

### 18.4 Pending Development

- Final documentation review and Git commit.
- Feature branch synchronization with GitHub.
- Independent external backup.
- Reproducible original database initialization script.
- Fresh database initialization testing.
- Original database migration after separate approval.
- Populated data preservation testing.
- Author sequence implementation.
- Printed and physical page number separation.
- Department and area classification.
- Complete bibliographic reference storage.
- Reference review and confirmation workflow.
- Citation integrity improvements.
- Authentication data operations and security constraints.
- Verified academic data seeding.
- Database and API integration testing.

### 18.5 Completion Assessment

The baseline database synchronization and associated
practical testing have been successfully completed
on the isolated test database.

This establishes a verified foundation for subsequent
database schema improvements.

It does not represent completion of the full database
module or the overall FYP implementation.

All subsequent functionality must be implemented,
tested, documented and reviewed before being marked
as completed.

---

## Reproducible Database Initialization — 30 November 2026

### Initialization Strategy

The original SQL Server schema can now be reproduced without restoring the original database backup.

The initialization resources are:

- `database/scripts/001_OriginalSchema.sql`
- `database/README.md`

The original schema must be initialized before applying the EF Core baseline migrations because the original InitialCreate migration contains no application table creation operations.

### Verified Initialization Environment

- SQL Server 2022 Express
- Entity Framework Core 8.0.34
- Isolated database: BIITDigitalLibraryDB_InitTest
- Database collation: SQL_Latin1_General_CP1_CI_AS
- Verification date: 30 November 2026

### Verified Post-Migration Structure

| Database Object                 | Count |
| ------------------------------- | ----: |
| Application tables              |     9 |
| Application columns             |    43 |
| Identity columns                |     9 |
| Primary keys                    |     9 |
| Foreign keys                    |     9 |
| Standalone unique indexes       |     5 |
| Non-unique nonclustered indexes |     7 |
| Unique constraints              |     0 |
| Check constraints               |     9 |
| Default constraints             |     2 |
| Enabled triggers                |     2 |
| Stored procedures               |     1 |
| Applied migrations              |     2 |

### Existing Check Constraints

The original schema inspection identified nine existing SQL Server check constraints that were not previously represented in the EF Core model:

- CK_Article_CitationCount
- CK_ArticleCitation_NoSelfCitation
- CK_ArticlePageRange_Pages
- CK_Author_CitationCount
- CK_Magazine_Issue
- CK_Magazine_Volume
- CK_Magazine_Year
- CK_MissedReferences_Pages
- CK_Users_Role

These are existing database constraints, not newly implemented constraints.

Their definitions and enabled/trusted status were verified during the original-to-initialization database comparison.

Future EF Core migrations must account for these existing constraints without attempting duplicate creation.

### Verification Outcome

- Original schema initialization verified.
- Column, index, foreign key, and check constraint comparisons passed.
- Both baseline migrations applied successfully.
- DBCC CHECKDB reported no integrity errors.
- All eight selected SQL module runtime checks passed.
- Temporary runtime records were rolled back.
- All nine application tables contained zero records after cleanup.
- No pending EF Core model changes were reported.
- The development connection target was restored to BIITDigitalLibraryDB_Test.

### Limitations

The recreated SQL module definitions were not byte-for-byte identical to the original definitions. Observed formatting differences were reviewed, and selected runtime behavior was verified.

A duplicate schema execution attempt reported an existing Article table. The database was inspected before proceeding, and no existing objects were dropped to bypass the error.

The exact cause of the duplicate execution remains unconfirmed.

Populated database migration testing, concurrency testing, and comprehensive SQL module behavioral verification remain pending.

The original application database was not modified during this initialization exercise.

### Next Database Improvements

- Author sequence metadata.
- Separate printed and physical PDF page ranges.
- Existing check constraint synchronization.
- Academic classification.
- Bibliographic reference storage.
- Citation integrity improvements.
- User integrity improvements.

Detailed initialization instructions are available in [Database Initialization README](../database/README.md).

## Core Database Metadata Improvements — 30 November 2026

### Author Sequence

- Added required AuthorOrder to AuthorArticle.
- Author positions must be positive.
- Author positions must be unique within each article.
- Original author sequence is preserved for APA 7 citations.

### Article Page Metadata

- PgStart and PgEnd represent printed academic pages.
- Both printed page values may be null when unavailable.
- PdfPageStart and PdfPageEnd represent physical PDF pages.
- Physical PDF page positions are required and 1-based.
- Database constraints prevent invalid page ranges.

### Migration

20261130173926_ImproveAuthorAndPageMetadata

### Verification

- Migration applied, rolled back and reapplied successfully.
- All 13 functional database tests passed.
- No temporary test records remain.
- No pending EF Core model changes.
- Original database remains unchanged.

### Limitations

- Existing populated records require verified metadata backfill.
- Physical page limits must also be validated against the original PDF.
- Latest migration verification on InitTest remains pending.
- Non-numeric printed page labels are not currently supported.

## Academic Classification — 30 November 2026

- Added Department and Area entities.
- Added nullable AreaId to Article.
- Enforced unique department names and area names per department.
- Configured foreign keys without cascade deletion.
- Added an index for area-based article filtering.
- Migration: 20261130182115_AddAcademicClassification.
- Database structure: 11 tables, 52 columns, 11 primary keys,
  and 11 foreign keys.
- Structural verification passed.
- Functional tests: 12/12 passed.
- Migration rollback and reapplication successful.
- No pending EF Core model changes.

Classification values will be populated using verified academic data.
Search API and frontend filter integration remain pending.
Rollback removes classification data and must not be performed
on a populated database without an approved recovery strategy.

## Bibliographic Reference Storage

Implemented through migration:
20261130192629_AddBibliographicReferences

Two new tables were introduced:

- BibliographicReference
- BibliographicReferenceAuthor

The database now contains 13 application tables,
71 columns, 13 primary keys, and 15 foreign keys.

The reference storage design supports:

- Original raw reference preservation.
- Structured bibliographic metadata.
- Numbered and unnumbered references.
- Ordered reference authors.
- Optional internal article and author matching.
- Pending, Confirmed, Unmatched, and Rejected statuses.
- Duplicate reference prevention.
- Self-matching prevention.
- Restricted parent record deletion.

Validation completed on BIITDigitalLibraryDB_Test:

- Structural verification passed.
- All 23 functional tests passed.
- Transaction cleanup verified.
- Migration rollback and reapplication passed.
- No pending EF Core model changes.

Automatic citation synchronization, matching algorithms,
and librarian review services remain pending.

Rollback removes both bibliographic reference tables
and must not be performed on populated databases
without appropriate data protection.

## Citation Integrity Improvements

Migration:
20261130194732_ImproveCitationIntegrity

Updated existing SQL Server triggers:

- TR_ArticleCitation_UpdateArticleCount
- TR_ArticleReference_UpdateAuthorCount

Both triggers now support INSERT, UPDATE, and DELETE
operations, including multiple-row operations.

The existing citation count definitions are preserved.
Affected old and new relationships are identified
using the inserted and deleted logical tables.

Validation:

- All 18 functional tests passed.
- Aggregate count consistency verified.
- Transaction cleanup verified.
- Rollback and reapplication successful.
- No pending EF Core model changes.

The legacy reconciliation procedure remains unchanged
and will not be used for automatic verified matching.

Pending:

- Transactional citation synchronization service.
- Concurrent transaction testing.
- Historical citation count repair.

## User and Authentication Integrity

Migration: `20261130200516_ImproveUserIntegrity`

The Users table retains its existing structure, primary key,
case-insensitive unique email index, and Student/Librarian
role constraint.

Three additional check constraints were introduced:

- CK_Users_FullName_NotEmpty
- CK_Users_Email_NotEmpty
- CK_Users_PasswordHash_NotEmpty

These constraints prevent empty and ordinary space-only
values from being stored.

The existing CK_Users_Role constraint was mapped in EF Core
without recreating or removing it during migration operations.

### Verification

- Migration applied successfully to BIITDigitalLibraryDB_Test.
- All four user check constraints are enabled and trusted.
- All 17 structural/functional test cases passed.
- Duplicate and case-insensitive duplicate emails were rejected.
- Invalid roles, empty fields, and NULL values were rejected.
- Synthetic user records were removed through transaction rollback.
- Migration rollback and reapplication succeeded.
- No pending EF Core model changes remain.

### Remaining Authentication Requirements

- Email normalization and format validation.
- Secure password hashing and verification.
- JWT authentication.
- Role-based authorization.
- Prevention of unauthorized librarian registration.
- Complete application-level whitespace validation.

Database integrity does not replace application-level
authentication and authorization.

## Publication Metadata Completion

Migration: `20261130202855_CompletePublicationMetadata`

Added the following metadata fields:

- Article.DOI: nullable NVARCHAR(500).
- BibliographicReference.SourcePdfPage: nullable INT.

Added database objects:

- IX_Article_DOI: non-unique DOI lookup index.
- CK_BibliographicReference_SourcePdfPage:
  permits NULL or positive physical PDF page numbers.

SourcePdfPage represents a 1-based physical page position
within the original PDF, not a printed academic page number.

### Verification

- Forward and rollback SQL scripts reviewed.
- Migration applied successfully to the test database.
- All 14 functional tests passed.
- Both new columns and database objects verified.
- Synthetic records removed through transaction rollback.
- Migration rollback and reapplication succeeded.
- No pending EF Core model changes remain.

### Application-Level Responsibilities

- DOI normalization and duplicate detection.
- DOI-based reference matching.
- Source PDF page validation against actual PDF boundaries.
- Preservation of unavailable metadata as NULL.

Rollback removes both new columns and their stored metadata.

## Final Structural Audit and Legacy Constraint Synchronization

Migration: `20261130205247_SynchronizeLegacyConstraints`

- Completed comprehensive database structural verification.
- Mapped seven existing legacy check constraints in EF Core.
- Preserved all existing SQL Server constraints.
- Implemented a metadata-only synchronization migration.
- Verified forward and rollback SQL scripts.
- Successfully applied the migration to the test database.
- Confirmed no pending EF Core model changes.

Final verified application schema:

- 13 application tables
- 73 columns
- 13 primary keys
- 15 foreign keys
- 22 check constraints
- 3 default constraints
- 2 triggers supporting INSERT, UPDATE and DELETE
- 1 stored procedure
- 9 applied migrations

All check constraints and foreign keys are enabled and trusted.

The synchronization migration depends on the original
baseline schema and does not recreate missing constraints.

## Final Database Deployment and Verification

Date: 2026-12-01

The improved database schema has been successfully
deployed to BIITDigitalLibraryDB.

### Final Verified Structure

- Application tables: 13
- Application columns: 73
- Primary keys: 13
- Foreign keys: 15
- Check constraints: 22
- Default constraints: 3
- Triggers: 2
- Stored procedures: 1
- Applied EF Core migrations: 9

### Verification Results

- Test database migration testing passed.
- Fresh database initialization testing passed.
- Structural comparison passed.
- Original database migration completed successfully.
- No disabled or untrusted constraints detected.
- No disabled indexes or triggers detected.
- DBCC checks reported no errors.
- No pending EF Core model changes.
- All application tables remain empty.

### Recovery Backups

Location: G:\FYP_Backups\Database

Pre-migration backup:
BIITDigitalLibraryDB_PreMigration_2026-12-01.bak

Post-migration backup:
BIITDigitalLibraryDB_PostMigration_2026-12-01.bak

Both backups passed checksum verification.

### Remaining Work

- Verified magazine data seeding.
- Populated-data integration testing.
- Backend service implementation.
- Concurrent citation operation testing.
- External backup storage.

The database schema is ready for application development.