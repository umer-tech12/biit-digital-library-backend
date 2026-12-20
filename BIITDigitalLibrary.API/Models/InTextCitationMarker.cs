namespace BIITDigitalLibrary.API.Models;

// A physical citation occurrence. Parser evidence is not librarian approval.
public sealed class InTextCitationMarker
{
    public long MarkerId { get; set; }
    public int SourceArticleId { get; set; }
    public string ParserMarkerId { get; set; } = null!;
    public string ParserVersion { get; set; } = null!;
    public string PdfSha256 { get; set; } = null!;
    public int PdfPage { get; set; } // physical, 1-based
    public string RawMarker { get; set; } = null!;
    public string Style { get; set; } = null!;
    public string CoordinateSystem { get; set; } = "pymupdf-unrotated-page-points";
    public decimal X0 { get; set; }
    public decimal Y0 { get; set; }
    public decimal X1 { get; set; }
    public decimal Y1 { get; set; }
    public decimal PageWidth { get; set; }
    public decimal PageHeight { get; set; }
    public int Rotation { get; set; }
    public decimal CropX0 { get; set; }
    public decimal CropY0 { get; set; }
    public decimal CropX1 { get; set; }
    public decimal CropY1 { get; set; }

    // Keep the original parser classification and reasons even after review.
    public string CandidateStatus { get; set; } = null!;
    public string ReviewReasonsJson { get; set; } = "[]";
    public string ReviewStatus { get; set; } = "Pending";

    public Article SourceArticle { get; set; } = null!;
    public ICollection<InTextCitationMention> Mentions { get; set; }
        = new List<InTextCitationMention>();
}
