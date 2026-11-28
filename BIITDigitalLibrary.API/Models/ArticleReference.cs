using System;
using System.Collections.Generic;

namespace BIITDigitalLibrary.API.Models;

public partial class ArticleReference
{
    public int Id { get; set; }

    public int Aid { get; set; }

    public int Arid { get; set; }

    public virtual Author AidNavigation { get; set; } = null!;

    public virtual Article Ar { get; set; } = null!;
}
