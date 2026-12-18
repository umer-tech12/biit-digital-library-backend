"""V19.0 pilot: add ACM numeric superscript citation candidates to V18.1.

Run independently. No database writes. Original V18.1 fields are unchanged.
Candidate links refer to bibliography entries within the same source article.
They are not confirmed citations of another library publication.
Tested on the July 2024 Communications of the ACM layout.
"""
import argparse
import collections
import hashlib
import importlib.util
import json
import math
import re
import unicodedata
from pathlib import Path

import pymupdf

VERSION = "19.0-acm-pilot"
BASELINE_BLOB = "61b20a53b8171e807533ff2aeea761c39a8d38ca"
PUBLICATION = "Communications of the ACM"
# The observed ACM layout uses Arnhem for article prose and Flama-Light
# (approximately 6.5 pt) for the bibliography. This is a scoped layout rule.
BODY_FONT = re.compile(r"^Arnhem-(?:Blond|Normal)(?:Italic)?$", re.I)
LABEL = re.compile(r"[1-9][0-9]{0,2}")
MAX_RANGE = 100
TEXT_FLAGS = pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES


def sha256_file(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git_blob_hash(path):
    # Windows Git checks out the original file with CRLF.
    content = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()


def load_baseline(path):
    spec = importlib.util.spec_from_file_location("biit_v18_1_baseline", str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def normalize_marker(text):
    return re.sub(r"[\s\u200b\ufeff]+", "", unicodedata.normalize("NFKC", text)).replace("–", "-").replace("—", "-").replace("−", "-")


def parse_numbers(text):
    """Strict numeric marker grammar, bounded positive ranges, order preserved."""
    token = normalize_marker(text)
    if not token or len(token) > 150:
        return None
    numbers = []
    for part in token.split(","):
        if LABEL.fullmatch(part):
            numbers.append(int(part))
        else:
            pieces = part.split("-")
            if len(pieces) != 2 or not all(LABEL.fullmatch(p) for p in pieces):
                return None
            lo, hi = map(int, pieces)
            if hi < lo or hi - lo + 1 > MAX_RANGE:
                return None
            numbers.extend(range(lo, hi + 1))
        if len(numbers) > MAX_RANGE:
            return None
    return list(dict.fromkeys(numbers))


def is_superscript(span):
    return bool(span["flags"] & 1)


def prose_span(span):
    return (
        not is_superscript(span)
        and bool(BODY_FONT.fullmatch(span["font"]))
        and 8 <= span["size"] <= 16
        and bool(re.search(r"[A-Za-z]{2}", span["text"]))
    )


def math_context(left, right, preceding, marker):
    """Conservative signals; an uncertain valid label still needs human review."""
    # Math in the sampled ACM layout uses zero-width separators between
    # variable glyphs and the superscript. Examine the immediate attachment.
    trimmed = left.rstrip()
    if re.search(r"[\u200b\u202f\u2009\u2005]\s*$", left):
        return True
    cleaned = re.sub(r"[\u200b\ufeff]", "", trimmed).rstrip()
    if not cleaned or re.search(r"(?:[=+*/×÷^|<≥≤∑√−]|\d)$", cleaned):
        return True
    # Standalone variables, including italic A or m.
    if re.search(r"(?:^|[^\w])[^\W\d_]$", cleaned, re.UNICODE):
        return True
    if preceding and (not BODY_FONT.fullmatch(preceding["font"]) or "Italic" in preceding["font"] and len(preceding["text"].strip()) <= 2):
        return True
    after = re.sub(r"^[\s\u200b\ufeff]+", "", right)
    if after and (after[0] in "=+*/×÷^|≤≥−" or re.match(r"^[\u0370-\u03ff]", after)):
        return True
    return False


def bbox_list(rect):
    return [round(v, 3) for v in rect]


def geometry(page):
    return {
        "CoordinateSystem": "pymupdf-unrotated-page-points",
        "PageWidth": round(page.rect.width if page.rotation in (0,180) else page.rect.height, 3),
        "PageHeight": round(page.rect.height if page.rotation in (0,180) else page.rect.width, 3),
        "Rotation": page.rotation,
        "CropBox": bbox_list(page.cropbox),
    }


def page_lines(page):
    for block in page.get_text("dict", flags=TEXT_FLAGS)["blocks"]:
        for line in block.get("lines", []):
            # Skip rotated content and narrow running headers/footers in this
            # layout. Keep reference and body lines on shared pages separate.
            if line.get("dir", (1, 0))[0] < 0.99:
                continue
            spans = line.get("spans", [])
            if not spans:
                continue
            if line["bbox"][1] < 25 or line["bbox"][3] > page.cropbox.height - 20:
                continue
            yield spans


def marker_groups(spans):
    i = 0
    while i < len(spans):
        if not is_superscript(spans[i]):
            i += 1
            continue
        start = i
        # Numerals and punctuation can be split across adjacent superscripts.
        # Keep the whole group so [1, 5] isn't misinterpreted as two locations.
        while i < len(spans) and is_superscript(spans[i]):
            i += 1
        group = spans[start:i]
        raw = "".join(s["text"] for s in group)
        refs = parse_numbers(raw)
        if refs:
            yield start, i, group, raw, refs


def analyze_page(page, article_index, ref_indices, pdf_hash):
    rows = []
    geom = geometry(page)
    for spans in page_lines(page):
        for start, end, group, raw, numbers in marker_groups(spans):
            # Do not treat superscripts in reference-list/caption fonts as
            # article citations. The surrounding prose rule is layout-specific.
            if not all(BODY_FONT.fullmatch(s["font"]) for s in group):
                continue
            normal = [s for s in spans if prose_span(s)]
            if not normal:
                continue
            typical_size = max(s["size"] for s in normal)
            if max(s["size"] for s in group) > typical_size * 0.8:
                continue
            bbox = pymupdf.Rect(group[0]["bbox"])
            for s in group[1:]:
                bbox |= pymupdf.Rect(s["bbox"])
            if bbox.is_empty or not all(math.isfinite(v) for v in bbox):
                continue
            left = "".join(s["text"] for s in spans[:start])
            right = "".join(s["text"] for s in spans[end:])
            preceding = next((s for s in reversed(spans[:start]) if re.sub(r"[\s\u200b\ufeff]", "", s["text"])), None)
            targets = []
            for n in numbers:
                matches = ref_indices.get(n, [])
                targets.append({
                    "ReferenceNumber": n,
                    "ReferenceIndex": matches[0] if len(matches) == 1 else None,
                    "Resolution": "unique_local_reference" if len(matches) == 1 else "ambiguous_local_reference" if matches else "missing_local_reference",
                })
            reasons = []
            if math_context(left, right, preceding, raw):
                reasons.append("possible_math_or_nonprose_superscript")
            if any(t["ReferenceIndex"] is None for t in targets):
                reasons.append("local_reference_not_unique_or_missing")
            status = "needs_review" if reasons else "mapped_candidate"
            identity = json.dumps([pdf_hash, article_index, page.number + 1, bbox_list(bbox), numbers], separators=(",", ":"))
            rows.append({
                "MarkerId": hashlib.sha256(identity.encode()).hexdigest()[:32],
                "PdfPage": page.number + 1,
                "RawMarker": raw,
                "Style": "numeric_superscript",
                "BBox": bbox_list(bbox),
                "PageGeometry": geom,
                "ReferenceTargets": targets,
                "ReviewStatus": status,
                "ReviewReasons": reasons,
            })
    # Deterministic order independent of extraction block order.
    return sorted({x["MarkerId"]: x for x in rows}.values(), key=lambda x: (x["PdfPage"], x["BBox"][1], x["BBox"][0], x["MarkerId"]))


def add_analysis(baseline, pdf_path, baseline_path):
    pdf_hash = sha256_file(pdf_path)
    baseline_blob = git_blob_hash(baseline_path)
    pub = baseline["Magazine"]["Name"]
    pilot = pub == PUBLICATION
    blocks = []
    totals = collections.Counter()
    with pymupdf.open(pdf_path) as doc:
        owners = collections.Counter()
        for article in baseline["Articles"]:
            lo, hi = article["PFrom"], article["PTo"]
            if 1 <= lo <= hi <= len(doc):
                owners.update(range(lo, hi + 1))
        for index, article in enumerate(baseline["Articles"]):
            lo, hi = article["PFrom"], article["PTo"]
            ref_indices = collections.defaultdict(list)
            for ri, ref in enumerate(article["ArticleReferences"]):
                n = ref.get("ref_no")
                if type(n) is int and n > 0:
                    ref_indices[n].append(ri)
            records, skipped = [], []
            if not pilot:
                state = "unsupported_publication"
            elif not (1 <= lo <= hi <= len(doc)):
                state = "invalid_article_range"
            elif not ref_indices:
                state = "no_numbered_references"
            else:
                state = "pilot_candidates_only"
                for number in range(lo, hi + 1):
                    if owners[number] != 1:
                        skipped.append({"PdfPage": number, "Reason": "overlapping_article_ranges"})
                        continue
                    records.extend(analyze_page(doc[number - 1], index, ref_indices, pdf_hash))
            mapped = [m for m in records if m["ReviewStatus"] == "mapped_candidate"]
            counts = collections.Counter(t["ReferenceNumber"] for m in mapped for t in m["ReferenceTargets"])
            totals.update({
                "DetectedMarkers": len(records),
                "MappedCandidateMarkers": len(mapped),
                "NeedsReviewMarkers": len(records) - len(mapped),
                "MappedCandidateMentions": sum(counts.values()),
            })
            blocks.append({
                "ArticleIndex": index,  # zero-based original JSON array position
                "Title": article["Title"],
                "Status": state,
                "SkippedPages": skipped,
                "Markers": records,
                "MappedCandidateMentionsByReference": {str(k): v for k, v in sorted(counts.items())},
            })
    analysis = {
        "Version": VERSION,
        "PdfSha256": pdf_hash,
        "BaselineGitBlob": baseline_blob,
        "BaselineMatchesTestedVersion": baseline_blob == BASELINE_BLOB,
        "PublicationSupportedForPilot": pilot,
        "Status": "unverified_candidates" if pilot else "unsupported_publication",
        "ReferenceIndexConvention": "zero-based index in original ArticleReferences array",
        "Summary": dict(totals),
        "Articles": blocks,
        "Limitations": [
            "July 2024 CACM numeric superscript typography only; other layouts and citation styles are not validated.",
            "Body/reference distinction uses fonts, size, and nearby prose. Mathematical and other false positives or missed citations remain possible.",
            "All markers are unverified candidates; local reference resolution is not a confirmed cited-publication link.",
            "Article ownership inherits V18.1 ranges. Noncontiguous pages require later integration with parser reading order.",
            "Text-only pilot; no OCR. Rotated lines are skipped.",
        ],
    }
    return dict(baseline, InTextCitationAnalysis=analysis)


def write_highlight_pdf(source, target, analysis):
    """Write a separate PDF copy with candidate annotations for inspection."""
    with pymupdf.open(source) as doc:
        for article in analysis["Articles"]:
            for marker in article["Markers"]:
                page = doc[marker["PdfPage"] - 1]
                rect = pymupdf.Rect(marker["BBox"])
                annot = page.add_rect_annot(rect + (-1, -1, 1, 1))
                color = (0.85, 0.12, 0.1) if marker["ReviewStatus"] == "mapped_candidate" else (0.95, 0.55, 0.05)
                annot.set_colors(stroke=color)
                annot.set_border(width=0.8)
                annot.set_info(title="V19 unverified citation candidate", content=marker["RawMarker"] + " | " + marker["ReviewStatus"])
                annot.update()
        # Exclusive creation avoids overwriting existing files, including a
        # source file accidentally supplied as the destination.
        with target.open("xb") as stream:
            stream.write(doc.tobytes(garbage=4, deflate=True))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--baseline", type=Path, default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    ap.add_argument("--annotated-pdf", type=Path, help="Optional separate PDF copy with candidate boxes")
    args = ap.parse_args()
    destinations = [p.resolve() for p in [args.output, args.annotated_pdf] if p is not None]
    if len(set(destinations)) != len(destinations):
        ap.error("JSON and annotated PDF destinations must differ.")
    for dest in destinations:
        if dest.exists():
            ap.error(f"Output already exists: {dest}")
    if not args.pdf.is_file() or not args.baseline.is_file():
        ap.error("Input PDF or baseline parser does not exist.")
    baseline_blob = git_blob_hash(args.baseline)
    if baseline_blob != BASELINE_BLOB:
        ap.error("V18.1 baseline Git blob does not match the audited version.")
    baseline = load_baseline(args.baseline).parse_magazine_pdf(str(args.pdf))
    result = add_analysis(baseline, args.pdf, args.baseline)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, allow_nan=False)
    analysis = result["InTextCitationAnalysis"]
    if args.annotated_pdf:
        write_highlight_pdf(args.pdf, args.annotated_pdf, analysis)
    print(f"Publication: {baseline['Magazine']['Name']}")
    print(f"Baseline articles: {baseline['TotalArticlesExtracted']}")
    print(f"Baseline references: {sum(len(a['ArticleReferences']) for a in baseline['Articles'])}")
    print(f"Prototype: {VERSION} | {analysis['Status']}")
    for key, value in analysis["Summary"].items():
        print(f"{key}: {value}")
    print("No database changes. All extracted markers remain unverified.")
    print(f"JSON: {args.output}")
    if args.annotated_pdf:
        print(f"Annotated copy: {args.annotated_pdf}")


if __name__ == "__main__":
    main()
