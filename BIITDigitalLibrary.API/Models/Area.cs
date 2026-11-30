
namespace BIITDigitalLibrary.API.Models;

public partial class Area
{
    public int AreaId { get; set; }

    public int DepartmentId { get; set; }

    public string Name { get; set; } = null!;

    public virtual Department Department { get; set; } = null!;

    public virtual ICollection<Article> Articles { get; set; }
        = new List<Article>();
}
