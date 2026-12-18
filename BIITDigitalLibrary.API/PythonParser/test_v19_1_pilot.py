"""Regression and targeted source checks for the exact three pilot fixtures."""
import argparse
import collections
import json
import tempfile
from pathlib import Path

import pymupdf
import parser_candidate_v19 as old
import parser_candidate_v19_1 as new

CACM_HASH="6fa1ea8f1cc4c4e40364a23566f1cceb19403654f301b895ceb0c6083c8a4690"

def check(label, condition):
    if not condition:
        raise AssertionError(label)
    print("PASS:", label)

def verify(pdf, baseline, pub, totals, expected_counts):
    check(pub+" exact fixture",old.sha256_file(pdf)==new.FIXTURES[pub])
    before=old.load_baseline(baseline).parse_magazine_pdf(str(pdf))
    result=new.run(pdf,baseline)
    data=result.pop("InTextCitationAnalysis")
    check(pub+" all original fields unchanged",result==before)
    check(pub+" baseline totals",(len(result["Articles"]),sum(len(a["Authors"]) for a in result["Articles"]),sum(len(a["ArticleReferences"]) for a in result["Articles"]))==totals)
    check(pub+" candidate count regression",tuple(data["Summary"][k] for k in ("DetectedMarkers","MappedCandidateMarkers","NeedsReviewMarkers","MappedCandidateMentions"))==expected_counts)
    markers=[m for a in data["Articles"] for m in a["Markers"]]
    check(pub+" distinct marker IDs",len({m["MarkerId"] for m in markers})==len(markers))
    check(pub+" mapped candidates resolve to local reference indices",all(
        result["Articles"][a["ArticleIndex"]]["ArticleReferences"][t["ReferenceIndex"]]["ref_no"]==t["ReferenceNumber"]
        for a in data["Articles"] for m in a["Markers"] if m["ReviewStatus"]=="mapped_candidate" for t in m["ReferenceTargets"]))
    check(pub+" candidate mention accounting",sum(len(m["ReferenceTargets"]) for m in markers if m["ReviewStatus"]=="mapped_candidate")==data["Summary"]["MappedCandidateMentions"])
    check(pub+" all marker pages belong to article reading pages",all(m["PdfPage"] in a["ReadingPages"] for a in data["Articles"] for m in a["Markers"]))
    with pymupdf.open(pdf) as doc:
        check(pub+" boxes inside page coordinates",all(1<=m["PdfPage"]<=len(doc) and pymupdf.Rect(0,0,m["PageGeometry"]["PageWidth"],m["PageGeometry"]["PageHeight"]).contains(pymupdf.Rect(m["BBox"])) for m in markers))
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/"annotated.pdf"
        old.write_highlight_pdf(pdf,dest,data)
        with pymupdf.open(dest) as doc:
            actual=sum(1 for p in doc for a in p.annots() if a.info.get("title")=="V19 unverified citation candidate")
            check(pub+" annotated copy has one box per marker",actual==len(markers))
    check(pub+" source PDF hash unchanged",old.sha256_file(pdf)==new.FIXTURES[pub])
    print("SUMMARY:",json.dumps(data["Summary"],sort_keys=True))
    return data,result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cacm",required=True,type=Path)
    p.add_argument("--security",required=True,type=Path)
    p.add_argument("--tse",required=True,type=Path)
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    a=p.parse_args()
    check("Audited V18.1 blob",old.git_blob_hash(a.baseline)==old.BASELINE_BLOB)
    check("Exact ACM fixture",old.sha256_file(a.cacm)==CACM_HASH)
    check("Grouped brackets and bracket ranges",new.parse_brackets("[3], [7]")==[3,7] and new.parse_brackets("[1]–[3], [5]")==[1,2,3,5] and new.parse_brackets("[1–3,5]")==[1,2,3,5])
    check("Reject invalid bracket labels",all(new.parse_brackets(s) is None for s in ("[0]","[3]-[1]","[1]-[999]","[A1]","[2x]")))
    check("Appendix label stays distinct",new.security_labels("A1")==["A1"] and new.security_labels("1")==["1"])
    b=old.load_baseline(a.baseline).parse_magazine_pdf(str(a.cacm))
    prior=old.add_analysis(b,a.cacm,a.baseline)
    now=new.run(a.cacm,a.baseline)
    now["InTextCitationAnalysis"].pop("LayoutProfile")
    now["InTextCitationAnalysis"]["Version"]=old.VERSION
    check("Entire ACM V19 output unchanged except version/profile metadata",now==prior)
    s,sbase=verify(a.security,a.baseline,new.SECURITY,(10,36,143),(151,150,1,160))
    ar=s["Articles"][1]
    appendix=[m for m in ar["Markers"] if m["PdfPage"]==10]
    check("Metaverse page 10 A1-A6 separate from reference 1",len(appendix)==6 and {m["RawMarker"] for m in appendix}=={f"A{i}" for i in range(1,7)} and all(m["ReviewStatus"]=="mapped_candidate" and m["ReferenceTargets"][0]["ReferenceNumber"]==int(m["RawMarker"][1:])+1 for m in appendix))
    check("A1 maps to Cayir bibliography, not numeric reference 1","Cayir" in " ".join(sbase["Articles"][1]["ArticleReferences"][1]["ReferredAuthors"]))
    missing=[m for m in s["Articles"][0]["Markers"] if m["RawMarker"]=="A1"]
    check("Missing first-article appendix A1 withheld",len(missing)==1 and missing[0]["PdfPage"]==8 and missing[0]["ReviewStatus"]=="needs_review" and missing[0]["ReferenceTargets"][0]["ReferenceIndex"] is None)
    last=s["Articles"][-1]
    check("Friction Matters actual reading order",last["ReadingPages"]==[78,76,77] and sbase["Articles"][-1]["PFrom"]==sbase["Articles"][-1]["PTo"]==78)
    check("Friction Matters thirteen mentions on pages 78 and 76, none in page 77 bibliography",len(last["Markers"])==13 and {m["PdfPage"] for m in last["Markers"]}=={76,78} and {m["RawMarker"] for m in last["Markers"]}=={str(i) for i in range(1,14)})
    check("Friction continuation not assigned to Evaluating Security",s["Articles"][-2]["ReadingPages"]==[71,72,73,74])
    check("Repeated Security reference 1 counted five times",s["Articles"][7]["MappedCandidateMentionsBySourceLabel"]["1"]==5)
    t,tbase=verify(a.tse,a.baseline,new.TSE,(43,76,1396),(1296,1275,21,1592))
    first=t["Articles"][0]
    check("TSE grouped page 6 [3], [7]",any(m["PdfPage"]==6 and [x["ReferenceNumber"] for x in m["ReferenceTargets"]]==[3,7] and m["ReviewStatus"]=="mapped_candidate" for m in first["Markers"]))
    check("TSE repeated reference 3 has two occurrences",first["MappedCandidateMentionsByReference"]["3"]==2)
    check("TSE page 10 bibliography excluded",not any(m["PdfPage"]==10 for m in first["Markers"]))
    other=new.add_analysis(sbase,a.cacm,a.baseline,[])["InTextCitationAnalysis"]
    check("Unaudited IEEE fixture fails closed",not other["PublicationSupportedForPilot"] and other["Summary"]["DetectedMarkers"]==0)
    print("PASS: V19.1 pilot acceptance checks. Human review remains required.")

if __name__=="__main__":
    main()
