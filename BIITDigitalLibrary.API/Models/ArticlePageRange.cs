using System;
using System.Collections.Generic;

namespace BIITDigitalLibrary.API.Models;

public partial class ArticlePageRange
{
    public int PageRangeId { get; set; }

    public int Arid { get; set; }

    public int PgStart { get; set; }

    public int PgEnd { get; set; }

    public virtual Article Ar { get; set; } = null!;
}
