using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace BIITDigitalLibrary.API.Migrations
{
    /// <inheritdoc />
    public partial class CompletePublicationMetadata : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddColumn<int>(
                name: "SourcePdfPage",
                table: "BibliographicReference",
                type: "int",
                nullable: true);

            migrationBuilder.AddColumn<string>(
                name: "DOI",
                table: "Article",
                type: "nvarchar(500)",
                maxLength: 500,
                nullable: true);

            migrationBuilder.AddCheckConstraint(
                name: "CK_BibliographicReference_SourcePdfPage",
                table: "BibliographicReference",
                sql: "[SourcePdfPage] IS NULL OR [SourcePdfPage] > 0");

            migrationBuilder.CreateIndex(
                name: "IX_Article_DOI",
                table: "Article",
                column: "DOI");
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropCheckConstraint(
                name: "CK_BibliographicReference_SourcePdfPage",
                table: "BibliographicReference");

            migrationBuilder.DropIndex(
                name: "IX_Article_DOI",
                table: "Article");

            migrationBuilder.DropColumn(
                name: "SourcePdfPage",
                table: "BibliographicReference");

            migrationBuilder.DropColumn(
                name: "DOI",
                table: "Article");
        }
    }
}
