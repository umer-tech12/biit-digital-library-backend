namespace BIITDigitalLibrary.API.Models;

public partial class BibliographicReference
{
    public int ReferenceId { get; set; }

    public int SourceArticleId { get; set; }

    public int? ReferenceNumber { get; set; }

    // Physical page position within the source PDF (1-based).
    public int? SourcePdfPage { get; set; }

    public string? RawReference { get; set; }

    public string? Title { get; set; }

    public int? Year { get; set; }

    public string? PublicationName { get; set; }

    public string? Volume { get; set; }

    public string? Issue { get; set; }

    public string? PageStart { get; set; }

    public string? PageEnd { get; set; }

    public string? DOI { get; set; }

    public int? MatchedArticleId { get; set; }

    public string ReviewStatus { get; set; } = "Pending";

    public virtual Article SourceArticle { get; set; } = null!;

    public virtual Article? MatchedArticle { get; set; }

    public virtual ICollection<BibliographicReferenceAuthor>
        ReferenceAuthors { get; set; }
        = new List<BibliographicReferenceAuthor>();
}
