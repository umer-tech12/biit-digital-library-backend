
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace BIITDigitalLibrary.API.Migrations
{
    public partial class ImproveAuthorAndPageMetadata : Migration
    {
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            // Prevent unverified metadata from being assigned to existing records.
            migrationBuilder.Sql(@"
                IF EXISTS (SELECT 1 FROM dbo.AuthorArticle)
                    OR EXISTS (SELECT 1 FROM dbo.ArticlePageRange)
                BEGIN
                    THROW 50010,
                    'Existing author or page records require verified metadata backfill.',
                    1;
                END;
            ");

            // Remove the original page constraint before changing nullability.
            migrationBuilder.DropCheckConstraint(
                name: "CK_ArticlePageRange_Pages",
                table: "ArticlePageRange");

            migrationBuilder.DropIndex(
                name: "IX_AuthorArticle_arid",
                table: "AuthorArticle");

            migrationBuilder.AddColumn<int>(
                name: "AuthorOrder",
                table: "AuthorArticle",
                type: "int",
                nullable: false);

            migrationBuilder.AlterColumn<int>(
                name: "pgStart",
                table: "ArticlePageRange",
                type: "int",
                nullable: true,
                oldClrType: typeof(int),
                oldType: "int");

            migrationBuilder.AlterColumn<int>(
                name: "pgEnd",
                table: "ArticlePageRange",
                type: "int",
                nullable: true,
                oldClrType: typeof(int),
                oldType: "int");

            migrationBuilder.AddColumn<int>(
                name: "PdfPageEnd",
                table: "ArticlePageRange",
                type: "int",
                nullable: false);

            migrationBuilder.AddColumn<int>(
                name: "PdfPageStart",
                table: "ArticlePageRange",
                type: "int",
                nullable: false);

            migrationBuilder.CreateIndex(
                name: "UQ_AuthorArticle_Article_AuthorOrder",
                table: "AuthorArticle",
                columns: new[] { "arid", "AuthorOrder" },
                unique: true);

            migrationBuilder.AddCheckConstraint(
                name: "CK_AuthorArticle_AuthorOrder",
                table: "AuthorArticle",
                sql: "[AuthorOrder] > 0");

            migrationBuilder.AddCheckConstraint(
                name: "CK_ArticlePageRange_Pages",
                table: "ArticlePageRange",
                sql: "([pgStart] IS NULL AND [pgEnd] IS NULL) OR " +
                     "([pgStart] IS NOT NULL AND [pgEnd] IS NOT NULL " +
                     "AND [pgStart] > 0 AND [pgEnd] >= [pgStart])");

            migrationBuilder.AddCheckConstraint(
                name: "CK_ArticlePageRange_PdfPages",
                table: "ArticlePageRange",
                sql: "[PdfPageStart] > 0 AND [PdfPageEnd] >= [PdfPageStart]");
        }

        protected override void Down(MigrationBuilder migrationBuilder)
        {
            // Prevent rollback from silently discarding academic metadata.
            migrationBuilder.Sql(@"
                IF EXISTS (SELECT 1 FROM dbo.AuthorArticle)
                    OR EXISTS (SELECT 1 FROM dbo.ArticlePageRange)
                BEGIN
                    THROW 50011,
                    'Rollback requires an approved academic metadata preservation plan.',
                    1;
                END;
            ");

            migrationBuilder.DropIndex(
                name: "UQ_AuthorArticle_Article_AuthorOrder",
                table: "AuthorArticle");

            migrationBuilder.DropCheckConstraint(
                name: "CK_AuthorArticle_AuthorOrder",
                table: "AuthorArticle");

            migrationBuilder.DropCheckConstraint(
                name: "CK_ArticlePageRange_Pages",
                table: "ArticlePageRange");

            migrationBuilder.DropCheckConstraint(
                name: "CK_ArticlePageRange_PdfPages",
                table: "ArticlePageRange");

            migrationBuilder.DropColumn(
                name: "AuthorOrder",
                table: "AuthorArticle");

            migrationBuilder.DropColumn(
                name: "PdfPageEnd",
                table: "ArticlePageRange");

            migrationBuilder.DropColumn(
                name: "PdfPageStart",
                table: "ArticlePageRange");

            migrationBuilder.AlterColumn<int>(
                name: "pgStart",
                table: "ArticlePageRange",
                type: "int",
                nullable: false,
                oldClrType: typeof(int),
                oldType: "int",
                oldNullable: true);

            migrationBuilder.AlterColumn<int>(
                name: "pgEnd",
                table: "ArticlePageRange",
                type: "int",
                nullable: false,
                oldClrType: typeof(int),
                oldType: "int",
                oldNullable: true);

            migrationBuilder.CreateIndex(
                name: "IX_AuthorArticle_arid",
                table: "AuthorArticle",
                column: "arid");

            // Restore the original database constraint.
            migrationBuilder.AddCheckConstraint(
                name: "CK_ArticlePageRange_Pages",
                table: "ArticlePageRange",
                sql: "[pgStart] > 0 AND [pgEnd] >= [pgStart]");
        }
    }
}
