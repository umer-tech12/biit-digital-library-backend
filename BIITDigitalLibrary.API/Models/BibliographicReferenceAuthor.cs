namespace BIITDigitalLibrary.API.Models;

public partial class BibliographicReferenceAuthor
{
    public int ReferenceAuthorId { get; set; }

    public int ReferenceId { get; set; }

    public string AuthorName { get; set; } = null!;

    public int AuthorOrder { get; set; }

    public int? MatchedAuthorId { get; set; }

    public virtual BibliographicReference Reference
        { get; set; } = null!;

    public virtual Author? MatchedAuthor { get; set; }
}
