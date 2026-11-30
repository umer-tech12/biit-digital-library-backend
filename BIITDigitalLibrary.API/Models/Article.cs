using System;
using System.Collections.Generic;

namespace BIITDigitalLibrary.API.Models;

public partial class Article
{
    public int Arid { get; set; }

    public int Mid { get; set; }

    public string Title { get; set; } = null!;

    public string? Topic { get; set; }

    public string? DOI { get; set; }

    public int? AreaId { get; set; }

    public int CitationCount { get; set; }

    public virtual ICollection<ArticleCitation> ArticleCitationCitedArticles { get; set; } = new List<ArticleCitation>();

    public virtual ICollection<ArticleCitation> ArticleCitationCitingArticles { get; set; } = new List<ArticleCitation>();

    public virtual ArticlePageRange? ArticlePageRange { get; set; }

    public virtual ICollection<ArticleReference> ArticleReferences { get; set; } = new List<ArticleReference>();

    public virtual ICollection<AuthorArticle> AuthorArticles { get; set; } = new List<AuthorArticle>();

    public virtual Magazine MidNavigation { get; set; } = null!;

    public virtual Area? Area { get; set; }

    public virtual ICollection<MissedReference> MissedReferences { get; set; } = new List<MissedReference>();

    public virtual ICollection<BibliographicReference> SourceReferences
    { get; set; } = new List<BibliographicReference>();

    public virtual ICollection<BibliographicReference> MatchedReferences
    { get; set; } = new List<BibliographicReference>();

}
