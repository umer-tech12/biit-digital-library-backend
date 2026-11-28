using System;
using System.Collections.Generic;

namespace BIITDigitalLibrary.API.Models;

public partial class Magazine
{
    public int Mid { get; set; }

    public string Name { get; set; } = null!;

    public int? Volume { get; set; }

    public int? Issue { get; set; }

    public string? Editor { get; set; }

    public string? Publisher { get; set; }

    public int? Year { get; set; }

    public string? PdfFilePath { get; set; }

    public virtual ICollection<Article> Articles { get; set; } = new List<Article>();
}
