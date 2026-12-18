"""Repeatable acceptance checks against the exact CACM July 2024 fixture."""
import argparse
import json
import tempfile
from pathlib import Path

import pymupdf
import parser_candidate_v19 as v19

FIXTURE_HASH = "6fa1ea8f1cc4c4e40364a23566f1cceb19403654f301b895ceb0c6083c8a4690"


def check(label, condition):
    if not condition:
        raise AssertionError(label)
    print("PASS:", label)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--baseline", type=Path, default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    args = ap.parse_args()

    check("Exact July 2024 CACM fixture", v19.sha256_file(args.pdf) == FIXTURE_HASH)
    check("Audited V18.1 Git blob", v19.git_blob_hash(args.baseline) == v19.BASELINE_BLOB)

    check("Grouped marker grammar", v19.parse_numbers("4,7,18,29") == [4,7,18,29])
    check("Range grammar", v19.parse_numbers("1–3, 5") == [1,2,3,5])
    check("Duplicate labels counted once within marker", v19.parse_numbers("6,6") == [6])
    check("Invalid or unbounded ranges rejected", all(v19.parse_numbers(s) is None for s in ("−1", "2–1", "1–999", "0", "7,", "3.14", "A1", "2x")))
    check("Variable superscript flagged", v19.math_context("matrix A", "B", {"font": "Arnhem-BlondItalic", "text":"A"}, "2"))
    check("Normal prose passes context check", not v19.math_context("See Kelly", "), which", {"font":"Arnhem-Blond", "text":"See Kelly"}, "6"))

    baseline = v19.load_baseline(args.baseline).parse_magazine_pdf(str(args.pdf))
    snapshot = json.loads(json.dumps(baseline, ensure_ascii=False))
    results = v19.add_analysis(baseline, args.pdf, args.baseline)
    extra = results.pop("InTextCitationAnalysis")
    check("All original JSON fields and values unchanged", results == snapshot and baseline == snapshot)
    check("Original article, author and reference totals", len(results["Articles"]) == 18 and sum(len(a["Authors"]) for a in results["Articles"]) == 27 and sum(len(a["ArticleReferences"]) for a in results["Articles"]) == 198)

    article = next(a for a in extra["Articles"] if a["Title"].startswith("Visualizing Progress in Broadening Participation"))
    six = [m for m in article["Markers"] if m["PdfPage"] == 54 and m["RawMarker"] == "6"]
    check("Kelly reference 6: three page 54 markers", len(six) == 3)
    check("Three separate marker identifiers and coordinates", len({m["MarkerId"] for m in six}) == len({tuple(m["BBox"]) for m in six}) == 3)
    check("Three candidate mentions, each resolved to same reference", all(m["ReviewStatus"] == "mapped_candidate" and m["ReferenceTargets"] == [{"ReferenceNumber":6,"ReferenceIndex":5,"Resolution":"unique_local_reference"}] for m in six))
    check("Reference 6 total in article is three", article["MappedCandidateMentionsByReference"]["6"] == 3)
    original_ref = results["Articles"][article["ArticleIndex"]]["ArticleReferences"][5]
    check("Local reference 6 is the Kelly bibliography entry", original_ref["ref_no"] == 6 and "ethnic diversity" in original_ref["Title"].lower())
    check("No citation marker taken from page 57 bibliography", not any(m["PdfPage"] == 57 for m in article["Markers"]))

    group_article = next(a for a in extra["Articles"] if a["Title"].startswith("Adopting and Sustaining Microservice"))
    group = [m for m in group_article["Markers"] if m["PdfPage"] == 37 and m["RawMarker"] == "4,7,18,29"]
    check("One grouped marker maps to four local references", len(group) == 1 and group[0]["ReviewStatus"] == "mapped_candidate" and [t["ReferenceNumber"] for t in group[0]["ReferenceTargets"]] == [4,7,18,29])
    math_article = next(a for a in extra["Articles"] if a["Title"].startswith("Solving Sparse Linear Systems"))
    math_two = [m for m in math_article["Markers"] if m["PdfPage"] == 86 and m["RawMarker"] == "2"]
    check("Two page 86 exponent candidates withheld from mapped counts", len(math_two) == 2 and all(m["ReviewStatus"] == "needs_review" for m in math_two))
    check("No markers from page 88 bibliography", not any(m["PdfPage"] == 88 for m in math_article["Markers"]))

    all_markers = [m for a in extra["Articles"] for m in a["Markers"]]
    counts = extra["Summary"]
    check("Marker summary agrees with records", counts["DetectedMarkers"] == len(all_markers) and counts["MappedCandidateMarkers"] + counts["NeedsReviewMarkers"] == len(all_markers))
    check("All marker IDs distinct", len({m["MarkerId"] for m in all_markers}) == len(all_markers))
    with pymupdf.open(args.pdf) as doc:
        check("All marker boxes in physical page bounds", all(
            pymupdf.Rect(0, 0, m["PageGeometry"]["PageWidth"], m["PageGeometry"]["PageHeight"]).contains(pymupdf.Rect(m["BBox"])) and 1 <= m["PdfPage"] <= len(doc)
            for m in all_markers
        ))
        check("Page 54 rectangles contain digit 6", all("6" in doc[53].get_textbox(pymupdf.Rect(m["BBox"]) + (-0.5,-0.5,0.5,0.5)) for m in six))
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / "highlighted.pdf"
        v19.write_highlight_pdf(args.pdf, copy, extra)
        with pymupdf.open(copy) as doc:
            annotations = [a for a in doc[53].annots() if a.info.get("title") == "V19 unverified citation candidate"]
            check("Page 54 PDF annotation count matches detected markers", len(annotations) == sum(m["PdfPage"] == 54 for m in all_markers))
            check("Three Kelly markers have red annotations", sum("6 | mapped_candidate" == a.info.get("content") for a in annotations) == 3)
        check("Original PDF unchanged after annotation", v19.sha256_file(args.pdf) == FIXTURE_HASH)
    # The previous metadata structure is used by downstream APIs. Unsupported
    # publication detection must not fabricate results.
    other = dict(snapshot, Magazine=dict(snapshot["Magazine"], Name="IEEE Transactions on Test"))
    skipped = v19.add_analysis(other, args.pdf, args.baseline)["InTextCitationAnalysis"]
    check("Unsupported publication returns no candidates", skipped["Status"] == "unsupported_publication" and skipped["Summary"]["DetectedMarkers"] == 0)
    print("SUMMARY:", json.dumps(counts, sort_keys=True))
    print("PASS: V19 pilot acceptance checks. Human review remains required.")


if __name__ == "__main__":
    main()
