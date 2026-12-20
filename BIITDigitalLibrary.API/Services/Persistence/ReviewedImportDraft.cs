namespace BIITDigitalLibrary.API.Services.Persistence;

// Internal server-side contract. NOT an HTTP request DTO; no endpoint is exposed.
// The caller must establish the librarian's review and independently verify the stored PDF.
internal sealed record StoredPdfEvidence(string StorageKey, int PageCount);
internal sealed record ReviewedImportDraft(string Name, string? Publisher, string? Editor,
    int? Year, int? Volume, int? Issue, string DocumentType,
    StoredPdfEvidence Pdf, bool MetadataReviewed, bool ReviewCompleted,
    IReadOnlyList<ReviewedArticleDraft> Articles);
internal sealed record ReviewedArticleDraft(string Title, int PdfPageStart, int PdfPageEnd,
    string Status, IReadOnlyList<ReviewedAuthorDraft> Authors,
    IReadOnlyList<ReviewedReferenceDraft> References, int? OriginalIndex = null);
internal sealed record ReviewedAuthorDraft(string Name, int? VerifiedExistingAuthorId = null);
internal sealed record ReviewedReferenceDraft(int? ReferenceNumber, string? Title,
    IReadOnlyList<string> Authors, int? Year, int? PageFrom, int? PageTo, string Status, int? OriginalIndex = null);
internal sealed record ImportReceipt(int MagazineId, int Articles, int AuthorEntries, int References, int CitationMarkers = 0, int CitationMentions = 0,
    int LinkedCandidateMentions = 0);
