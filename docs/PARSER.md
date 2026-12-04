# BIIT Digital Library - Python Parser Documentation

## 1. Document Status

Date: 28 November 2026

This document records the existing Python parser,
previous audit findings, identified limitations
and proposed improvements.

The parser is operational but its extraction
accuracy requires significant improvement.

## 2. Parser Purpose

The Python parser extracts structured academic
information from uploaded PDF publications.

Its responsibilities include:

- Magazine metadata extraction.
- Article identification.
- Article title extraction.
- Author extraction.
- Physical PDF page range identification.
- Bibliographic reference extraction.
- Referenced author extraction.
- Reference title extraction.
- Publication year extraction.
- Reference page range extraction.
- Structured JSON generation.

The parser performs extraction.

Reference verification, matching, citation counting
and database persistence are backend responsibilities.

## 3. Technology Stack

Programming Language:

- Python

Primary PDF Processing Library:

- PyMuPDF

Supporting Python modules:

- re
- unicodedata
- json
- os
- argparse

The existing parser uses rule-based extraction
and document layout heuristics.

It is not a trained machine learning or AI model.

## 4. Existing Parser Location

    BIITDigitalLibrary.API/
      PythonParser/
        parser.py
        parsed_output.json

The parser source contains approximately 626 lines
in the original backend baseline.

The generated JSON output is excluded from Git.

## 5. Existing Parser Functions

### Text Processing

- normalize_text
- clean_inline
- smart_title_case

Purpose:

Normalize extracted text and improve its
consistency before further processing.

### PDF Layout Processing

- get_sorted_page_blocks
- get_column_ordered_text

Purpose:

Identify and arrange PDF text blocks according
to document reading order and column layout.

### Magazine Metadata Extraction

- extract_magazine_metadata

Purpose:

Extract parent publication information such as
name, volume, issue, publisher and year.

### Author Processing

- is_valid_person_name
- parse_author_line
- split_referred_authors

Purpose:

Identify and separate potential author names.

### Article Identification

- extract_title_and_authors

Purpose:

Identify article titles and associated authors
using document layout and text characteristics.

### Reference Processing

- clean_reference_section_text
- parse_single_reference
- parse_references_block

Purpose:

Identify reference sections and extract individual
bibliographic reference information.

### Main Processing

- parse_magazine_pdf
- main

Purpose:

Coordinate PDF processing and generate
structured JSON output.

## 6. Existing Parsing Workflow

    Original Academic PDF
             |
    Open PDF using PyMuPDF
             |
    Extract Magazine Metadata
             |
    Analyze Document Layout
             |
    Identify Article Boundaries
             |
    Extract Titles and Authors
             |
    Identify Reference Sections
             |
    Extract Individual References
             |
    Generate Structured JSON

The current parser relies on PDF text content,
font characteristics, text positioning,
regular expressions and layout-specific rules.

## 7. Backend Integration

Existing endpoint:

POST /api/Parsing/upload

Current integration workflow:

1. ASP.NET Core receives an uploaded PDF.
2. The backend validates the file extension.
3. The backend creates a temporary PDF file.
4. The backend executes the Python parser.
5. Python extracts academic information.
6. Python generates parsed_output.json.
7. The backend reads the generated JSON.
8. The API returns extraction results.
9. The temporary uploaded PDF is deleted.

The current workflow does not automatically
persist verified academic records in SQL Server.

## 8. Existing JSON Structure

Root properties:

- Magazine
- TotalArticlesExtracted
- Articles

Magazine properties:

- Name
- Volume
- Issue
- Editor
- Publisher
- Year

Article properties:

- Title
- PFrom
- PTo
- Authors
- ArticleReferences

Reference properties:

- ref_no
- ReferredAuthors
- Title
- Year
- PFrom
- PTo

Article PFrom and PTo currently represent
one-based physical PDF page numbers.

Reference PFrom and PTo represent extracted
bibliographic page range information.

These two types of page numbers must not
be treated as equivalent.

## 9. Existing Document Collection

The project has access to more than 200
academic magazine PDFs.

Approximately 99 magazines with similar
document layouts were previously processed.

Processing a PDF successfully does not
establish that its extracted data is accurate.

The extraction accuracy of the complete
collection has not yet been established.

Support for multiple publishers and document
layouts requires further validation.

## 10. Previous Parser Evaluation

### Tested Publication

Original filename:

2025_11_1.pdf

Publication:

IEEE Transactions on Knowledge and Data Engineering

Volume: 37
Issue: 11
Year: 2025

Total physical PDF pages: 479

### Observed Parser Output

| Metric | Result |
|---|---|
| Extracted articles | 33 |
| Extracted article author entries | 41 |
| Extracted references | 1883 |
| Referenced author entries | 6083 |
| References without extracted authors | 27 |
| References without extracted year | 3 |
| References without page ranges | 448 |
| References containing et al. | 324 |
| Reversed reference page ranges | 3 |

These figures describe the observed output
of one tested publication.

Missing page ranges are not automatically
errors because some reference types do not
contain conventional page ranges.

### Backend Integration Verification

The same magazine was uploaded through Swagger.

The parsing endpoint returned HTTP 200
and reproduced the observed aggregate
extraction results.

This verifies parser integration, not
complete bibliographic accuracy.

## 11. Author Extraction Accuracy

The first article of the tested magazine is:

A Knowledge-Guided Pre-Training Temporal Data
Analysis Foundation Model for Urban Computing

Verified original author sequence:

1. Haochen Shi
2. Shengdong Du
3. Yan Yang
4. Junbo Zhang
5. Tianrui Li
6. Yu Zheng

Existing parser output:

- Junbo Zhang

Actual authors: 6
Correctly extracted authors: 1
Missing authors: 5

Author extraction recall for this article:

1 / 6 x 100 = 16.67%

This demonstrates a significant author
extraction problem in the tested article.

This result must not be presented as the
overall accuracy of the complete parser.

## 12. Reference Extraction Issues

Previous inspection identified:

- Missing numbered references.
- Incomplete referenced author lists.
- Missing publication years.
- Reversed page ranges.
- Incorrect word joining.
- Broken words caused by PDF line breaks.
- Potential duplicate reference titles.
- Incomplete bibliographic metadata.

For the first article of the tested magazine:

- Original numbered references: 76
- Extracted references: 72
- Missing references: 1 through 4

Reference-number coverage:

72 / 76 x 100 = 94.74%

This measures numbered reference coverage,
not complete reference metadata accuracy.

A full verified reference-level evaluation
is required before reporting overall accuracy.

## 13. Physical and Printed Page Numbers

The existing parser extracts physical PDF pages.

Academic publications may use printed page
numbers that differ from physical PDF pages.

Verified example from the tested magazine:

| Page Type | Start | End |
|---|---|---|
| Physical PDF pages | 1 | 13 |
| Printed publication pages | 6259 | 6271 |

Physical PDF pages are required for automatic
navigation inside the integrated PDF reader.

Printed publication pages are required for
accurate bibliographic reference formatting.

The parser must preserve these values separately.

A fixed page offset must not be assumed
for every academic publication.

## 14. Existing Parser Limitations

### 14.1 Layout Dependency

The parser relies on document layout rules,
font sizes and text positioning.

Different publishers may use different
article layouts and reference formats.

Existing extraction rules require testing
against multiple document layouts.

### 14.2 Author Identification

Current author validation rules may reject
valid academic author names.

Existing limits on extracted author lists
can result in incomplete authorship data.

Author order must also be preserved.

### 14.3 Article Identification

Title identification relies on font size,
positioning and layout characteristics.

Incorrect titles or fallback titles must
not automatically become verified records.

### 14.4 Reference Identification

Current reference extraction relies heavily
on numbered reference patterns and reference
section headings.

References spanning multiple pages or using
different citation styles require further testing.

### 14.5 Incomplete Reference Metadata

The existing output does not preserve all
bibliographic fields required for reliable
reference matching and APA 7 formatting.

Potential missing information includes:

- Original raw reference text.
- DOI.
- Journal or publication name.
- Volume and issue.
- Complete referenced author sequence.

### 14.6 Scanned PDF Support

The existing parser relies on extractable
PDF text.

OCR-based processing is not currently
implemented.

Scanned PDF support requires separate
scope approval and technical evaluation.

### 14.7 Hardcoded Metadata and Fallbacks

Existing publication identification rules
include predefined publication names.

Fallback metadata may not represent
the actual academic publication.

Unknown information must remain unknown
or be flagged for librarian verification.

### 14.8 Machine-Specific Configuration

The parser contains a machine-specific
sample PDF directory.

The backend also contains hardcoded
parser and output file paths.

These paths require portable configuration.

### 14.9 Shared Output File

The current parser uses parsed_output.json
as a shared output file.

Simultaneous parsing requests may interfere
with each other's output.

Each parsing operation should have an
independent output location.

### 14.10 No Verified Database Persistence

The parser extracts and returns information.

It does not independently perform:

- Verified author identity matching.
- Verified article matching.
- Librarian confirmation.
- Citation relationship creation.
- SQL Server data persistence.

These responsibilities belong to the
common backend workflow.

## 15. Proposed Parser Improvements

### Priority 1 - Extraction Correctness

- Improve article author extraction.
- Preserve original author order.
- Improve reference section identification.
- Recover missing numbered references.
- Handle references spanning multiple pages.
- Improve text normalization.
- Validate extracted page ranges.

### Priority 2 - Metadata Completeness

- Extract printed publication page numbers.
- Preserve physical PDF page numbers.
- Preserve original raw reference text.
- Extract DOI where available.
- Extract journal or publication names.
- Extract volume and issue where available.
- Preserve complete referenced author lists.
- Avoid fabricated fallback metadata.

### Priority 3 - Multiple Layout Support

- Test different academic publishers.
- Test single-column layouts.
- Test double-column layouts.
- Test other available document layouts.
- Test different reference styles.
- Identify unsupported document formats.

### Priority 4 - Backend Integration

- Replace machine-specific parser paths.
- Use independent output files per request.
- Introduce controlled execution timeouts.
- Improve parser error reporting.
- Validate generated JSON.
- Preserve original uploaded PDFs.
- Support librarian review and correction.

### Priority 5 - Maintainability

- Preserve reusable existing parser functions.
- Separate responsibilities where justified.
- Introduce meaningful function documentation.
- Maintain reproducible test cases.
- Avoid unnecessary complete rewrites.

## 16. Proposed Parser Organization

The existing parser should be improved
incrementally.

Possible future organization:

    PythonParser/
      parser.py
      extractors/
      layouts/
      utils/
      tests/
      requirements.txt

This structure is provisional.

Additional modules should only be created
when they improve readability, testing
or maintainability.

## 17. Ground Truth Dataset

Select four to five real academic magazines
provided for the FYP.

Manually verify:

- Magazine metadata.
- Article titles.
- Complete author lists.
- Original author order.
- Physical PDF page ranges.
- Printed publication page ranges.
- Reference numbers.
- Referenced authors.
- Reference titles.
- Publication years.
- DOI values where available.

The manually verified dataset will serve
as ground truth for parser evaluation.

Parser-generated output must not be used
as its own ground truth.

## 18. Parser Accuracy Evaluation

### Precision

Precision measures how many extracted
items are correct.

Precision = TP / (TP + FP)

### Recall

Recall measures how many expected
items were successfully extracted.

Recall = TP / (TP + FN)

### F1 Score

F1 combines precision and recall.

F1 = 2 x Precision x Recall
     / (Precision + Recall)

Where:

- TP: True Positives.
- FP: False Positives.
- FN: False Negatives.

Evaluation must distinguish between:

- Article detection accuracy.
- Article title accuracy.
- Author extraction accuracy.
- Author sequence accuracy.
- Reference detection accuracy.
- Reference metadata accuracy.
- Printed page accuracy.
- Physical page accuracy.

Matching criteria must be defined before
calculating these metrics.

Successful execution and HTTP 200 responses
must not be presented as extraction accuracy.

## 19. Reference Matching Responsibilities

The parser must preserve extracted
bibliographic information.

The backend will perform:

1. Metadata normalization.
2. Candidate publication identification.
3. Author identity verification.
4. Title and publication year comparison.
5. DOI comparison where available.
6. Librarian review coordination.
7. Match confirmation or rejection.
8. Verified database persistence.
9. Citation relationship creation.

Matching must not rely exclusively
on author names.

Uncertain references must remain
available for review.

## 20. APA 7 Requirements

The parser must preserve sufficient
verified metadata for APA 7 formatting.

Important requirements:

- Accurate author names.
- Original author order.
- Accurate publication year.
- Accurate article title.
- Accurate publication name.
- Volume and issue where applicable.
- Printed publication page ranges.
- DOI where available.

The common backend should generate
consistent APA 7 reference and in-text
citation formatting for all frontends.

Missing metadata must not be invented.

## 21. Parser Testing Strategy

Required test categories:

- Valid academic PDF.
- Empty PDF upload.
- Invalid file extension.
- Invalid PDF content.
- Different publication layouts.
- Multiple authors.
- References spanning multiple pages.
- Missing reference metadata.
- Duplicate reference numbers.
- Reversed page ranges.
- Printed and physical page differences.
- Unsupported or scanned documents.
- Simultaneous parsing requests.
- Parser execution failure.
- JSON output validation.

Existing successful integration tests
must remain reproducible after changes.

## 22. Parser Development Rules

- Preserve the original parser baseline.
- Understand existing extraction rules.
- Improve one responsibility at a time.
- Test against manually verified records.
- Compare results before and after changes.
- Never invent academic information.
- Preserve uncertain extracted information.
- Document unsupported layouts.
- Avoid unsupported accuracy claims.
- Maintain compatibility with the backend.
- Update API contracts when output changes.
- Commit tested improvements incrementally.

## 23. Current Development Status

Completed:

- Existing parser source inspection.
- Existing JSON structure inspection.
- Original PDF identification.
- Sample author extraction comparison.
- Reference extraction issue identification.
- Printed and physical page comparison.
- Backend parsing integration verification.
- Original parser source backup.
- Git baseline commit.

Pending:

- Complete ground truth dataset.
- Full extraction accuracy evaluation.
- Author extraction improvements.
- Reference extraction improvements.
- Printed page extraction.
- Complete reference metadata extraction.
- Multiple layout validation.
- Independent parsing output files.
- Portable parser configuration.
- Librarian review integration.
- Verified database persistence.

The existing parser is a functional extraction
baseline, not a fully validated academic
reference extraction system.

## 24. Backend Parser Reliability Improvements - 4 December 2026

### Implementation Status

Backend parser reliability improvements implemented and basic runtime verification completed.

### Completed Improvements

- Replaced hardcoded backend parser paths with configurable settings.
- Configured Python executable and relative parser script path.
- Introduced independent temporary files for each parsing request.
- Removed backend dependency on the shared parsed_output.json file.
- Configured a parser execution timeout of 480 seconds.
- Improved Python process execution and error handling.
- Implemented PDF extension and file signature validation.
- Implemented temporary file cleanup.
- Preserved the existing Python extraction algorithm and JSON response structure.

### Configuration

- Python executable: python
- Python script: PythonParser/parser.py
- Execution timeout: 480 seconds
- API endpoint: POST /api/Parsing/upload

### Verified Runtime Results

| Test | Result |
|---|---|
| Backend compilation | Passed |
| Valid magazine PDF upload | HTTP 200 |
| Articles extracted | 33 |
| Invalid file extension | HTTP 400 |
| Invalid PDF signature | HTTP 400 |
| Temporary directory cleanup | Passed |
| SQL Server connectivity | Passed |

### Remaining Limitations

- Author extraction accuracy requires improvement.
- Reference extraction accuracy requires improvement.
- Complete JSON baseline comparison remains pending.
- Concurrent parsing requests require dedicated testing.
- Timeout enforcement requires dedicated runtime testing.
- Multiple document layouts require validation.
- Permanent PDF storage is not implemented.
- Verified academic record persistence is not implemented.
- Librarian review and reference matching integration remain pending.

These improvements address backend execution reliability, not the overall accuracy of the Python extraction algorithm.