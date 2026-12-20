"""V19.8 narrow recovery of an otherwise rejected Adelle article byline.
V19.7 remains the fallback. Only an independently evidenced, wholly
unowned interior article interval may be inserted. All output is candidate
data; no PDF mutation, database writes, or previous-version changes.
"""
import argparse
import collections
import copy
import hashlib
import json
from pathlib import Path

import pymupdf
import parser_candidate_v19_7 as v197

v196, v195, v194, v193 = v197.v196, v197.v195, v197.v194, v197.v193
v19, v192 = v196.v19, v196.v192
VERSION = "V19.8"
LAYOUT = next(l for l in v194.LAYOUTS if l[0] == "is_adelle_superscript")


def normalize_affiliation_period(lines, layout):
    """Only a terminal separate period touching an italic affiliation.
    Leave source lines untouched. Require the original author/comma context,
    same baseline, correct font/size and exactly one eligible anomaly.
    """
    if layout != LAYOUT:
        return lines, None
    title = v195.title_rows(lines, layout)
    if not title:
        return lines, None
    end = max(b[3] for b, _, _ in title)
    font = layout[2]
    hits = []
    for i, (b, _, ss) in enumerate(lines):
        if not end-1 <= b[1] < min(end+390, 560) or len(ss) < 3:
            continue
        comma, affiliation, dot = ss[-3:]
        if not (comma["text"].strip() == "," and v195.byfont(comma, font)
                and v195.byfont(affiliation, font+"Itali")
                and any(c.isalpha() for c in affiliation["text"])
                and affiliation["text"].rstrip()[-1].isalpha()
                and dot["text"].strip() == "." and v195.byfont(dot, font)
                and all(v195.near(s, 9) for s in (comma, affiliation, dot))):
            continue
        y = dot["origin"][1]
        if not (abs(comma["origin"][1]-y) <= .25
                and abs(affiliation["origin"][1]-y) <= .25
                and abs(comma["bbox"][2]-affiliation["bbox"][0]) <= 1
                and abs(affiliation["bbox"][2]-dot["bbox"][0]) <= 1):
            continue
        if not any(v195.byfont(s, font) and v195.near(s, 9)
                   and sum(c.isalpha() for c in s["text"]) >= 2
                   and abs(s["origin"][1]-y) <= .25
                   and 0 <= comma["bbox"][0]-s["bbox"][2] <= 20
                   for _, _, spans in lines for s in spans):
            continue
        hits.append((i, dot))
    if len(hits) != 1:
        return lines, None
    i, dot = hits[0]
    b, t, ss = lines[i]
    normalized = list(lines)
    # Text and all other source spans stay intact. Only the byline token
    # collector receives a copy without the evidenced punctuation span.
    normalized[i] = (b, t, ss[:-1])
    return normalized, v19.bbox_list(pymupdf.Rect(dot["bbox"]))


def recover_start(lines, toc, layout=LAYOUT):
    if v195.start(lines, layout, toc) is not None:
        return None
    normalized, box = normalize_affiliation_period(lines, layout)
    if box is None:
        return None
    recovered = v195.start(normalized, layout, toc)
    return (*recovered, box) if recovered else None


def discover(doc, old_articles):
    """Find one complete, independently delimited interior gap."""
    if len(old_articles) < 2:
        return None
    if any(a["PFrom"] > a["PTo"] or a["PFrom"] < 1 or a["PTo"] > len(doc)
           for a in old_articles):
        return None
    if any(l["PTo"] >= r["PFrom"] for l, r in zip(old_articles, old_articles[1:])):
        return None
    toc = [v193.page_lines(doc[i]) for i in range(2, 4)]
    titles = {v195.key(a["Title"]) for a in old_articles}
    candidates = []
    for index, (left, right) in enumerate(zip(old_articles, old_articles[1:]), 1):
        pages = list(range(left["PTo"]+1, right["PFrom"]))
        if not pages:
            continue
        n = pages[0]
        first = v193.page_lines(doc[n-1])
        recovered = recover_start(first, toc)
        if not recovered:
            continue
        title, authors, box = recovered
        if v195.key(title) in titles:
            return None
        lines = {p: v193.page_lines(doc[p-1]) for p in pages}
        if any(not v194.footer(lines[p], doc[p-1].rect.height)
               or any(t == "RETRACTION" and b[1] < 100 for b, t, _ in lines[p])
               for p in pages):
            return None
        if any(v195.title_rows(lines[p], l) for p in pages[1:] for l in v194.LAYOUTS):
            return None
        if any(v195.title_rows(first, l) for l in v194.LAYOUTS if l != LAYOUT):
            return None
        headings = [(p, t) for p in pages for _, t, _ in lines[p]
                    if t in ("REFERENCES", "APPENDIX: RELATED")]
        if len(headings) != 1 or headings[0][1] != "REFERENCES":
            return None
        candidates.append((index, title, authors, box, pages, lines))
    return candidates[0] if len(candidates) == 1 else None


def marker_id(digest, index, marker):
    labels = [t["SourceReferenceLabel"] for t in marker["ReferenceTargets"]]
    identity = json.dumps([digest, index, marker["PdfPage"], marker["BBox"], labels],
                          separators=(",", ":"))
    return hashlib.sha256(identity.encode()).hexdigest()[:32]


def add_article(doc, baseline, old, candidate):
    index, title, authors, box, pages, lines = candidate
    a = old["InTextCitationAnalysis"]
    digest = a["PdfSha256"]
    if len(old["Articles"]) != len(a["Articles"]) or len(old["Articles"]) != len(a["IntelligentSystemsMetadataAudit"]["Bibliographies"]):
        return None
    # Validate original IDs before reindexing; no existing extraction is
    # regenerated or replaced by a second, potentially different parse.
    for i, block in enumerate(a["Articles"]):
        if block["ArticleIndex"] != i or any(
                m["MarkerId"] != marker_id(digest, i, m) for m in block["Markers"]):
            return None
    profile = v196.profile_for(LAYOUT)
    refs, audit, bound, mapping = v195.decimal_bibliography(
        doc, lines, pages, LAYOUT, v19.load_baseline(baseline))
    evidence, _ = v192.profile_evidence(doc, pages, profile)
    labels = audit.get("SourceLabels", [])
    if not (refs and bound and bound[0] in pages and v192.passes(evidence)
            and audit.get("Status") == "geometry_candidates"
            and labels == list(range(1, len(refs)+1))
            and labels == audit.get("ObservedNumberedLabels")
            and not audit.get("UnparsedLabels")
            and mapping == {str(n): [n-1] for n in labels}):
        return None
    article = {"Title": title, "PFrom": pages[0], "PTo": pages[-1],
               "Authors": authors, "ArticleReferences": refs}
    markers, skipped = [], []
    for n in pages:
        if n > bound[0]:
            skipped.append({"PdfPage": n, "Reason": "no_verified_local_bibliography_or_after_reference_heading"})
            continue
        page = doc[n-1]
        for detector in (v192.new_superscript_page, v195.table_markers):
            markers.extend(m for m in detector(page, article, index, mapping, digest, profile)
                           if v195.before_heading(m, page, bound))
    markers = sorted({m["MarkerId"]: m for m in markers}.values(),
                     key=lambda m: (m["PdfPage"], m["BBox"][1], m["BBox"][0], m["MarkerId"]))
    mapped = [m for m in markers if m["ReviewStatus"] == "mapped_candidate"]
    counts = collections.Counter(str(t["ReferenceNumber"]) for m in mapped for t in m["ReferenceTargets"])
    source_counts = collections.Counter(t["SourceReferenceLabel"] for m in mapped for t in m["ReferenceTargets"])
    block = {"ArticleIndex": index, "Title": title, "Status": "pilot_candidates_only",
             "ReadingPages": pages, "SkippedPages": skipped,
             "SourceLabelMap": [{"SourceReferenceLabel": str(n), "ReferenceIndex": n-1,
                                 "ReferenceNumber": refs[n-1]["ref_no"]} for n in labels],
             "Markers": markers, "MappedCandidateMentionsByReference": dict(counts),
             "MappedCandidateMentionsBySourceLabel": dict(source_counts)}
    result = copy.deepcopy(old)
    a = result["InTextCitationAnalysis"]
    result["Articles"].insert(index, article)
    result["TotalArticlesExtracted"] = len(result["Articles"])
    a["Articles"].insert(index, block)
    a["IntelligentSystemsMetadataAudit"]["Bibliographies"].insert(index, audit)
    for i, b in enumerate(a["Articles"]):
        if i > index:
            b["ArticleIndex"] = i
            for m in b["Markers"]:
                m["MarkerId"] = marker_id(digest, i, m)
            b["Markers"].sort(key=lambda m: (m["PdfPage"], m["BBox"][1], m["BBox"][0], m["MarkerId"]))
    ids = [m["MarkerId"] for b in a["Articles"] for m in b["Markers"]]
    if len(ids) != len(set(ids)):
        return None
    for k, delta in zip(("DetectedMarkers", "MappedCandidateMarkers", "NeedsReviewMarkers", "MappedCandidateMentions"),
                        (len(markers), len(mapped), len(markers)-len(mapped), sum(counts.values()))):
        a["Summary"][k] += delta
    for k in ("BodyTextCharacters", "ReferenceLabelLines"):
        a["LayoutEvidence"][k] += evidence[k]
    a["LayoutEvidence"]["ReferenceHeadingPages"] = sorted(set(
        a["LayoutEvidence"]["ReferenceHeadingPages"] + evidence["ReferenceHeadingPages"]))
    a["AffiliationPunctuationRecoveryAudit"] = [{
        "RecoveredStartPdfPage": pages[0], "RecoveredEndPdfPage": pages[-1],
        "ArticleIndex": index, "Punctuation": ".", "PunctuationBBox": box,
        "Evidence": "terminal_period_adjacent_to_italic_affiliation_unique_ordered_toc_byline_unowned_interval_complete_decimal_bibliography",
        "LocalProfileEvidence": evidence, "Status": "unverified_candidates"}]
    a["Limitations"].append("Affiliation punctuation recovery is limited to one independently validated, wholly unowned interior Adelle article; all outputs remain candidates.")
    return result


def run(pdf, baseline):
    old = v197.run(pdf, baseline)
    a = old["InTextCitationAnalysis"]
    if a["PublicationSupportedForPilot"] and a["LayoutProfile"] == LAYOUT[0]:
        with pymupdf.open(pdf) as doc:
            candidate = discover(doc, old["Articles"])
            if candidate:
                recovered = add_article(doc, baseline, old, candidate)
                if recovered is not None:
                    old = recovered
    old["InTextCitationAnalysis"]["Version"] = VERSION
    return old


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf", type=Path)
    p.add_argument("--baseline", type=Path, default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--annotated-pdf", type=Path)
    a = p.parse_args()
    paths = [a.pdf.resolve(), a.baseline.resolve(), a.output.resolve()] + ([a.annotated_pdf.resolve()] if a.annotated_pdf else [])
    if len(paths) != len(set(paths)):
        p.error("Input, parser and output paths must differ")
    for out in (a.output, a.annotated_pdf):
        if out and out.exists():
            p.error("Refusing to overwrite output: "+str(out))
    result = run(a.pdf, a.baseline)
    with a.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
    if a.annotated_pdf:
        v19.write_highlight_pdf(a.pdf, a.annotated_pdf, result["InTextCitationAnalysis"])


if __name__ == "__main__":
    main()
