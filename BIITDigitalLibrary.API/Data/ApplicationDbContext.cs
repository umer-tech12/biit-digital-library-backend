using System;
using System.Collections.Generic;
using BIITDigitalLibrary.API.Models;
using Microsoft.EntityFrameworkCore;

namespace BIITDigitalLibrary.API.Data;

public partial class ApplicationDbContext : DbContext
{
    public ApplicationDbContext()
    {
    }

    public ApplicationDbContext(DbContextOptions<ApplicationDbContext> options)
        : base(options)
    {
    }

    public virtual DbSet<Article> Articles { get; set; }

    public virtual DbSet<ArticleCitation> ArticleCitations { get; set; }

    public virtual DbSet<ArticlePageRange> ArticlePageRanges { get; set; }

    public virtual DbSet<ArticleReference> ArticleReferences { get; set; }

    public virtual DbSet<Author> Authors { get; set; }

    public virtual DbSet<AuthorArticle> AuthorArticles { get; set; }

    public virtual DbSet<Department> Departments { get; set; }

    public virtual DbSet<Area> Areas { get; set; }

    public virtual DbSet<Magazine> Magazines { get; set; }

    public virtual DbSet<MissedReference> MissedReferences { get; set; }

    public virtual DbSet<User> Users { get; set; }

   
    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Article>(entity =>
        {

            entity.HasIndex(e => e.AreaId, "IX_Article_AreaId");

            entity.HasOne(d => d.Area)
                .WithMany(p => p.Articles)
                .HasForeignKey(d => d.AreaId)
                .OnDelete(DeleteBehavior.NoAction)
                .HasConstraintName("FK_Article_Area");

            entity.HasKey(e => e.Arid);

            entity.ToTable("Article");

            entity.HasIndex(e => e.Mid, "IX_Article_mid");

            entity.Property(e => e.Arid).HasColumnName("arid");
            entity.Property(e => e.Mid).HasColumnName("mid");
            entity.Property(e => e.Title).HasMaxLength(500);
            entity.Property(e => e.Topic).HasMaxLength(150);
            entity.Property(e => e.CitationCount).HasDefaultValue(0);

            entity.HasOne(d => d.MidNavigation).WithMany(p => p.Articles)
                .HasForeignKey(d => d.Mid)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_Article_Magazine");
        });

        modelBuilder.Entity<ArticleCitation>(entity =>
        {
            entity.ToTable("ArticleCitation", tb => tb.HasTrigger("TR_ArticleCitation_UpdateArticleCount"));

            entity.HasIndex(e => new { e.CitingArticleId, e.CitedArticleId }, "UQ_ArticleCitation_Pair").IsUnique();

            entity.Property(e => e.ArticleCitationId).HasColumnName("ArticleCitationID");
            entity.Property(e => e.CitedArticleId).HasColumnName("CitedArticleID");
            entity.Property(e => e.CitingArticleId).HasColumnName("CitingArticleID");

            entity.HasOne(d => d.CitedArticle).WithMany(p => p.ArticleCitationCitedArticles)
                .HasForeignKey(d => d.CitedArticleId)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_ArticleCitation_CitedArticle");

            entity.HasOne(d => d.CitingArticle).WithMany(p => p.ArticleCitationCitingArticles)
                .HasForeignKey(d => d.CitingArticleId)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_ArticleCitation_CitingArticle");
        });

        modelBuilder.Entity<ArticlePageRange>(entity =>
        {
            entity.HasKey(e => e.PageRangeId);
            entity.ToTable("ArticlePageRange", tb =>
            {
                tb.HasCheckConstraint(
                    "CK_ArticlePageRange_Pages",
                    "([pgStart] IS NULL AND [pgEnd] IS NULL) OR " +
                    "([pgStart] IS NOT NULL AND [pgEnd] IS NOT NULL " +
                    "AND [pgStart] > 0 AND [pgEnd] >= [pgStart])");

                tb.HasCheckConstraint(
                    "CK_ArticlePageRange_PdfPages",
                    "[PdfPageStart] > 0 AND [PdfPageEnd] >= [PdfPageStart]");
            });


            entity.HasIndex(e => e.Arid, "UQ_ArticlePageRange_arid").IsUnique();

            entity.Property(e => e.PageRangeId).HasColumnName("pageRangeId");
            entity.Property(e => e.Arid).HasColumnName("arid");
            entity.Property(e => e.PgEnd).HasColumnName("pgEnd");
            entity.Property(e => e.PgStart).HasColumnName("pgStart");
            entity.Property(e => e.PdfPageStart).IsRequired();
            entity.Property(e => e.PdfPageEnd).IsRequired();

            entity.HasOne(d => d.Ar).WithOne(p => p.ArticlePageRange)
                .HasForeignKey<ArticlePageRange>(d => d.Arid)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_ArticlePageRange_Article");
        });

        modelBuilder.Entity<ArticleReference>(entity =>
        {
            entity.ToTable("ArticleReference", tb => tb.HasTrigger("TR_ArticleReference_UpdateAuthorCount"));

            entity.HasIndex(e => e.Arid, "IX_ArticleReference_arid");

            entity.HasIndex(e => new { e.Aid, e.Arid }, "UQ_ArticleReference_Author_Article").IsUnique();

            entity.Property(e => e.Id).HasColumnName("id");
            entity.Property(e => e.Aid).HasColumnName("aid");
            entity.Property(e => e.Arid).HasColumnName("arid");

            entity.HasOne(d => d.AidNavigation).WithMany(p => p.ArticleReferences)
                .HasForeignKey(d => d.Aid)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_ArticleReference_Author");

            entity.HasOne(d => d.Ar).WithMany(p => p.ArticleReferences)
                .HasForeignKey(d => d.Arid)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_ArticleReference_Article");
        });

        modelBuilder.Entity<Author>(entity =>
        {
            entity.HasKey(e => e.Aid);

            entity.ToTable("Author");

            entity.HasIndex(e => e.NormalizedName, "IX_Author_NormalizedName");

            entity.Property(e => e.Aid).HasColumnName("aid");
            entity.Property(e => e.Name).HasMaxLength(150);
            entity.Property(e => e.NormalizedName).HasMaxLength(150);
            entity.Property(e => e.CitationCount).HasDefaultValue(0);
        });

        modelBuilder.Entity<AuthorArticle>(entity =>
        {
            entity.ToTable("AuthorArticle", tb =>
{
    tb.HasCheckConstraint(
        "CK_AuthorArticle_AuthorOrder",
        "[AuthorOrder] > 0");
});

            entity.HasIndex(e => new { e.Aid, e.Arid }, "UQ_AuthorArticle_Author_Article").IsUnique();
            entity.HasIndex(
                e => new { e.Arid, e.AuthorOrder },
                "UQ_AuthorArticle_Article_AuthorOrder")
                .IsUnique();

            entity.Property(e => e.Id).HasColumnName("id");
            entity.Property(e => e.Aid).HasColumnName("aid");
            entity.Property(e => e.Arid).HasColumnName("arid");

            entity.HasOne(d => d.AidNavigation).WithMany(p => p.AuthorArticles)
                .HasForeignKey(d => d.Aid)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_AuthorArticle_Author");

            entity.HasOne(d => d.Ar).WithMany(p => p.AuthorArticles)
                .HasForeignKey(d => d.Arid)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_AuthorArticle_Article");
        });

        modelBuilder.Entity<Magazine>(entity =>
        {
            entity.HasKey(e => e.Mid);

            entity.ToTable("Magazine");

            entity.Property(e => e.Mid).HasColumnName("mid");
            entity.Property(e => e.Editor).HasMaxLength(150);
            entity.Property(e => e.Name).HasMaxLength(255);
            entity.Property(e => e.PdfFilePath).HasMaxLength(500);
            entity.Property(e => e.Publisher).HasMaxLength(150);
        });

        modelBuilder.Entity<MissedReference>(entity =>
        {
            entity.HasKey(e => e.MissedId);

            entity.HasIndex(e => e.NormalizedAuthorName, "IX_MissedReferences_NormalizedAuthorName");

            entity.Property(e => e.MissedId).HasColumnName("missedId");
            entity.Property(e => e.Arid).HasColumnName("arid");
            entity.Property(e => e.NormalizedAuthorName).HasMaxLength(150);
            entity.Property(e => e.Pfrom).HasColumnName("PFrom");
            entity.Property(e => e.Pto).HasColumnName("PTo");
            entity.Property(e => e.ReferredAuthorName).HasMaxLength(150);
            entity.Property(e => e.Title).HasMaxLength(500);

            entity.HasOne(d => d.Ar).WithMany(p => p.MissedReferences)
                .HasForeignKey(d => d.Arid)
                .OnDelete(DeleteBehavior.ClientSetNull)
                .HasConstraintName("FK_MissedReferences_Article");
        });

        modelBuilder.Entity<User>(entity =>
        {
            entity.HasIndex(e => e.Email, "UQ_Users_Email").IsUnique();

            entity.Property(e => e.UserId).HasColumnName("UserID");
            entity.Property(e => e.Email).HasMaxLength(150);
            entity.Property(e => e.FullName).HasMaxLength(150);
            entity.Property(e => e.PasswordHash).HasMaxLength(255);
            entity.Property(e => e.Role).HasMaxLength(20);
        });

        modelBuilder.Entity<Department>(entity =>
        {
            entity.HasKey(e => e.DepartmentId);

            entity.ToTable("Department");

            entity.HasIndex(e => e.Name, "UQ_Department_Name")
            .IsUnique();

            entity.Property(e => e.Name)
            .IsRequired()
            .HasMaxLength(150);
        });

        modelBuilder.Entity<Area>(entity =>
        {
            entity.HasKey(e => e.AreaId);

            entity.ToTable("Area");

            entity.HasIndex(e => new { e.DepartmentId, e.Name },
            "UQ_Area_Department_Name")
            .IsUnique();

            entity.Property(e => e.Name)
            .IsRequired()
            .HasMaxLength(150);

            entity.HasOne(d => d.Department)
            .WithMany(p => p.Areas)
            .HasForeignKey(d => d.DepartmentId)
            .OnDelete(DeleteBehavior.NoAction)
            .HasConstraintName("FK_Area_Department");
        });

        OnModelCreatingPartial(modelBuilder);
    }

    partial void OnModelCreatingPartial(ModelBuilder modelBuilder);
}
