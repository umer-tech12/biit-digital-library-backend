using System;
using System.Collections.Generic;

namespace BIITDigitalLibrary.API.Models;

public partial class Author
{
    public int Aid { get; set; }

    public string Name { get; set; } = null!;

    public string? NormalizedName { get; set; }

    public int CitationCount { get; set; }

    public virtual ICollection<ArticleReference> ArticleReferences { get; set; } = new List<ArticleReference>();

    public virtual ICollection<AuthorArticle> AuthorArticles { get; set; } = new List<AuthorArticle>();

    public virtual ICollection<BibliographicReferenceAuthor>
        MatchedReferenceAuthors { get; set; }
        = new List<BibliographicReferenceAuthor>();

}
