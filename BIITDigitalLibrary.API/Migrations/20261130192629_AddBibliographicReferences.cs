using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace BIITDigitalLibrary.API.Migrations
{
    /// <inheritdoc />
    public partial class AddBibliographicReferences : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "BibliographicReference",
                columns: table => new
                {
                    ReferenceId = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    SourceArticleId = table.Column<int>(type: "int", nullable: false),
                    ReferenceNumber = table.Column<int>(type: "int", nullable: true),
                    RawReference = table.Column<string>(type: "nvarchar(max)", nullable: true),
                    Title = table.Column<string>(type: "nvarchar(1000)", maxLength: 1000, nullable: true),
                    Year = table.Column<int>(type: "int", nullable: true),
                    PublicationName = table.Column<string>(type: "nvarchar(500)", maxLength: 500, nullable: true),
                    Volume = table.Column<string>(type: "nvarchar(50)", maxLength: 50, nullable: true),
                    Issue = table.Column<string>(type: "nvarchar(50)", maxLength: 50, nullable: true),
                    PageStart = table.Column<string>(type: "nvarchar(50)", maxLength: 50, nullable: true),
                    PageEnd = table.Column<string>(type: "nvarchar(50)", maxLength: 50, nullable: true),
                    DOI = table.Column<string>(type: "nvarchar(500)", maxLength: 500, nullable: true),
                    MatchedArticleId = table.Column<int>(type: "int", nullable: true),
                    ReviewStatus = table.Column<string>(type: "nvarchar(20)", maxLength: 20, nullable: false, defaultValue: "Pending")
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_BibliographicReference", x => x.ReferenceId);
                    table.CheckConstraint("CK_BibliographicReference_ConfirmedMatch", "[ReviewStatus] <> 'Confirmed' OR [MatchedArticleId] IS NOT NULL");
                    table.CheckConstraint("CK_BibliographicReference_NoSelfMatch", "[MatchedArticleId] IS NULL OR [SourceArticleId] <> [MatchedArticleId]");
                    table.CheckConstraint("CK_BibliographicReference_Number", "[ReferenceNumber] IS NULL OR [ReferenceNumber] > 0");
                    table.CheckConstraint("CK_BibliographicReference_ReviewStatus", "[ReviewStatus] IN ('Pending', 'Confirmed', 'Unmatched', 'Rejected')");
                    table.CheckConstraint("CK_BibliographicReference_Year", "[Year] IS NULL OR [Year] BETWEEN 1000 AND 9999");
                    table.ForeignKey(
                        name: "FK_BibliographicReference_MatchedArticle",
                        column: x => x.MatchedArticleId,
                        principalTable: "Article",
                        principalColumn: "arid");
                    table.ForeignKey(
                        name: "FK_BibliographicReference_SourceArticle",
                        column: x => x.SourceArticleId,
                        principalTable: "Article",
                        principalColumn: "arid");
                });

            migrationBuilder.CreateTable(
                name: "BibliographicReferenceAuthor",
                columns: table => new
                {
                    ReferenceAuthorId = table.Column<int>(type: "int", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    ReferenceId = table.Column<int>(type: "int", nullable: false),
                    AuthorName = table.Column<string>(type: "nvarchar(250)", maxLength: 250, nullable: false),
                    AuthorOrder = table.Column<int>(type: "int", nullable: false),
                    MatchedAuthorId = table.Column<int>(type: "int", nullable: true)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_BibliographicReferenceAuthor", x => x.ReferenceAuthorId);
                    table.CheckConstraint("CK_BibliographicReferenceAuthor_AuthorOrder", "[AuthorOrder] > 0");
                    table.CheckConstraint("CK_BibliographicReferenceAuthor_Name", "LEN(LTRIM(RTRIM([AuthorName]))) > 0");
                    table.ForeignKey(
                        name: "FK_BibliographicReferenceAuthor_Author",
                        column: x => x.MatchedAuthorId,
                        principalTable: "Author",
                        principalColumn: "aid");
                    table.ForeignKey(
                        name: "FK_BibliographicReferenceAuthor_Reference",
                        column: x => x.ReferenceId,
                        principalTable: "BibliographicReference",
                        principalColumn: "ReferenceId");
                });

            migrationBuilder.CreateIndex(
                name: "IX_BibliographicReference_MatchedArticleId",
                table: "BibliographicReference",
                column: "MatchedArticleId");

            migrationBuilder.CreateIndex(
                name: "UQ_BibliographicReference_Article_Number",
                table: "BibliographicReference",
                columns: new[] { "SourceArticleId", "ReferenceNumber" },
                unique: true,
                filter: "[ReferenceNumber] IS NOT NULL");

            migrationBuilder.CreateIndex(
                name: "IX_BibliographicReferenceAuthor_MatchedAuthorId",
                table: "BibliographicReferenceAuthor",
                column: "MatchedAuthorId");

            migrationBuilder.CreateIndex(
                name: "UQ_BibliographicReferenceAuthor_Reference_Order",
                table: "BibliographicReferenceAuthor",
                columns: new[] { "ReferenceId", "AuthorOrder" },
                unique: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "BibliographicReferenceAuthor");

            migrationBuilder.DropTable(
                name: "BibliographicReference");
        }
    }
}
