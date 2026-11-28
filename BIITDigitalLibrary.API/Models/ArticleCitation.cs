using System;
using System.Collections.Generic;

namespace BIITDigitalLibrary.API.Models;

public partial class ArticleCitation
{
    public int ArticleCitationId { get; set; }

    public int CitingArticleId { get; set; }

    public int CitedArticleId { get; set; }

    public virtual Article CitedArticle { get; set; } = null!;

    public virtual Article CitingArticle { get; set; } = null!;
}
