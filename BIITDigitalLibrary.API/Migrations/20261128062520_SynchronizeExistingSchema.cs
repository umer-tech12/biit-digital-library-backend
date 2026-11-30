using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace BIITDigitalLibrary.API.Migrations
{
    public partial class SynchronizeExistingSchema : Migration
    {
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            // This migration reconciles an existing database.
            // Existing tables, records, triggers and procedures
            // must be preserved.

            // =============================================
            // 1. Convert unique constraints to unique indexes
            // =============================================

            migrationBuilder.DropUniqueConstraint(
                name: "UQ_ArticleCitation_Pair",
                schema: "dbo",
                table: "ArticleCitation");

            migrationBuilder.CreateIndex(
                name: "UQ_ArticleCitation_Pair",
                schema: "dbo",
                table: "ArticleCitation",
                columns: new[] { "CitingArticleID", "CitedArticleID" },
                unique: true);

            migrationBuilder.DropUniqueConstraint(
                name: "UQ_ArticlePageRange_arid",
                schema: "dbo",
                table: "ArticlePageRange");

            migrationBuilder.CreateIndex(
                name: "UQ_ArticlePageRange_arid",
                schema: "dbo",
                table: "ArticlePageRange",
                column: "arid",
                unique: true);

            migrationBuilder.DropUniqueConstraint(
                name: "UQ_ArticleReference_Author_Article",
                schema: "dbo",
                table: "ArticleReference");

            migrationBuilder.CreateIndex(
                name: "UQ_ArticleReference_Author_Article",
                schema: "dbo",
                table: "ArticleReference",
                columns: new[] { "aid", "arid" },
                unique: true);

            migrationBuilder.DropUniqueConstraint(
                name: "UQ_AuthorArticle_Author_Article",
                schema: "dbo",
                table: "AuthorArticle");

            migrationBuilder.CreateIndex(
                name: "UQ_AuthorArticle_Author_Article",
                schema: "dbo",
                table: "AuthorArticle",
                columns: new[] { "aid", "arid" },
                unique: true);

            migrationBuilder.DropUniqueConstraint(
                name: "UQ_Users_Email",
                schema: "dbo",
                table: "Users");

            migrationBuilder.CreateIndex(
                name: "UQ_Users_Email",
                schema: "dbo",
                table: "Users",
                column: "Email",
                unique: true);

            // =============================================
            // 2. Add missing foreign key indexes
            // =============================================

            migrationBuilder.CreateIndex(
                name: "IX_ArticleCitation_CitedArticleID",
                schema: "dbo",
                table: "ArticleCitation",
                column: "CitedArticleID");

            migrationBuilder.CreateIndex(
                name: "IX_AuthorArticle_arid",
                schema: "dbo",
                table: "AuthorArticle",
                column: "arid");

            migrationBuilder.CreateIndex(
                name: "IX_MissedReferences_arid",
                schema: "dbo",
                table: "MissedReferences",
                column: "arid");

            // CitationCount defaults already exist in SQL Server.
            // No column modifications are required.
        }

        protected override void Down(MigrationBuilder migrationBuilder)
        {
            // Reverse reconciliation without dropping tables
            // or deleting existing records.

            // =============================================
            // 1. Remove newly added foreign key indexes
            // =============================================

            migrationBuilder.DropIndex(
                name: "IX_MissedReferences_arid",
                schema: "dbo",
                table: "MissedReferences");

            migrationBuilder.DropIndex(
                name: "IX_AuthorArticle_arid",
                schema: "dbo",
                table: "AuthorArticle");

            migrationBuilder.DropIndex(
                name: "IX_ArticleCitation_CitedArticleID",
                schema: "dbo",
                table: "ArticleCitation");

            // =============================================
            // 2. Restore original unique constraints
            // =============================================

            migrationBuilder.DropIndex(
                name: "UQ_Users_Email",
                schema: "dbo",
                table: "Users");

            migrationBuilder.AddUniqueConstraint(
                name: "UQ_Users_Email",
                schema: "dbo",
                table: "Users",
                column: "Email");

            migrationBuilder.DropIndex(
                name: "UQ_AuthorArticle_Author_Article",
                schema: "dbo",
                table: "AuthorArticle");

            migrationBuilder.AddUniqueConstraint(
                name: "UQ_AuthorArticle_Author_Article",
                schema: "dbo",
                table: "AuthorArticle",
                columns: new[] { "aid", "arid" });

            migrationBuilder.DropIndex(
                name: "UQ_ArticleReference_Author_Article",
                schema: "dbo",
                table: "ArticleReference");

            migrationBuilder.AddUniqueConstraint(
                name: "UQ_ArticleReference_Author_Article",
                schema: "dbo",
                table: "ArticleReference",
                columns: new[] { "aid", "arid" });

            migrationBuilder.DropIndex(
                name: "UQ_ArticlePageRange_arid",
                schema: "dbo",
                table: "ArticlePageRange");

            migrationBuilder.AddUniqueConstraint(
                name: "UQ_ArticlePageRange_arid",
                schema: "dbo",
                table: "ArticlePageRange",
                column: "arid");

            migrationBuilder.DropIndex(
                name: "UQ_ArticleCitation_Pair",
                schema: "dbo",
                table: "ArticleCitation");

            migrationBuilder.AddUniqueConstraint(
                name: "UQ_ArticleCitation_Pair",
                schema: "dbo",
                table: "ArticleCitation",
                columns: new[] { "CitingArticleID", "CitedArticleID" });
        }
    }
}
