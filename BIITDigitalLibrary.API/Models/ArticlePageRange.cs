
using System;
using System.Collections.Generic;

namespace BIITDigitalLibrary.API.Models;

public partial class ArticlePageRange
{
    public int PageRangeId { get; set; }

    public int Arid { get; set; }

    // Printed academic page numbers, when available.
    public int? PgStart { get; set; }

    public int? PgEnd { get; set; }

    // Physical page positions within the original PDF (1-based).
    public int PdfPageStart { get; set; }

    public int PdfPageEnd { get; set; }

    public virtual Article Ar { get; set; } = null!;
}
