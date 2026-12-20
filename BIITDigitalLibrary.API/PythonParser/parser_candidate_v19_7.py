"""V19.7 bounded article-boundary recovery for mixed Intelligent Systems issues.

V19.6 is the unchanged fallback. An alternate Montserrat title face must
pass the existing unique TOC, section, footer and ordered byline checks.
Only independently evidenced decimal bibliography splits are eligible.
All extracted records remain unverified candidates; no database writes.
"""
import argparse
import collections
import json
from pathlib import Path

import pymupdf
import parser_candidate_v19_6 as v196

v19, v195, v194, v193 = v196.v19, v196.v195, v196.v194, v196.v193
VERSION = "V19.7"


def select_splits(starts, alternatives, lines, page_count):
    """Return accepted candidate splits or None on ambiguous ownership.

    An alternate start must be inside a known Adelle article interval,
    not share any known start or TOC title, and uniquely separate two
    literal decimal reference headings. The caller validates geometry and
    local bibliography/profile evidence before publishing any split.
    """
    ordered = sorted(starts, key=lambda x: x[0])
    all_starts = ordered + alternatives
    pages = [x[0] for x in all_starts]
    titles = [v195.key(x[1]) for x in all_starts]
    if len(pages) != len(set(pages)) or len(titles) != len(set(titles)):
        return None
    if any(n < 1 or n > page_count for n in pages):
        return None
    splits = []
    for i, owner in enumerate(ordered):
        lo = owner[0]
        hi = ordered[i+1][0] if i+1 < len(ordered) else page_count+1
        candidates = [a for a in alternatives if lo < a[0] < hi]
        if not candidates:
            continue
        if len(candidates) != 1:
            return None
        candidate = candidates[0]
        # Limit recovery to the observed title variant in its original
        # body/byline profile. Do not change a different owner's profile.
        if owner[3][0] != "is_adelle_superscript" or candidate[3] != owner[3]:
            return None
        cut = candidate[0]
        before = [(p,t) for p in range(lo,cut) for _,t,_ in lines.get(p,[])
                  if t in ("REFERENCES", "APPENDIX: RELATED")]
        after = [(p,t) for p in range(cut,hi) for _,t,_ in lines.get(p,[])
                 if t in ("REFERENCES", "APPENDIX: RELATED")]
        if len(before) != 1 or len(after) != 1 or before[0][1] != "REFERENCES" or after[0][1] != "REFERENCES":
            return None
        splits.append((owner,candidate))
    if len(splits) != len(alternatives):
        return None
    return splits


def discover(doc, starts, lines):
    """No TOC shortcut or fixture-specific page, title, hash, or label."""
    toc = [v193.page_lines(doc[i]) for i in range(2,4)]
    layout = next(l for l in v194.LAYOUTS if l[0]=="is_adelle_superscript")
    alternate = (layout[0], "Montserrat-Bold", *layout[2:])
    candidates = []
    for n, ls in lines.items():
        if not v194.footer(ls,doc[n-1].rect.height):
            continue
        a = v195.start(ls,alternate,toc)
        if a:
            candidates.append((n,*a,layout))
    return candidates


def run(pdf, baseline):
    with pymupdf.open(pdf) as doc:
        if v194.identifies(doc):
            starts,lines = v196.find_starts(doc)
            if len({s[3][0] for s in starts}) > 1:
                alternatives = discover(doc,starts,lines)
                if alternatives:
                    splits = select_splits(starts,alternatives,lines,len(doc))
                    data,_ = v196.v191.parse_baseline(pdf,baseline)
                    if splits is None:
                        # A competing source-verified title is not safe to
                        # silently assign to an existing article.
                        result = v196.zero(data,pdf,baseline,"Ambiguous alternate article boundary; ownership withheld")
                    else:
                        recovered = sorted(starts+alternatives,key=lambda x:x[0])
                        result = v196.mixed(data,pdf,baseline,doc,recovered,lines)
                        a = result["InTextCitationAnalysis"]
                        metadata = result["Articles"]
                        profiles = a.get("LayoutEvidence",{}).get("ArticleProfiles",[])
                        owners = {art["PFrom"]:(art,b,profile)
                                  for art,b,profile in zip(metadata,a["Articles"],profiles)}
                        safe = a["PublicationSupportedForPilot"] and len(metadata)==len(recovered)==len(owners)
                        for owner,candidate in splits:
                            l,r = owners.get(owner[0]),owners.get(candidate[0])
                            if not l or not r or l[0]["PTo"]!=candidate[0]-1:
                                safe=False
                                break
                            if not all(x[2]["AcceptedForPilot"] and x[1]["Status"]=="pilot_candidates_only" and x[0]["ArticleReferences"] for x in (l,r)):
                                safe=False
                                break
                        if not safe:
                            result = v196.zero(data,pdf,baseline,"Alternate boundary lacks independent local bibliography/profile evidence")
                        else:
                            a["ArticleBoundaryRecoveryAudit"] = [
                                {"OriginalStartPdfPage":owner[0], "RecoveredStartPdfPage":candidate[0],
                                 "TitleFontVariant":"Montserrat-Bold",
                                 "LayoutProfile":candidate[3][0],
                                 "Evidence":"unique_toc_title_ordered_byline_and_two_independent_decimal_bibliographies",
                                 "Status":"unverified_candidates"}
                                for owner,candidate in splits]
                            a["Limitations"].append("Alternate title recovery restricted to mixed Adelle intervals with independently validated decimal bibliographies; all metadata remains candidate-only.")
                    result["InTextCitationAnalysis"]["Version"] = VERSION
                    return result
    result = v196.run(pdf,baseline)
    result["InTextCitationAnalysis"]["Version"] = VERSION
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--annotated-pdf",type=Path)
    a=p.parse_args()
    paths=[a.pdf.resolve(),a.baseline.resolve(),a.output.resolve()]+([a.annotated_pdf.resolve()] if a.annotated_pdf else [])
    if len(paths)!=len(set(paths)):p.error("Input, parser and output paths must differ")
    for out in (a.output,a.annotated_pdf):
        if out and out.exists():p.error("Refusing to overwrite output: "+str(out))
    result=run(a.pdf,a.baseline)
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2)
    if a.annotated_pdf:v19.write_highlight_pdf(a.pdf,a.annotated_pdf,result["InTextCitationAnalysis"])


if __name__=="__main__":main()
