"""V19.1: independent, fixture-scoped citation candidate pilot for two IEEE issues.
V19.0 ACM behavior and V18.1 baseline fields are preserved. No database writes.
"""
import argparse
import collections
import hashlib
import json
import math
import re
from pathlib import Path

import pymupdf
import parser_candidate_v19 as v19

VERSION = "19.1-ieee-pilot"
SECURITY = "IEEE Security & Privacy"
TSE = "IEEE Transactions on Software Engineering"
FIXTURES = {
    SECURITY: "89cb689ab8629641acb6905f2c1c5803ddaa3ba38f490f010b6d1ece6d1c1f76",
    TSE: "5cb182b5be18a1300c54dbbcaca1e42c09a0c7bfa2d49c13a72e1ff03629564e",
}
BODY_TSE = re.compile(r"^(?:AdvOT3c2d9f11|Times-Roman)$")
BODY_SP = re.compile(r"^ArnoPro-(?:Regular|Italic|Bold)$")
BRACKET = r"\[\s*[1-9]\d{0,2}(?:\s*[,–—-]\s*[1-9]\d{0,2})*\s*\]"
BRACKET_GROUP = re.compile(BRACKET + r"(?:\s*[,–—-]\s*" + BRACKET + r")*")


def parse_brackets(raw):
    if not BRACKET_GROUP.fullmatch(raw):
        return None
    return v19.parse_numbers(raw.replace("[", "").replace("]", ""))


def security_labels(raw):
    token = v19.normalize_marker(raw)
    if re.fullmatch(r"A[1-9]\d{0,2}", token):
        return [token]
    ns = v19.parse_numbers(raw)
    return [str(n) for n in ns] if ns else None


def ordinary_labels(article):
    mapping = collections.defaultdict(list)
    for ri, ref in enumerate(article["ArticleReferences"]):
        n = ref.get("ref_no")
        if type(n) is int and n > 0:
            mapping[str(n)].append(ri)
    return mapping


def security_labels_from_records(article, records):
    """Reproduce baseline numbering and verify exact bibliography entries.
    Preserve source A-label rather than mistaking A1 for numeric reference 1.
    """
    used = set()
    expected = []
    for record in records:
        if record["section"] != "references" or record["parsed"] is None:
            continue
        ref = dict(record["parsed"])
        n = ref["ref_no"]
        if n in used:
            continue
        used.add(n)
        expected.append((str(record["label"]), ref))
    number = max(used, default=0) + 1
    for record in records:
        if record["section"] != "appendix" or record["parsed"] is None:
            continue
        ref = dict(record["parsed"], ref_no=number)
        expected.append((str(record["label"]), ref))
        number += 1
    expected.sort(key=lambda item: item[1]["ref_no"])
    if [ref for _, ref in expected] != article["ArticleReferences"]:
        raise ValueError("Security source-label reconstruction differs from V18.1")
    mapping = collections.defaultdict(list)
    for ri, (label, _) in enumerate(expected):
        mapping[label].append(ri)
    return mapping


def parse_baseline(pdf, baseline_path):
    if v19.git_blob_hash(baseline_path) != v19.BASELINE_BLOB:
        raise ValueError("V18.1 baseline blob does not match audited version")
    base = v19.load_baseline(baseline_path)
    captured = []
    original = base.extract_security_reference_records
    def capture(doc, pages):
        records = original(doc, pages)
        captured.append((list(pages), records))
        return records
    # Local, short-lived wrapper on an isolated baseline module; no source edit.
    base.extract_security_reference_records = capture
    try:
        data = base.parse_magazine_pdf(str(pdf))
    finally:
        base.extract_security_reference_records = original
    return data, captured


def make_marker(page, article, index, mapping, raw, style, labels, rect, pdf_hash, reasons):
    if rect.is_empty or not all(math.isfinite(v) for v in rect):
        return None
    if not pymupdf.Rect(0, 0, page.cropbox.width, page.cropbox.height).contains(rect):
        return None
    targets = []
    for label in labels:
        matches = mapping.get(label, [])
        ri = matches[0] if len(matches) == 1 else None
        targets.append({
            "SourceReferenceLabel": label,
            "ReferenceNumber": article["ArticleReferences"][ri]["ref_no"] if ri is not None else int(label) if label.isdigit() else None,
            "ReferenceIndex": ri,
            "Resolution": "unique_local_reference" if ri is not None else "ambiguous_local_reference" if matches else "missing_local_reference",
        })
    if any(t["ReferenceIndex"] is None for t in targets):
        reasons.append("local_reference_not_unique_or_missing")
    identity = json.dumps([pdf_hash,index,page.number+1,v19.bbox_list(rect),labels],separators=(",",":"))
    return {
        "MarkerId": hashlib.sha256(identity.encode()).hexdigest()[:32],
        "PdfPage": page.number+1,
        "RawMarker": raw,
        "Style": style,
        "BBox": v19.bbox_list(rect),
        "PageGeometry": v19.geometry(page),
        "ReferenceTargets": targets,
        "ReviewStatus": "needs_review" if reasons else "mapped_candidate",
        "ReviewReasons": reasons,
    }


def security_page(page, article, index, mapping, pdf_hash):
    for spans in v19.page_lines(page):
        normal = [s for s in spans if not s["flags"]&1 and BODY_SP.fullmatch(s["font"]) and 9.8 <= s["size"] <= 10.2 and re.search(r"[A-Za-z]{2}", s["text"])]
        if not normal:
            continue
        i = 0
        while i < len(spans):
            if not spans[i]["flags"]&1:
                i += 1
                continue
            start = i
            while i<len(spans) and spans[i]["flags"]&1:
                i+=1
            group = spans[start:i]
            raw = "".join(s["text"] for s in group)
            labels = security_labels(raw)
            if not labels or not all(BODY_SP.fullmatch(s["font"]) and 6.5<=s["size"]<=7.6 for s in group):
                continue
            rect = pymupdf.Rect(group[0]["bbox"])
            for s in group[1:]:
                rect |= pymupdf.Rect(s["bbox"])
            left = "".join(s["text"] for s in spans[:start]).rstrip()
            right = "".join(s["text"] for s in spans[i:]).lstrip()
            reasons = []
            if not left or re.search(r"(?:[=+*/×÷^|<≥≤∑√−]|\d)$",left) or re.search(r"(?:^|[^\w])[^\W\d_]$",left):
                reasons.append("possible_math_or_nonprose_superscript")
            if right and right[0] in "=+*/×÷^|≤≥−":
                reasons.append("possible_math_or_nonprose_context")
            yield make_marker(page,article,index,mapping,raw,"appendix_superscript" if labels[0].startswith("A") else "numeric_superscript",labels,rect,pdf_hash,reasons)


def tse_page(page, article, index, mapping, pdf_hash):
    flags = pymupdf.TEXTFLAGS_RAWDICT & ~pymupdf.TEXT_PRESERVE_IMAGES
    for block in page.get_text("rawdict", flags=flags)["blocks"]:
        for line in block.get("lines", []):
            if line.get("dir",(1,0))[0]<.99 or line["bbox"][1]<25 or line["bbox"][3]>page.cropbox.height-20:
                continue
            chars=[]
            for span in line["spans"]:
                for ch in span["chars"]:
                    chars.append((ch,span))
            raw_line="".join(ch["c"] for ch,_ in chars)
            # This sampled issue has 10pt prose and 8pt bibliography labels.
            for match in BRACKET_GROUP.finditer(raw_line):
                labels = parse_brackets(match.group())
                if not labels:
                    continue
                selected=chars[match.start():match.end()]
                if not all(ch["c"].isspace() or BODY_TSE.fullmatch(s["font"]) and 9.8<=s["size"]<=10.2 and not s["flags"]&1 for ch,s in selected):
                    continue
                rect=pymupdf.Rect(selected[0][0]["bbox"])
                for ch,_ in selected[1:]:
                    rect|=pymupdf.Rect(ch["bbox"])
                left=raw_line[:match.start()].rstrip()
                right=raw_line[match.end():].lstrip()
                reasons=[]
                # Numeric array/index expressions and standalone wrap lines
                # cannot be safely confirmed through typography alone.
                nonmarker=BRACKET_GROUP.sub("",raw_line)
                if not re.search(r"[A-Za-z]{3}",nonmarker) or re.search(r"[=+*/×÷^|<≥≤∑√−]$",left) or re.match(r"[=+*/×÷^|≤≥−]",right):
                    reasons.append("possible_math_or_standalone_marker")
                if re.search(r"(?:^|[^\w])[A-Za-z]$",left):
                    reasons.append("possible_array_index")
                yield make_marker(page,article,index,mapping,match.group(),"numeric_bracket",[str(n) for n in labels],rect,pdf_hash,reasons)


def add_analysis(data,pdf,baseline_path,captured):
    pub=data["Magazine"]["Name"]
    digest=v19.sha256_file(pdf)
    if pub==v19.PUBLICATION or pub not in FIXTURES or FIXTURES[pub]!=digest:
        result=v19.add_analysis(data,pdf,baseline_path)
        analysis=result["InTextCitationAnalysis"]
        analysis["Version"]=VERSION
        analysis["LayoutProfile"]="V19.0 ACM passthrough" if pub==v19.PUBLICATION else "unsupported or unaudited fixture"
        return result
    if pub==SECURITY and len(captured)!=len(data["Articles"]):
        raise ValueError("Security article/capture count mismatch")
    blocks=[]
    totals=collections.Counter()
    with pymupdf.open(pdf) as doc:
        pages_by_article=[]
        mappings=[]
        for index,article in enumerate(data["Articles"]):
            if pub==SECURITY:
                pages,records=captured[index]
                if not pages or pages[0]!=article["PFrom"]:
                    raise ValueError("Security reading pages do not align")
                mapping=security_labels_from_records(article,records)
            else:
                pages=list(range(article["PFrom"],article["PTo"]+1))
                mapping=ordinary_labels(article)
            if not all(1<=n<=len(doc) for n in pages):
                raise ValueError("Article page outside PDF")
            pages_by_article.append(pages)
            mappings.append(mapping)
        owners=collections.Counter(n for pages in pages_by_article for n in pages)
        for index,article in enumerate(data["Articles"]):
            pages=pages_by_article[index]
            mapping=mappings[index]
            markers=[]
            skipped=[]
            analyze=security_page if pub==SECURITY else tse_page
            for n in pages:
                if owners[n]!=1:
                    skipped.append({"PdfPage":n,"Reason":"overlapping_article_ranges"})
                    continue
                markers.extend(m for m in analyze(doc[n-1],article,index,mapping,digest) if m is not None)
            rank={n:i for i,n in enumerate(pages)}
            markers=sorted({m["MarkerId"]:m for m in markers}.values(),key=lambda m:(rank[m["PdfPage"]],m["BBox"][1],m["BBox"][0],m["MarkerId"]))
            mapped=[m for m in markers if m["ReviewStatus"]=="mapped_candidate"]
            counts=collections.Counter(t["ReferenceNumber"] for m in mapped for t in m["ReferenceTargets"])
            labels=collections.Counter(t["SourceReferenceLabel"] for m in mapped for t in m["ReferenceTargets"])
            totals.update(DetectedMarkers=len(markers),MappedCandidateMarkers=len(mapped),NeedsReviewMarkers=len(markers)-len(mapped),MappedCandidateMentions=sum(counts.values()))
            blocks.append({
                "ArticleIndex":index,"Title":article["Title"],"Status":"pilot_candidates_only",
                "ReadingPages":pages,"SkippedPages":skipped,
                "SourceLabelMap":[{"SourceReferenceLabel":label,"ReferenceIndex":ri,"ReferenceNumber":article["ArticleReferences"][ri]["ref_no"]} for label,indices in mapping.items() for ri in indices],
                "Markers":markers,"MappedCandidateMentionsByReference":{str(k):v for k,v in sorted(counts.items())},
                "MappedCandidateMentionsBySourceLabel":dict(sorted(labels.items())),
            })
    return dict(data,InTextCitationAnalysis={
        "Version":VERSION,"PdfSha256":digest,"BaselineGitBlob":v19.git_blob_hash(baseline_path),
        "BaselineMatchesTestedVersion":True,"PublicationSupportedForPilot":True,"Status":"unverified_candidates",
        "LayoutProfile":pub+" exact fixture", "ReferenceIndexConvention":"zero-based index in original ArticleReferences array",
        "Summary":dict(totals),"Articles":blocks,
        "Limitations":[
            "IEEE pilot is restricted to these exact two issue hashes; additional issues require validation.",
            "Typography-based candidates may miss styles, split groups across lines, figures or math, and may include false positives.",
            "Security continuation order and source labels are captured from unchanged V18.1. Missing baseline entries stay unresolved.",
            "Local bibliography matches are not confirmed publication/author citation links. No database writes or citation count updates.",
            "All candidates require review. No OCR. Rotated text skipped.",
        ],
    })


def run(pdf,baseline):
    data,captured=parse_baseline(pdf,baseline)
    return add_analysis(data,pdf,baseline,captured)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--annotated-pdf",type=Path)
    a=p.parse_args()
    destinations=[x.resolve() for x in [a.output,a.annotated_pdf] if x is not None]
    if len(set(destinations))!=len(destinations) or any(x.exists() for x in destinations):
        p.error("Output paths must be distinct and must not exist.")
    data=run(a.pdf,a.baseline)
    with a.output.open("x",encoding="utf-8") as stream:
        json.dump(data,stream,ensure_ascii=False,indent=2,allow_nan=False)
    analysis=data["InTextCitationAnalysis"]
    if a.annotated_pdf:
        v19.write_highlight_pdf(a.pdf,a.annotated_pdf,analysis)
    print(data["Magazine"]["Name"], VERSION, analysis["Status"])
    print(json.dumps(analysis["Summary"],ensure_ascii=False))
    print("Candidates only. No database writes. Human review required.")


if __name__=="__main__":
    main()
