
namespace BIITDigitalLibrary.API.Models;

public partial class Department
{
    public int DepartmentId { get; set; }

    public string Name { get; set; } = null!;

    public virtual ICollection<Area> Areas { get; set; }
        = new List<Area>();
}
