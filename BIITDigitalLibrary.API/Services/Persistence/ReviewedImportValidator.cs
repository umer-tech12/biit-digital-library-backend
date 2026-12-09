using System.Text.RegularExpressions;

namespace BIITDigitalLibrary.API.Services.Persistence;

internal static class ReviewedImportValidator
{
    internal static IReadOnlyList<string> Validate(ReviewedImportDraft draft)
    {
        var errors = new List<string>();
        void Text(string? value, int max, string label, bool required = false)
        {
            if (required && string.IsNullOrWhiteSpace(value)) errors.Add(label + " is required.");
            if (value is not null && value.Trim().Length > max) errors.Add(label + $" exceeds {max} characters.");
        }
        void Year(int? value, string label)
        {
            if (value is int y && (y < 1000 || y > 9999)) errors.Add(label + " is invalid.");
        }
        bool ValidStatus(string status) => status is "Reviewed" or "Rejected";
        if (!draft.MetadataReviewed || !draft.ReviewCompleted) errors.Add("Completed librarian review is required.");
        // Current schema has no persisted document type. Limit this pilot to Magazine.
        if (draft.DocumentType != "Magazine") errors.Add("Only Magazine is supported by this persistence pilot.");
        Text(draft.Name, 255, "Publication name", true);
        Text(draft.Publisher, 150, "Publisher"); Text(draft.Editor, 150, "Editor");
        Year(draft.Year, "Publication year");
        if (draft.Volume is < 0 || draft.Issue is < 0) errors.Add("Volume and issue must be nonnegative.");
        if (draft.Pdf.PageCount < 1 || !Regex.IsMatch(draft.Pdf.StorageKey, @"\A[a-f0-9]{64}\.pdf\z"))
            errors.Add("Server-verified PDF storage key and page count are required.");
        if (!draft.Articles.Any(a => a.Status == "Reviewed")) errors.Add("At least one reviewed article is required.");
        var articleKeys = new HashSet<(string, int, int)>();
        for (var i = 0; i < draft.Articles.Count; i++)
        {
            var a = draft.Articles[i]; var label = $"Article {i + 1}";
            if (!ValidStatus(a.Status)) { errors.Add(label + " has unresolved review status."); continue; }
            if (a.Status == "Rejected") continue;
            Text(a.Title, 500, label + " title", true);
            if (a.PdfPageStart < 1 || a.PdfPageEnd < a.PdfPageStart || a.PdfPageEnd > draft.Pdf.PageCount)
                errors.Add(label + " physical PDF page range is invalid.");
            if (!articleKeys.Add((a.Title.Trim().ToUpperInvariant(), a.PdfPageStart, a.PdfPageEnd))) errors.Add(label + " duplicates a reviewed article.");
            if (a.Authors.Count == 0) errors.Add(label + " requires at least one author.");
            var ids = new HashSet<int>();
            foreach (var author in a.Authors)
            {
                Text(author.Name, 150, label + " author", true);
                if (author.VerifiedExistingAuthorId is int id && (id < 1 || !ids.Add(id))) errors.Add(label + " has an invalid or duplicate verified author ID.");
            }
            var numbers = new HashSet<int>();
            for (var j = 0; j < a.References.Count; j++)
            {
                var r = a.References[j]; var rl = $"{label}, reference {j + 1}";
                if (!ValidStatus(r.Status)) { errors.Add(rl + " has unresolved review status."); continue; }
                if (r.Status == "Rejected") continue;
                Text(r.Title, 1000, rl + " title"); Year(r.Year, rl + " year");
                if (r.ReferenceNumber is int n && (n < 1 || !numbers.Add(n))) errors.Add(rl + " number is invalid or duplicate.");
                if (r.PageFrom is <= 0 || r.PageTo is <= 0 || (r.PageFrom.HasValue && r.PageTo.HasValue && r.PageTo < r.PageFrom))
                    errors.Add(rl + " bibliographic page range is invalid.");
                if (string.IsNullOrWhiteSpace(r.Title) && !r.Authors.Any(x => !string.IsNullOrWhiteSpace(x))) errors.Add(rl + " requires bibliographic identity evidence.");
                foreach (var name in r.Authors) Text(name, 250, rl + " author", true);
            }
        }
        return errors;
    }
}
