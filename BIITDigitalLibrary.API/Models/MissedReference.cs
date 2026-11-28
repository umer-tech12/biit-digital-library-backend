using System;
using System.Collections.Generic;

namespace BIITDigitalLibrary.API.Models;

public partial class MissedReference
{
    public int MissedId { get; set; }

    public int Arid { get; set; }

    public string ReferredAuthorName { get; set; } = null!;

    public string? NormalizedAuthorName { get; set; }

    public string? Title { get; set; }

    public int? Year { get; set; }

    public int? Pfrom { get; set; }

    public int? Pto { get; set; }

    public virtual Article Ar { get; set; } = null!;
}
