"""V19.3 exact-fixture regression, repair and simulated missing-prefix tests. Not accuracy metrics."""
import argparse
import collections
import copy
import json
import tempfile
from pathlib import Path

import pymupdf
import parser_candidate_v19 as v19
import parser_candidate_v19_1 as v191
import parser_candidate_v19_2 as v192
import parser_candidate_v19_3 as v193

# Hashes belong to reproducible tests ONLY, never profile selection.
DEVELOPMENT = {
 "01": ("8eaf23677cef9345db40e44bcaaee25c5fb757d60359773d74c8787278f24d1a", (23,35,290), (377,376,1,436)),
 "03": ("cc6baf3bbbe9b377daf8e709ecaaa3bc1e730edb60e7adad6c76d0838647bd93", (12,43,173), (173,170,3,194)),
 "05": ("1e717f8707bcdd8867975cced1bfc109ed9ed22a6cb3d18af33d2a5f58c4e7f7", (13,64,1016), (1202,1189,13,1626)),
 "07": ("923f33ad1295fe1dc7127411bf534a87deffd6d1ec32c8376ebe56fb518681d3", (22,60,219), (229,228,1,257)),
 "09": ("588e162c15f553554b13c2c058e91f3fdf4fb288175644207d6e11bd6a5c3cf3", (12,40,184), (247,242,5,284)),
 "12": ("477ad69d2b558c900259b8ba7cd5bf5e5a3d83eae6ee284adcd597c039bef745", (1,10,68), (57,57,0,71)),
}
REGRESSION = {
 "CACM": ("6fa1ea8f1cc4c4e40364a23566f1cceb19403654f301b895ceb0c6083c8a4690",None, (243,219,24,318)),
 "Security": (v191.FIXTURES[v191.SECURITY],(10,36,143),(151,150,1,160)),
 "TSE": (v191.FIXTURES[v191.TSE],(43,76,1396),(1296,1275,21,1592))
}
KEYS=("DetectedMarkers","MappedCandidateMarkers","NeedsReviewMarkers","MappedCandidateMentions")

def check(label,condition):
    if not condition: raise AssertionError(label)
    print("PASS:",label,flush=True)

def verify(name,pdf,baseline,spec,regression=False):
    digest,totals,expected=spec
    check(name+" fixture identity",v19.sha256_file(pdf)==digest)
    before,captured=v191.parse_baseline(pdf,baseline)
    original=copy.deepcopy(before)
    result=v193.analyze(before,pdf,baseline,captured)
    analysis=result.pop("InTextCitationAnalysis")
    check(name+" baseline input not mutated",before==original)
    actual=(len(result["Articles"]),sum(len(a["Authors"]) for a in result["Articles"]),sum(len(a["ArticleReferences"]) for a in result["Articles"]))
    if totals: check(name+" expected repaired totals: "+str(actual)+" expected "+str(totals),actual==totals)
    audit=analysis["BibliographyRepairAudit"]
    if name=="07":
        check("07 one audited bibliography section repaired",len(audit)==1 and audit[0]["HeadingPdfPage"]==110)
        i=audit[0]["ArticleIndex"]
        check("07 target article physical range and labels",result["Articles"][i]["PFrom"]==107 and result["Articles"][i]["PTo"]==111 and [r["ref_no"] for r in result["Articles"][i]["ArticleReferences"]]==list(range(1,9)))
        refs=result["Articles"][i]["ArticleReferences"]
        check("07 reference 1 source metadata",refs[0]["ReferredAuthors"]==["T. Wu et al"] and refs[0]["Title"]=="A brief overview of ChatGPT: The history, status quo and potential future development" and (refs[0]["Year"],refs[0]["PFrom"],refs[0]["PTo"])==(2023,1122,1136))
        check("07 reference 2 source metadata",refs[1]["ReferredAuthors"]==["P. P. Ray"] and refs[1]["Title"]=="ChatGPT: A comprehensive review on background, applications, key challenges, bias, ethics, limitations and future scope" and (refs[1]["Year"],refs[1]["PFrom"],refs[1]["PTo"])==(2023,121,154))
        check("07 reference 6 and 7 remove line/column corruption",refs[5]["Title"]=="Emergence of a phonological bias in ChatGPT" and refs[6]["Title"]=="Playing with words: Comparing the vocabulary and lexical richness of ChatGPT and humans")
        restored=copy.deepcopy(result)
        restored["Articles"][i]["ArticleReferences"]=original["Articles"][i]["ArticleReferences"]
        check("07 all other metadata unchanged",restored==original)
        simulated=copy.deepcopy(original)
        simulated["Articles"][i]["ArticleReferences"]=[r for r in simulated["Articles"][i]["ArticleReferences"] if r["ref_no"] not in (1,2)]
        sim=v193.analyze(simulated,pdf,baseline,captured)
        sa=sim.pop("InTextCitationAnalysis")
        check("07 simulated missing-prefix produces identical repaired metadata",sim==result)
        check("07 simulated missing-prefix audit explicitly recovers references 1 and 2",sa["BibliographyRepairAudit"][0]["MissingReferenceNumbers"]==[1,2])
        check("07 simulated missing-prefix restores identical mapped candidates",sa["Summary"]==analysis["Summary"] and sa["Articles"]==analysis["Articles"])
        print("07 ORIGINAL REFERENCE COUNT:",sum(len(a["ArticleReferences"]) for a in original["Articles"]),"; REPAIR:",json.dumps(audit,ensure_ascii=False),flush=True)
    else:
        check(name+" all V18.1 metadata unchanged",original==result and not audit)
        old192=v192.add_analysis(copy.deepcopy(original),pdf,baseline,captured)["InTextCitationAnalysis"]
        check(name+" entire V19.2 marker records unchanged",old192["Articles"]==analysis["Articles"] and old192["Summary"]==analysis["Summary"])
    check(name+" profile evidence accepted",analysis["PublicationSupportedForPilot"] and v192.passes(analysis["LayoutEvidence"]))
    summary=analysis["Summary"]
    print(name+" BASELINE:",actual,"SUMMARY:",json.dumps(summary),flush=True)
    check(name+" candidate counts: "+str(tuple(summary[k] for k in KEYS))+" expected "+str(expected),tuple(summary[k] for k in KEYS)==expected)
    mapped,markers=[],[]
    owners=collections.Counter(n for a in analysis["Articles"] for n in a["ReadingPages"])
    for a in analysis["Articles"]:
        refs=result["Articles"][a["ArticleIndex"]]["ArticleReferences"]
        counts=collections.Counter()
        with pymupdf.open(pdf) as doc:
            for m in a["Markers"]:
                markers.append(m)
                n=m["PdfPage"]
                assert 1<=n<=len(doc) and n in a["ReadingPages"] and owners[n]==1
                page=doc[n-1]
                assert pymupdf.Rect(0,0,page.cropbox.width,page.cropbox.height).contains(pymupdf.Rect(m["BBox"]))
                if m["ReviewStatus"]=="mapped_candidate":
                    mapped.append(m)
                    for t in m["ReferenceTargets"]:
                        i=t["ReferenceIndex"]
                        assert type(i)==int and 0<=i<len(refs) and refs[i]["ref_no"]==t["ReferenceNumber"]
                        counts[str(t["ReferenceNumber"])]+=1
                else:
                    assert m["ReviewStatus"]=="needs_review" and m["ReviewReasons"]
        assert dict(counts)==a["MappedCandidateMentionsByReference"]
    check(name+" valid page ownership, boxes and local links",True)
    check(name+" unique markers and consistent accounting",len({m["MarkerId"] for m in markers})==len(markers)==summary["DetectedMarkers"] and len(mapped)==summary["MappedCandidateMarkers"] and len(markers)-len(mapped)==summary["NeedsReviewMarkers"] and sum(len(m["ReferenceTargets"]) for m in mapped)==summary["MappedCandidateMentions"])
    if name in ("07","09","12"):
        page_no,raw,labels={"07":(29,"2,3",[2,3]),"09":(12,"1",[1]),"12":(1,"[1]",[1])}[name]
        m=next(m for m in mapped if m["PdfPage"]==page_no and m["RawMarker"]==raw)
        check(name+" selected visually audited citation maps locally",[t["ReferenceNumber"] for t in m["ReferenceTargets"]]==labels)
    if name=="03":
        check("03 continuation reading order preserved",analysis["Articles"][-1]["ReadingPages"]==[98,96,97])
    if name=="09":
        check("09 appendix labels not mistaken for numeric labels",any(m["RawMarker"]=="A1" and m["ReviewStatus"]=="needs_review" and m["ReferenceTargets"][0]["ReferenceIndex"] is None for m in markers))
        # Output annotations are a copy; validate number and exact source hash.
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/"annotated.pdf"
            v19.write_highlight_pdf(pdf,out,analysis)
            with pymupdf.open(out) as doc:
                assert sum(1 for p in doc for annot in p.annots() if annot.info.get("title")=="V19 unverified citation candidate")==len(markers)
        check("09 annotated PDF box count",True)
    check(name+" PDF source unchanged",v19.sha256_file(pdf)==digest)
    return {"Test":name,"Publication":result["Magazine"]["Name"],"Articles":actual[0],"AuthorEntries":actual[1],"References":actual[2],**summary,"Profile":analysis["LayoutProfile"]},result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--development",required=True,type=Path)
    p.add_argument("--cacm",required=True,type=Path)
    p.add_argument("--security",required=True,type=Path)
    p.add_argument("--tse",required=True,type=Path)
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    a=p.parse_args()
    check("Audited V18.1 blob",v19.git_blob_hash(a.baseline)==v19.BASELINE_BLOB)
    report=[]
    for k,spec in DEVELOPMENT.items():
        paths=list(a.development.glob(k+"_*.pdf"))
        if len(paths)!=1: p.error("Expected exactly one development PDF with prefix "+k)
        row,last=verify(k,paths[0],a.baseline,spec)
        report.append(row)
    for k,pdf in (("CACM",a.cacm),("Security",a.security),("TSE",a.tse)):
        row,last=verify(k,pdf,a.baseline,REGRESSION[k],True)
        report.append(row)
    mismatched=copy.deepcopy(last)
    mismatched["Magazine"]["Name"]="IEEE Computer"
    uns=v193.analyze(mismatched,a.tse,a.baseline,[])["InTextCitationAnalysis"]
    check("Known publication with incompatible typography fails closed",not uns["PublicationSupportedForPilot"] and uns["Summary"]["DetectedMarkers"]==0)
    mismatched["Magazine"]["Name"]="Unsupported Publication"
    uns=v193.analyze(mismatched,a.tse,a.baseline,[])["InTextCitationAnalysis"]
    check("Unknown publication fails closed",not uns["PublicationSupportedForPilot"] and uns["Summary"]["DetectedMarkers"]==0)
    print("REPORT:",json.dumps(report,ensure_ascii=False),flush=True)
    print("PASS: V19.3 pilot. Holdout untouched. Candidate quality requires independent manual evaluation.")

if __name__=="__main__":
    main()
