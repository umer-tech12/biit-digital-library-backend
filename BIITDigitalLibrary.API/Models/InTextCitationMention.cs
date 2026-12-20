namespace BIITDigitalLibrary.API.Models;

// One source label within a marker, e.g. [2, 5] is one marker and two mentions.
public sealed class InTextCitationMention
{
    public long MentionId { get; set; }
    public long MarkerId { get; set; }
    // Required by both composite foreign keys; cross-article links are invalid.
    public int SourceArticleId { get; set; }
    public int MentionOrder { get; set; } // 1-based
    public string SourceReferenceLabel { get; set; } = null!;
    // Parser provenance only. Never use an array index as a database ID.
    public int? ParserReferenceIndex { get; set; }
    public int? ParserReferenceNumber { get; set; }
    public string ParserResolution { get; set; } = null!;
    public int? BibliographicReferenceId { get; set; }
    public string ReviewStatus { get; set; } = "Pending";

    public InTextCitationMarker Marker { get; set; } = null!;
    public BibliographicReference? BibliographicReference { get; set; }
}
