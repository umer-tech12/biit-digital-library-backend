
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace BIITDigitalLibrary.API.Migrations
{
    public partial class ImproveCitationIntegrity : Migration
    {
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            // Maintain article citation counts after inserts,
            // updates, and deletes, including multi-row operations.
            migrationBuilder.Sql(@"
ALTER TRIGGER dbo.TR_ArticleCitation_UpdateArticleCount
ON dbo.ArticleCitation
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    ;WITH AffectedArticles AS
    (
        SELECT CitedArticleID AS arid FROM inserted
        UNION
        SELECT CitedArticleID AS arid FROM deleted
    )
    UPDATE A
    SET CitationCount =
    (
        SELECT COUNT(*)
        FROM dbo.ArticleCitation AC
        WHERE AC.CitedArticleID = A.arid
    )
    FROM dbo.Article A
    INNER JOIN AffectedArticles AA
        ON A.arid = AA.arid;
END;
");

            // Maintain author reference counts after inserts,
            // updates, and deletes.
            migrationBuilder.Sql(@"
ALTER TRIGGER dbo.TR_ArticleReference_UpdateAuthorCount
ON dbo.ArticleReference
AFTER INSERT, UPDATE, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    ;WITH AffectedAuthors AS
    (
        SELECT aid FROM inserted
        UNION
        SELECT aid FROM deleted
    )
    UPDATE A
    SET CitationCount =
    (
        SELECT COUNT(*)
        FROM dbo.ArticleReference AR
        WHERE AR.aid = A.aid
    )
    FROM dbo.Author A
    INNER JOIN AffectedAuthors AA
        ON A.aid = AA.aid;
END;
");
        }

        protected override void Down(MigrationBuilder migrationBuilder)
        {
            // Restore original article trigger behavior.
            migrationBuilder.Sql(@"
ALTER TRIGGER dbo.TR_ArticleCitation_UpdateArticleCount
ON dbo.ArticleCitation
AFTER INSERT, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    ;WITH AffectedArticles AS
    (
        SELECT CitedArticleID AS arid FROM inserted
        UNION
        SELECT CitedArticleID AS arid FROM deleted
    )
    UPDATE A
    SET CitationCount =
    (
        SELECT COUNT(*)
        FROM dbo.ArticleCitation AC
        WHERE AC.CitedArticleID = A.arid
    )
    FROM dbo.Article A
    INNER JOIN AffectedArticles AA
        ON A.arid = AA.arid;
END;
");

            // Restore original author trigger behavior.
            migrationBuilder.Sql(@"
ALTER TRIGGER dbo.TR_ArticleReference_UpdateAuthorCount
ON dbo.ArticleReference
AFTER INSERT, DELETE
AS
BEGIN
    SET NOCOUNT ON;

    ;WITH AffectedAuthors AS
    (
        SELECT aid FROM inserted
        UNION
        SELECT aid FROM deleted
    )
    UPDATE A
    SET CitationCount =
    (
        SELECT COUNT(*)
        FROM dbo.ArticleReference AR
        WHERE AR.aid = A.aid
    )
    FROM dbo.Author A
    INNER JOIN AffectedAuthors AA
        ON A.aid = AA.aid;
END;
");
        }
    }
}
