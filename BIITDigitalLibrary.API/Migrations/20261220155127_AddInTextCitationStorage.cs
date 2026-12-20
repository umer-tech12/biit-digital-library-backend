using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace BIITDigitalLibrary.API.Migrations
{
    /// <inheritdoc />
    public partial class AddInTextCitationStorage : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.AddUniqueConstraint(
                name: "AK_BibliographicReference_SourceArticle_Reference",
                table: "BibliographicReference",
                columns: new[] { "SourceArticleId", "ReferenceId" });

            migrationBuilder.CreateTable(
                name: "InTextCitationMarker",
                columns: table => new
                {
                    MarkerId = table.Column<long>(type: "bigint", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    SourceArticleId = table.Column<int>(type: "int", nullable: false),
                    ParserMarkerId = table.Column<string>(type: "varchar(32)", unicode: false, maxLength: 32, nullable: false, collation: "Latin1_General_100_BIN2"),
                    ParserVersion = table.Column<string>(type: "varchar(32)", unicode: false, maxLength: 32, nullable: false),
                    PdfSha256 = table.Column<string>(type: "varchar(64)", unicode: false, maxLength: 64, nullable: false, collation: "Latin1_General_100_BIN2"),
                    PdfPage = table.Column<int>(type: "int", nullable: false),
                    RawMarker = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    Style = table.Column<string>(type: "nvarchar(64)", maxLength: 64, nullable: false),
                    CoordinateSystem = table.Column<string>(type: "varchar(64)", unicode: false, maxLength: 64, nullable: false),
                    X0 = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    Y0 = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    X1 = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    Y1 = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    PageWidth = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    PageHeight = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    Rotation = table.Column<int>(type: "int", nullable: false),
                    CropX0 = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    CropY0 = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    CropX1 = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    CropY1 = table.Column<decimal>(type: "decimal(12,4)", precision: 12, scale: 4, nullable: false),
                    CandidateStatus = table.Column<string>(type: "varchar(20)", unicode: false, maxLength: 20, nullable: false, collation: "Latin1_General_100_BIN2"),
                    ReviewReasonsJson = table.Column<string>(type: "nvarchar(max)", nullable: false),
                    ReviewStatus = table.Column<string>(type: "nvarchar(20)", maxLength: 20, nullable: false, defaultValue: "Pending", collation: "Latin1_General_100_BIN2")
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_InTextCitationMarker", x => x.MarkerId);
                    table.UniqueConstraint("AK_InTextCitationMarker_SourceArticle_Marker", x => new { x.SourceArticleId, x.MarkerId });
                    table.CheckConstraint("CK_InTextCitationMarker_CandidateStatus", "[CandidateStatus] IN ('mapped_candidate', 'needs_review')");
                    table.CheckConstraint("CK_InTextCitationMarker_CoordinateSystem", "[CoordinateSystem] = 'pymupdf-unrotated-page-points'");
                    table.CheckConstraint("CK_InTextCitationMarker_Crop", "[CropX1] > [CropX0] AND [CropY1] > [CropY0]");
                    table.CheckConstraint("CK_InTextCitationMarker_Geometry", "[PageWidth] > 0 AND [PageHeight] > 0 AND [X0] >= 0 AND [Y0] >= 0 AND [X1] > [X0] AND [Y1] > [Y0] AND [X1] <= [PageWidth] AND [Y1] <= [PageHeight]");
                    table.CheckConstraint("CK_InTextCitationMarker_ParserId", "LEN([ParserMarkerId]) = 32 AND [ParserMarkerId] COLLATE Latin1_General_100_BIN2 NOT LIKE '%[^0-9a-f]%'");
                    table.CheckConstraint("CK_InTextCitationMarker_PdfHash", "LEN([PdfSha256]) = 64 AND [PdfSha256] COLLATE Latin1_General_100_BIN2 NOT LIKE '%[^0-9a-f]%'");
                    table.CheckConstraint("CK_InTextCitationMarker_PdfPage", "[PdfPage] > 0");
                    table.CheckConstraint("CK_InTextCitationMarker_ReviewReasons", "ISJSON([ReviewReasonsJson]) = 1");
                    table.CheckConstraint("CK_InTextCitationMarker_ReviewStatus", "[ReviewStatus] IN ('Pending', 'Confirmed', 'Rejected')");
                    table.CheckConstraint("CK_InTextCitationMarker_Rotation", "[Rotation] IN (0, 90, 180, 270)");
                    table.CheckConstraint("CK_InTextCitationMarker_Text", "LEN(LTRIM(RTRIM([RawMarker]))) > 0 AND LEN(LTRIM(RTRIM([Style]))) > 0 AND LEN(LTRIM(RTRIM([ParserVersion]))) > 0");
                    table.ForeignKey(
                        name: "FK_InTextCitationMarker_SourceArticle",
                        column: x => x.SourceArticleId,
                        principalTable: "Article",
                        principalColumn: "arid");
                });

            migrationBuilder.CreateTable(
                name: "InTextCitationMention",
                columns: table => new
                {
                    MentionId = table.Column<long>(type: "bigint", nullable: false)
                        .Annotation("SqlServer:Identity", "1, 1"),
                    MarkerId = table.Column<long>(type: "bigint", nullable: false),
                    SourceArticleId = table.Column<int>(type: "int", nullable: false),
                    MentionOrder = table.Column<int>(type: "int", nullable: false),
                    SourceReferenceLabel = table.Column<string>(type: "nvarchar(64)", maxLength: 64, nullable: false, collation: "Latin1_General_100_BIN2"),
                    ParserReferenceIndex = table.Column<int>(type: "int", nullable: true),
                    ParserReferenceNumber = table.Column<int>(type: "int", nullable: true),
                    ParserResolution = table.Column<string>(type: "varchar(32)", unicode: false, maxLength: 32, nullable: false, collation: "Latin1_General_100_BIN2"),
                    BibliographicReferenceId = table.Column<int>(type: "int", nullable: true),
                    ReviewStatus = table.Column<string>(type: "nvarchar(20)", maxLength: 20, nullable: false, defaultValue: "Pending", collation: "Latin1_General_100_BIN2")
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_InTextCitationMention", x => x.MentionId);
                    table.CheckConstraint("CK_InTextCitationMention_Label", "LEN(LTRIM(RTRIM([SourceReferenceLabel]))) > 0");
                    table.CheckConstraint("CK_InTextCitationMention_Order", "[MentionOrder] > 0");
                    table.CheckConstraint("CK_InTextCitationMention_ParserIndex", "[ParserReferenceIndex] IS NULL OR [ParserReferenceIndex] >= 0");
                    table.CheckConstraint("CK_InTextCitationMention_ParserNumber", "[ParserReferenceNumber] IS NULL OR [ParserReferenceNumber] > 0");
                    table.CheckConstraint("CK_InTextCitationMention_ParserResolution", "([ParserResolution] = 'unique_local_reference' AND [ParserReferenceIndex] IS NOT NULL AND [ParserReferenceNumber] IS NOT NULL) OR ([ParserResolution] IN ('ambiguous_local_reference', 'missing_local_reference') AND [ParserReferenceIndex] IS NULL)");
                    table.CheckConstraint("CK_InTextCitationMention_ReviewLink", "([ReviewStatus] <> 'Confirmed' OR [BibliographicReferenceId] IS NOT NULL) AND ([ReviewStatus] <> 'Unmatched' OR [BibliographicReferenceId] IS NULL)");
                    table.CheckConstraint("CK_InTextCitationMention_ReviewStatus", "[ReviewStatus] IN ('Pending', 'Confirmed', 'Unmatched', 'Rejected')");
                    table.ForeignKey(
                        name: "FK_InTextCitationMention_Source_Marker",
                        columns: x => new { x.SourceArticleId, x.MarkerId },
                        principalTable: "InTextCitationMarker",
                        principalColumns: new[] { "SourceArticleId", "MarkerId" });
                    table.ForeignKey(
                        name: "FK_InTextCitationMention_Source_Reference",
                        columns: x => new { x.SourceArticleId, x.BibliographicReferenceId },
                        principalTable: "BibliographicReference",
                        principalColumns: new[] { "SourceArticleId", "ReferenceId" });
                });

            migrationBuilder.CreateIndex(
                name: "IX_InTextCitationMarker_Source_Page",
                table: "InTextCitationMarker",
                columns: new[] { "SourceArticleId", "PdfPage" });

            migrationBuilder.CreateIndex(
                name: "UQ_InTextCitationMarker_Source_Pdf_ParserId",
                table: "InTextCitationMarker",
                columns: new[] { "SourceArticleId", "PdfSha256", "ParserMarkerId" },
                unique: true);

            migrationBuilder.CreateIndex(
                name: "IX_InTextCitationMention_Source_Marker",
                table: "InTextCitationMention",
                columns: new[] { "SourceArticleId", "MarkerId" });

            migrationBuilder.CreateIndex(
                name: "IX_InTextCitationMention_Source_Reference",
                table: "InTextCitationMention",
                columns: new[] { "SourceArticleId", "BibliographicReferenceId" });

            migrationBuilder.CreateIndex(
                name: "UQ_InTextCitationMention_Marker_Order",
                table: "InTextCitationMention",
                columns: new[] { "MarkerId", "MentionOrder" },
                unique: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "InTextCitationMention");

            migrationBuilder.DropTable(
                name: "InTextCitationMarker");

            migrationBuilder.DropUniqueConstraint(
                name: "AK_BibliographicReference_SourceArticle_Reference",
                table: "BibliographicReference");
        }
    }
}
