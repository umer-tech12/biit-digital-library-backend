"""V19.2: layout-evidence-gated in-text citation candidate pilot.
Independent wrapper over V18.1/V19/V19.1. No database or baseline changes.
"""
import argparse
import collections
import json
import math
import re
from pathlib import Path

import pymupdf

import parser_candidate_v19 as v19
import parser_candidate_v19_1 as v191

VERSION = "19.2-layout-profile-pilot"
COMPUTER = "IEEE Computer"
GRAPHICS = "IEEE Computer Graphics and Applications"
FUZZY = "IEEE Transactions on Fuzzy Systems"
# Reusable profiles from observed publication typography, not PDF hashes.
# Font, body point-size interval, reference font, reference point-size interval.
PROFILES = {
    v19.PUBLICATION: ("acm_superscript", v19.BODY_FONT, (9.3,9.7), re.compile(r"^Flama-Light$"), (6.3,6.7), "decimal"),
    v191.SECURITY: ("security_superscript", v191.BODY_SP, (9.8,10.2), re.compile(r"^ArnoPro-Regular$"), (8.8,9.2), "decimal"),
    v191.TSE: ("transaction_bracket", v191.BODY_TSE, (9.8,10.2), v191.BODY_TSE, (7.8,8.2), "bracket"),
    FUZZY: ("transaction_bracket", v191.BODY_TSE, (9.8,10.2), v191.BODY_TSE, (7.8,8.2), "bracket"),
    COMPUTER: ("computer_superscript", re.compile(r"^TisaPro(?:-Ita)?$"), (8.6,9.0), re.compile(r"^TisaPro$"), (7.8,8.2), "decimal"),
    GRAPHICS: ("graphics_superscript", re.compile(r"^AdvTT(?:599b2154|4fc383fb\.I)$"), (8.8,9.2), re.compile(r"^AdvTT599b2154$"), (7.8,8.2), "decimal"),
}
# Guard against pathological captures while retaining all actual legacy fields.
REF_DECIMAL = re.compile(r"^\s*(?:A)?[1-9]\d{0,2}\.")
REF_BRACKET = re.compile(r"^\s*\[[1-9]\d{0,2}\]")
HEADING = re.compile(r"^\s*(?:references?|appendix:\s*related articles?)\s*$", re.I)
EXACT_BODY_LIMIT = 200
MIN_REFERENCE_LINES = 2


def select_profile(publication):
    if publication in PROFILES:
        return PROFILES[publication]
    # Same typography may occur in other IEEE Transactions titles. Eligibility
    # is conditional on document evidence, not an assertion of tested accuracy.
    if re.match(r"^(?:IEEE(?:/ACM)?|ACM/IEEE) Transactions on ",publication):
        return PROFILES[v191.TSE]
    return None


def font_matches(span, font, interval):
    return bool(font.fullmatch(span["font"])) and interval[0]<=span["size"]<=interval[1]


def profile_evidence(doc,pages,profile):
    name,body_font,body_size,ref_font,ref_size,style=profile
    evidence={"BodyTextCharacters":0,"ReferenceLabelLines":0,"ReferenceHeadingPages":[]}
    label_pattern=REF_BRACKET if style=="bracket" else REF_DECIMAL
    page_evidence={}
    for n in pages:
        body_chars=ref_lines=0
        headings=[]
        for spans in v19.page_lines(doc[n-1]):
            raw="".join(s["text"] for s in spans)
            body_chars+=sum(len(s["text"]) for s in spans if not s["flags"]&1 and font_matches(s,body_font,body_size) and re.search(r"[A-Za-z]{2}",s["text"]))
            if label_pattern.match(raw) and any(font_matches(s,ref_font,ref_size) for s in spans[:2]):
                ref_lines+=1
            if HEADING.fullmatch(raw):
                headings.append(n)
        page_evidence[n]=(body_chars,ref_lines)
        evidence["BodyTextCharacters"]+=body_chars
        evidence["ReferenceLabelLines"]+=ref_lines
        evidence["ReferenceHeadingPages"].extend(headings)
    evidence["ReferenceHeadingPages"]=sorted(set(evidence["ReferenceHeadingPages"]))
    return evidence,page_evidence


def passes(e):
    return e["BodyTextCharacters"]>=EXACT_BODY_LIMIT and e["ReferenceLabelLines"]>=MIN_REFERENCE_LINES and bool(e["ReferenceHeadingPages"])


def new_superscript_page(page,article,index,mapping,digest,profile):
    name,font,body_size,_,_,_=profile
    for spans in v19.page_lines(page):
        normals=[s for s in spans if not s["flags"]&1 and font_matches(s,font,body_size) and re.search(r"[A-Za-z]{2}",s["text"])]
        if not normals:
            continue
        i=0
        while i<len(spans):
            if not spans[i]["flags"]&1:
                i+=1
                continue
            start=i
            while i<len(spans) and spans[i]["flags"]&1: i+=1
            group=spans[start:i]
            raw="".join(s["text"] for s in group).strip()
            ink=[s for s in group if s["text"].strip()]
            labels=v191.security_labels(raw)
            typical=max(s["size"] for s in normals)
            if not labels or not all(font.fullmatch(s["font"]) and .60<=s["size"]/typical<=.83 for s in ink):
                continue
            rect=pymupdf.Rect(ink[0]["bbox"])
            for s in ink[1:]: rect|=pymupdf.Rect(s["bbox"])
            left="".join(s["text"] for s in spans[:start]).rstrip()
            right="".join(s["text"] for s in spans[i:]).lstrip()
            reasons=[]
            if not left or re.search(r"(?:[=+*/×÷^|<≥≤∑√−]|\d)$",left) or re.search(r"(?:^|[^\w])[^\W\d_]$",left):
                reasons.append("possible_math_or_nonprose_superscript")
            if right and right[0] in "=+*/×÷^|≤≥−":
                reasons.append("possible_math_or_nonprose_context")
            # The issue's appendix labels are not reconstructed by V18.1
            # outside Security & Privacy. Leave A1/A2 unresolved.
            if labels[0].startswith("A"):
                reasons.append("appendix_source_label_not_audited")
            m=v191.make_marker(page,article,index,mapping,raw,"appendix_superscript" if labels[0].startswith("A") else "numeric_superscript",labels,rect,digest,reasons)
            if m: yield m


def mappings_and_pages(data,captured,total):
    security=data["Magazine"]["Name"]==v191.SECURITY
    # Never guess Security article ownership or use ordinary labels if capture
    # does not align. A mismatched issue fails closed, not via numeric fallback.
    if security and len(captured)!=len(data["Articles"]):
        return None,None
    mappings=[]; all_pages=[]
    for i,a in enumerate(data["Articles"]):
        if security:
            pages,records=captured[i]
            if not pages or pages[0]!=a["PFrom"]:
                return None,None
            try:
                mapping=v191.security_labels_from_records(a,records)
            except ValueError:
                return None,None
        else:
            lo,hi=a["PFrom"],a["PTo"]
            pages=list(range(lo,hi+1)) if type(lo)==type(hi)==int and 1<=lo<=hi<=total else []
            mapping=v191.ordinary_labels(a)
        if len(set(pages))!=len(pages) or not all(1<=n<=total for n in pages):
            return None,None
        mappings.append(mapping);all_pages.append(pages)
    return mappings,all_pages


def add_analysis(data,pdf,baseline_path,captured):
    digest=v19.sha256_file(pdf)
    pub=data["Magazine"]["Name"]
    profile=select_profile(pub)
    totals=collections.Counter(DetectedMarkers=0,MappedCandidateMarkers=0,NeedsReviewMarkers=0,MappedCandidateMentions=0)
    blocks=[]
    with pymupdf.open(pdf) as doc:
        mappings,all_pages=mappings_and_pages(data,captured,len(doc))
        global_evidence=None
        per_page={}
        if profile and all_pages is not None:
            pages=sorted({p for ap in all_pages for p in ap})
            global_evidence,per_page=profile_evidence(doc,pages,profile)
        supported=bool(profile and global_evidence and passes(global_evidence))
        owners=collections.Counter(p for ap in all_pages for p in ap) if all_pages is not None else collections.Counter()
        for index,article in enumerate(data["Articles"]):
            pages=all_pages[index] if all_pages is not None else []
            mapping=mappings[index] if mappings is not None else {}
            markers=[]; skipped=[]
            state="pilot_candidates_only"
            if not supported:
                state="unsupported_layout_or_unverified_ownership"
            elif not pages:
                state="invalid_article_range"
            elif not mapping:
                state="no_numbered_references"
            else:
                for n in pages:
                    if owners[n]!=1:
                        skipped.append({"PdfPage":n,"Reason":"overlapping_article_ranges"})
                        continue
                    if per_page[n][0]==0:
                        skipped.append({"PdfPage":n,"Reason":"no_matching_body_typography"})
                        continue
                    page=doc[n-1]
                    if profile[0]=="acm_superscript":
                        refs={int(label):indices for label,indices in mapping.items() if label.isdigit()}
                        markers.extend(v19.analyze_page(page,index,refs,digest))
                    elif profile[0]=="security_superscript":
                        markers.extend(m for m in v191.security_page(page,article,index,mapping,digest) if m)
                    elif profile[0]=="transaction_bracket":
                        markers.extend(m for m in v191.tse_page(page,article,index,mapping,digest) if m)
                    else:
                        markers.extend(new_superscript_page(page,article,index,mapping,digest,profile))
                # Article-level evidence: without any matching bibliography
                # typography, do not mark candidates as mapped even if numbers
                # happen to match baseline references elsewhere in the issue.
                if sum(per_page[n][1] for n in pages)==0:
                    for m in markers:
                        m["ReviewStatus"]="needs_review"
                        m["ReviewReasons"].append("article_bibliography_typography_not_observed")
            rank={n:i for i,n in enumerate(pages)}
            markers=sorted({m["MarkerId"]:m for m in markers}.values(),key=lambda m:(rank[m["PdfPage"]],m["BBox"][1],m["BBox"][0],m["MarkerId"]))
            mapped=[m for m in markers if m["ReviewStatus"]=="mapped_candidate"]
            counts=collections.Counter(t["ReferenceNumber"] for m in mapped for t in m["ReferenceTargets"])
            labels=collections.Counter(t.get("SourceReferenceLabel",str(t["ReferenceNumber"])) for m in mapped for t in m["ReferenceTargets"])
            totals.update(DetectedMarkers=len(markers),MappedCandidateMarkers=len(mapped),NeedsReviewMarkers=len(markers)-len(mapped),MappedCandidateMentions=sum(counts.values()))
            blocks.append({"ArticleIndex":index,"Title":article["Title"],"Status":state,
                "ReadingPages":pages,"SkippedPages":skipped,
                "SourceLabelMap":[{"SourceReferenceLabel":label,"ReferenceIndex":ri,"ReferenceNumber":article["ArticleReferences"][ri]["ref_no"]} for label,indices in mapping.items() for ri in indices],
                "Markers":markers,"MappedCandidateMentionsByReference":{str(k):v for k,v in sorted(counts.items())},
                "MappedCandidateMentionsBySourceLabel":dict(sorted(labels.items()))})
    return dict(data,InTextCitationAnalysis={
        "Version":VERSION,"PdfSha256":digest,"BaselineGitBlob":v19.git_blob_hash(baseline_path),
        "BaselineMatchesTestedVersion":v19.git_blob_hash(baseline_path)==v19.BASELINE_BLOB,
        "PublicationSupportedForPilot":supported,"Status":"unverified_candidates" if supported else "unsupported_layout_or_unverified_ownership",
        "LayoutProfile":profile[0] if profile else None,"LayoutEvidence":global_evidence,
        "ReferenceIndexConvention":"zero-based index in original ArticleReferences array",
        "Summary":dict(totals),"Articles":blocks,
        "Limitations":[
            "Known magazine or IEEE Transactions family plus body/bibliography typography evidence selects a profile. No exact PDF hash allowlist.",
            "No general arbitrary layout detection: unrecognized publication families and nonmatching typography fail closed. Matching transaction-family layouts outside development fixtures remain unvalidated.",
            "Typography filters separate smaller bibliography text; not a full geometric bibliography section segmentation.",
            "V18.1 metadata, missing reference entries and article boundaries remain unchanged. Security reading order captured; overlapping pages skipped.",
            "Markers can miss cross-line groups, equations, nonstandard fonts, and figures or contain false positives. Appendix labels outside Security remain unresolved.",
            "Mapped candidates are local bibliography links, not confirmed citations of another library publication; all require human review.",
            "No OCR or database writes. Holdout files not used during development.",
        ],
    })


def run(pdf,baseline):
    data,captured=v191.parse_baseline(pdf,baseline)
    return add_analysis(data,pdf,baseline,captured)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    p.add_argument("--output",required=True,type=Path)
    p.add_argument("--annotated-pdf",type=Path)
    a=p.parse_args()
    destinations=[x.resolve() for x in (a.output,a.annotated_pdf) if x is not None]
    if len(set(destinations))!=len(destinations) or any(x.exists() for x in destinations):
        p.error("Output paths must be distinct and must not exist.")
    result=run(a.pdf,a.baseline)
    analysis=result["InTextCitationAnalysis"]
    with a.output.open("x",encoding="utf8") as f:
        json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    if a.annotated_pdf:
        v19.write_highlight_pdf(a.pdf,a.annotated_pdf,analysis)
    print(result["Magazine"]["Name"],VERSION,analysis["Status"])
    print(json.dumps(analysis["Summary"],ensure_ascii=False))
    print("Unverified candidates only; no database writes.")


if __name__=="__main__":
    main()
