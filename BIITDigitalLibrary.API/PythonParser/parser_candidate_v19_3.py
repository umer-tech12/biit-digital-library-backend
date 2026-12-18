"""V19.3 pilot: bounded IEEE Computer cross-page bibliography repair before V19.2 mapping.

V18.1 and V19.2 remain immutable. All records are extraction candidates, never
confirmed citations. No PDF identity, page number or article title selects repair.
"""
import argparse
import collections
import copy
import json
import re
from pathlib import Path

import pymupdf
import parser_candidate_v19 as v19
import parser_candidate_v19_1 as v191
import parser_candidate_v19_2 as v192

VERSION = "V19.3"
LABEL = re.compile(r"^\s*(\d{1,3})\.\s+")
HEADING = "REFERENCES"


def page_lines(page):
    """Independent line geometry, not the engine-dependent reading order of blocks."""
    out = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            spans = [s for s in line.get("spans", []) if s["text"].strip()]
            if not spans or tuple(line.get("dir", (1, 0))) != (1.0, 0.0):
                continue
            # Retain whitespace and soft hyphens until text is reassembled.
            text = "".join(s["text"] for s in line["spans"]).strip()
            if text:
                out.append((tuple(line["bbox"]), text, spans))
    return out


def ref_lines(lines, page):
    return [(box, txt) for box, txt, spans in lines
            if box[1] > 32 and box[3] < page.rect.height - 28
            and box[2] - box[0] < page.rect.width * .32
            and all(s["font"].startswith("TisaPro") and abs(s["size"] - 8) <= .25
                    for s in spans)]


def columns(lines):
    """Cluster indentation starts; sort within physically separated columns."""
    groups = []
    for row in sorted(lines, key=lambda r: r[0][0]):
        if not groups or row[0][0] - groups[-1][-1][0][0] > 65:
            groups.append([])
        groups[-1].append(row)
    # Reject wide clusters / overlaid rows instead of guessing.
    for g in groups:
        if max(r[0][0] for r in g)-min(r[0][0] for r in g)>48:
            return None
        g.sort(key=lambda r: (r[0][1], r[0][0]))
        if any(b[0][1]-a[0][1] < 5 for a,b in zip(g,g[1:])):
            return None
    return groups


def extract_geometry(doc, pages, base):
    """Only rightmost-column headings with a verified cross-page continuation."""
    headings = []
    by_page = {}
    for n in pages:
        page = doc[n-1]
        lines = page_lines(page)
        by_page[n] = ref_lines(lines, page)
        headings += [(n, box) for box, text, spans in lines
                     if text == HEADING
                     and all(s["font"].startswith("ProximaNova-Bold") for s in spans)]
    if len(headings) != 1:
        return None
    n, heading = headings[0]
    if n >= pages[-1] or heading[0] < doc[n-1].rect.width * .62:
        return None
    first = [r for r in by_page[n] if r[0][0] >= heading[0]-3 and r[0][1] >= heading[3]-2]
    first = sorted(first, key=lambda r: (r[0][1],r[0][0]))
    if not first or any(b[0][1]-a[0][1] < 5 for a,b in zip(first,first[1:])):
        return None
    first_labels = [int(m.group(1)) for _,t in first if (m:=LABEL.match(t))]
    if not first_labels or not LABEL.match(first[0][1]) or first_labels != list(range(1,len(first_labels)+1)):
        return None
    sequence = first[:]
    for next_n in range(n+1,pages[-1]+1):
        groups = columns(by_page[next_n])
        if not groups:
            return None
        if next_n == n+1:
            # A continuation line before the next numbered item in the left column.
            left = groups[0]
            if left[0][0][0] > doc[next_n-1].rect.width*.25 or LABEL.match(left[0][1]):
                return None
            later = [int(m.group(1)) for g in groups for _,t in g if (m:=LABEL.match(t))]
            if not later or later[0] != first_labels[-1]+1:
                return None
        sequence.extend(r for g in groups for r in g)
    raw = "\n".join(t for _,t in sequence)
    labels = [int(m.group(1)) for line in raw.splitlines() if (m:=LABEL.match(line))]
    if labels != list(range(1,len(labels)+1)) or len(labels) <= len(first_labels):
        return None
    parsed = base.parse_references_block(raw)
    if [r["ref_no"] for r in parsed] != labels:
        return None
    if any(not r["Title"] or not r["ReferredAuthors"] for r in parsed):
        return None
    return n, first_labels, parsed


def repair_bibliography(data,pdf,baseline_path):
    """Return a repaired copy and an explicit audit of changed rows."""
    result = copy.deepcopy(data)
    audit = []
    if result["Magazine"]["Name"] != "IEEE Computer":
        return result,audit
    base = v19.load_baseline(baseline_path)
    with pymupdf.open(pdf) as doc:
        _,pages = v192.mappings_and_pages(result,[],len(doc))
        if pages is None:
            return result,audit
        owners = collections.Counter(n for p in pages for n in p)
        for i,(a,ap) in enumerate(zip(result["Articles"],pages)):
            if not ap or any(owners[n]!=1 for n in ap):
                continue
            old = a["ArticleReferences"]
            if not old:
                continue
            geometry = extract_geometry(doc,ap,base)
            if geometry is None:
                continue
            page,prefix,candidate = geometry
            oldmap = {r["ref_no"]:r for r in old}
            newmap = {r["ref_no"]:r for r in candidate}
            if len(oldmap)!=len(old) or not set(oldmap)<=set(newmap):
                continue
            missing = sorted(set(newmap)-set(oldmap))
            # Bounded repair: only missing heading-page labels or a visibly
            # malformed heading-page record, with strong geometric evidence.
            malformed = [k for k in prefix if k in oldmap and
                         (not oldmap[k]["ReferredAuthors"] and bool(newmap[k]["ReferredAuthors"])
                          or oldmap[k]["PFrom"] is None and oldmap[k]["PTo"] is None
                          and newmap[k]["PFrom"] is not None and newmap[k]["PTo"] is not None
                          and oldmap[k]["Title"] != newmap[k]["Title"])]
            if (missing and not set(missing)<=set(prefix)) or not (missing or malformed):
                continue
            # Preserve all non-section data. Reassemble the entire validated
            # section so cross-column continuation contamination is corrected.
            changed = [k for k in newmap if k not in oldmap or oldmap[k]!=newmap[k]]
            a["ArticleReferences"] = candidate
            audit.append({"ArticleIndex":i,"Title":a["Title"],"HeadingPdfPage":page,
                          "ReadingPages":ap,"MissingReferenceNumbers":missing,
                          "MalformedPrefixNumbers":malformed,
                          "ChangedReferenceNumbers":changed,"BeforeCount":len(old),
                          "AfterCount":len(candidate),
                          "Changes":[{"ReferenceNumber":k,"Before":oldmap.get(k),"After":newmap[k]} for k in changed],
                          "Status":"unverified_geometry_repair"})
    return result,audit


def analyze(data,pdf,baseline,captured):
    repaired,audit = repair_bibliography(data,pdf,baseline)
    result = v192.add_analysis(repaired,pdf,baseline,captured)
    analysis = result["InTextCitationAnalysis"]
    analysis["Version"] = VERSION
    analysis["BibliographyRepairAudit"] = audit
    analysis["ReferenceIndexConvention"] = "zero-based index in returned ArticleReferences array (after any audited repair)"
    analysis["Limitations"] = [s for s in analysis["Limitations"] if not s.startswith("V18.1 metadata, missing reference entries")]
    analysis["Limitations"].append("V18.1 retained except bounded geometry-based IEEE Computer bibliography repairs explicitly listed in BibliographyRepairAudit. Other missing or malformed references remain possible. Human verification required.")
    return result


def run(pdf,baseline):
    data,captured = v191.parse_baseline(pdf,baseline)
    return analyze(data,pdf,baseline,captured)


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
    print(json.dumps({"Version":VERSION,"Summary":analysis["Summary"],"RepairedArticles":len(analysis["BibliographyRepairAudit"])},indent=2),flush=True)

if __name__=="__main__":
    main()
