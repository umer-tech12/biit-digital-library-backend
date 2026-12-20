using BIITDigitalLibrary.API.Models;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Data;

public partial class ApplicationDbContext
{
    public DbSet<InTextCitationMarker> InTextCitationMarkers => Set<InTextCitationMarker>();
    public DbSet<InTextCitationMention> InTextCitationMentions => Set<InTextCitationMention>();

    partial void OnModelCreatingPartial(ModelBuilder modelBuilder)
    {
        // The existing ReferenceId PK alone cannot enforce same-article ownership.
        modelBuilder.Entity<BibliographicReference>()
            .HasAlternateKey(e => new { e.SourceArticleId, e.ReferenceId })
            .HasName("AK_BibliographicReference_SourceArticle_Reference");

        modelBuilder.Entity<InTextCitationMarker>(entity =>
        {
            entity.ToTable("InTextCitationMarker", tb =>
            {
                tb.HasCheckConstraint("CK_InTextCitationMarker_PdfPage", "[PdfPage] > 0");
                tb.HasCheckConstraint("CK_InTextCitationMarker_PdfHash",
                    "LEN([PdfSha256]) = 64 AND [PdfSha256] COLLATE Latin1_General_100_BIN2 NOT LIKE '%[^0-9a-f]%'");
                tb.HasCheckConstraint("CK_InTextCitationMarker_ParserId",
                    "LEN([ParserMarkerId]) = 32 AND [ParserMarkerId] COLLATE Latin1_General_100_BIN2 NOT LIKE '%[^0-9a-f]%'");
                tb.HasCheckConstraint("CK_InTextCitationMarker_Text",
                    "LEN(LTRIM(RTRIM([RawMarker]))) > 0 AND LEN(LTRIM(RTRIM([Style]))) > 0 AND LEN(LTRIM(RTRIM([ParserVersion]))) > 0");
                tb.HasCheckConstraint("CK_InTextCitationMarker_CoordinateSystem",
                    "[CoordinateSystem] = 'pymupdf-unrotated-page-points'");
                tb.HasCheckConstraint("CK_InTextCitationMarker_Geometry",
                    "[PageWidth] > 0 AND [PageHeight] > 0 AND [X0] >= 0 AND [Y0] >= 0 AND [X1] > [X0] AND [Y1] > [Y0] AND [X1] <= [PageWidth] AND [Y1] <= [PageHeight]");
                tb.HasCheckConstraint("CK_InTextCitationMarker_Crop",
                    "[CropX1] > [CropX0] AND [CropY1] > [CropY0]");
                tb.HasCheckConstraint("CK_InTextCitationMarker_Rotation",
                    "[Rotation] IN (0, 90, 180, 270)");
                tb.HasCheckConstraint("CK_InTextCitationMarker_CandidateStatus",
                    "[CandidateStatus] IN ('mapped_candidate', 'needs_review')");
                tb.HasCheckConstraint("CK_InTextCitationMarker_ReviewReasons",
                    "ISJSON([ReviewReasonsJson]) = 1");
                tb.HasCheckConstraint("CK_InTextCitationMarker_ReviewStatus",
                    "[ReviewStatus] IN ('Pending', 'Confirmed', 'Rejected')");
            });
            entity.HasKey(e => e.MarkerId);
            entity.HasAlternateKey(e => new { e.SourceArticleId, e.MarkerId })
                .HasName("AK_InTextCitationMarker_SourceArticle_Marker");

            entity.Property(e => e.ParserMarkerId).HasMaxLength(32).IsUnicode(false).IsRequired()
                .UseCollation("Latin1_General_100_BIN2");
            entity.Property(e => e.PdfSha256).HasMaxLength(64).IsUnicode(false).IsRequired()
                .UseCollation("Latin1_General_100_BIN2");
            entity.Property(e => e.ParserVersion).HasMaxLength(32).IsUnicode(false).IsRequired();
            entity.Property(e => e.RawMarker).HasColumnType("nvarchar(max)").IsRequired();
            entity.Property(e => e.Style).HasMaxLength(64).IsRequired();
            entity.Property(e => e.CoordinateSystem).HasMaxLength(64).IsUnicode(false).IsRequired();

            entity.Property(e => e.X0).HasPrecision(12, 4);
            entity.Property(e => e.Y0).HasPrecision(12, 4);
            entity.Property(e => e.X1).HasPrecision(12, 4);
            entity.Property(e => e.Y1).HasPrecision(12, 4);
            entity.Property(e => e.PageWidth).HasPrecision(12, 4);
            entity.Property(e => e.PageHeight).HasPrecision(12, 4);
            entity.Property(e => e.CropX0).HasPrecision(12, 4);
            entity.Property(e => e.CropY0).HasPrecision(12, 4);
            entity.Property(e => e.CropX1).HasPrecision(12, 4);
            entity.Property(e => e.CropY1).HasPrecision(12, 4);

            entity.Property(e => e.CandidateStatus).HasMaxLength(20).IsUnicode(false).IsRequired()
                .UseCollation("Latin1_General_100_BIN2");
            entity.Property(e => e.ReviewReasonsJson).HasColumnType("nvarchar(max)").IsRequired();
            entity.Property(e => e.ReviewStatus).HasMaxLength(20).IsRequired()
                .HasDefaultValue("Pending").UseCollation("Latin1_General_100_BIN2");

            // At most one copy of the same parser marker for the same source PDF/article.
            entity.HasIndex(e => new { e.SourceArticleId, e.PdfSha256, e.ParserMarkerId },
                    "UQ_InTextCitationMarker_Source_Pdf_ParserId").IsUnique();
            entity.HasIndex(e => new { e.SourceArticleId, e.PdfPage },
                "IX_InTextCitationMarker_Source_Page");

            entity.HasOne(e => e.SourceArticle)
                .WithMany()
                .HasForeignKey(e => e.SourceArticleId)
                .OnDelete(DeleteBehavior.NoAction)
                .HasConstraintName("FK_InTextCitationMarker_SourceArticle");
        });

        modelBuilder.Entity<InTextCitationMention>(entity =>
        {
            entity.ToTable("InTextCitationMention", tb =>
            {
                tb.HasCheckConstraint("CK_InTextCitationMention_Order", "[MentionOrder] > 0");
                tb.HasCheckConstraint("CK_InTextCitationMention_Label",
                    "LEN(LTRIM(RTRIM([SourceReferenceLabel]))) > 0");
                tb.HasCheckConstraint("CK_InTextCitationMention_ParserIndex",
                    "[ParserReferenceIndex] IS NULL OR [ParserReferenceIndex] >= 0");
                tb.HasCheckConstraint("CK_InTextCitationMention_ParserNumber",
                    "[ParserReferenceNumber] IS NULL OR [ParserReferenceNumber] > 0");
                tb.HasCheckConstraint("CK_InTextCitationMention_ParserResolution",
                    "([ParserResolution] = 'unique_local_reference' AND [ParserReferenceIndex] IS NOT NULL AND [ParserReferenceNumber] IS NOT NULL) OR ([ParserResolution] IN ('ambiguous_local_reference', 'missing_local_reference') AND [ParserReferenceIndex] IS NULL)");
                tb.HasCheckConstraint("CK_InTextCitationMention_ReviewStatus",
                    "[ReviewStatus] IN ('Pending', 'Confirmed', 'Unmatched', 'Rejected')");
                tb.HasCheckConstraint("CK_InTextCitationMention_ReviewLink",
                    "([ReviewStatus] <> 'Confirmed' OR [BibliographicReferenceId] IS NOT NULL) AND ([ReviewStatus] <> 'Unmatched' OR [BibliographicReferenceId] IS NULL)");
            });
            entity.HasKey(e => e.MentionId);
            entity.Property(e => e.SourceReferenceLabel).HasMaxLength(64).IsRequired()
                .UseCollation("Latin1_General_100_BIN2");
            entity.Property(e => e.ParserResolution).HasMaxLength(32).IsUnicode(false).IsRequired()
                .UseCollation("Latin1_General_100_BIN2");
            entity.Property(e => e.ReviewStatus).HasMaxLength(20).IsRequired()
                .HasDefaultValue("Pending").UseCollation("Latin1_General_100_BIN2");

            entity.HasIndex(e => new { e.MarkerId, e.MentionOrder },
                "UQ_InTextCitationMention_Marker_Order").IsUnique();
            entity.HasIndex(e => new { e.SourceArticleId, e.MarkerId },
                "IX_InTextCitationMention_Source_Marker");
            entity.HasIndex(e => new { e.SourceArticleId, e.BibliographicReferenceId },
                "IX_InTextCitationMention_Source_Reference");

            entity.HasOne(e => e.Marker)
                .WithMany(e => e.Mentions)
                .HasForeignKey(e => new { e.SourceArticleId, e.MarkerId })
                .HasPrincipalKey(e => new { e.SourceArticleId, e.MarkerId })
                .OnDelete(DeleteBehavior.NoAction)
                .HasConstraintName("FK_InTextCitationMention_Source_Marker");

            entity.HasOne(e => e.BibliographicReference)
                .WithMany()
                .HasForeignKey(e => new { e.SourceArticleId, e.BibliographicReferenceId })
                .HasPrincipalKey(e => new { e.SourceArticleId, e.ReferenceId })
                .OnDelete(DeleteBehavior.NoAction)
                .HasConstraintName("FK_InTextCitationMention_Source_Reference");
        });
    }
}
