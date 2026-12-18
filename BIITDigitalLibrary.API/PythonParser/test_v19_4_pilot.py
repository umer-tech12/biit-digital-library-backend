"""Frozen development fixtures and unchanged V19.3 legacy outputs; no holdout access."""
import argparse
import collections
import json
import tempfile
from pathlib import Path
import pymupdf
import parser_candidate_v19 as v19
import parser_candidate_v19_3 as v193
import parser_candidate_v19_4 as v194

FROZEN = {
 "IS_2024_3": ("072725bccdfb156183463911ea3fead285a8f631b0f67c6c23620783605c169b",[(7,14,2,23),(15,21,3,12),(22,26,6,23),(28,36,5,20),(37,46,6,19),(47,55,3,20),(56,64,6,20),(65,74,3,20),(75,78,1,7)],(201,198,3,225),[(7,"1",[1]),(16,"4,5",[4,5]),(78,"7",[7])]),
 "IS_2025_2": ("c4dc6f43ad873765c0313bc957015a106efb70699970a9d87fd8941b5f4da79a",[(7,9,4,11),(10,16,1,23),(17,24,5,15),(25,28,1,5),(29,36,5,16),(37,46,3,20),(47,56,2,26),(57,65,6,20)],(176,168,8,178),[(7,"7",[7]),(12,"13,14",[13,14]),(62,"14",[14])]),
}
KEYS=("DetectedMarkers","MappedCandidateMarkers","NeedsReviewMarkers","MappedCandidateMentions")
FINGERPRINTS={
 "parser_candidate_v18_1.py":"dd08ed5d0f59d03356174c00e0e7398ccea3ae1dd2814045881081e5d847a4b6",
 "parser_candidate_v19.py":"b4bdc0a3fa05c4b97143cb2f6faae593bc39536f0a3c19c3c446992becd010cb",
 "parser_candidate_v19_1.py":"6edcf232cc1c75a446d7e86897909f687957f6b6bb33a337ba36638f1da33a3b",
 "parser_candidate_v19_2.py":"60e39867ef8867ecdab88036ff989c318fa3aed528a332311bf13900b6818145",
 "parser_candidate_v19_3.py":"fea666f8efbc14f989e07130c73fdb72da8c26c290c20aa760e4fd5d9bb7f2ca",
}
def check(label,condition):
    if not condition:raise AssertionError(label)
    print("PASS:",label,flush=True)
def dev(name,pdf,baseline):
    digest,expected,counts,examples=FROZEN[name]
    check(name+" exact development PDF",v19.sha256_file(pdf)==digest)
    r=v194.run(pdf,baseline);a=r["InTextCitationAnalysis"]
    check(name+" supported profile and publication name",a["PublicationSupportedForPilot"] and r["Magazine"]["Name"]==v194.PUBLICATION)
    actual=[(x["PFrom"],x["PTo"],len(x["Authors"]),len(x["ArticleReferences"])) for x in r["Articles"]]
    print(name,"ACTUAL:",actual,a["Summary"],flush=True)
    check(name+" source-checked article ranges, author and reference counts",actual==expected)
    check(name+" candidate count regression",tuple(a["Summary"][k] for k in KEYS)==counts)
    check(name+" bibliographies match independent local numbered-label inventory",all(x["SourceLabels"]==x["ObservedNumberedLabels"] and x["Status"]=="geometry_candidates" and not x["UnparsedLabels"] for x in a["IntelligentSystemsMetadataAudit"]["Bibliographies"]))
    if name=="IS_2024_3":
        check("2024 first author and apostrophe preserved",r["Articles"][0]["Authors"]==["Przemysław Kazienko","Erik Cambria"] and r["Articles"][-1]["Authors"]==["Daniel E. O’Leary"])
    else:
        check("2025 mixed-font comma byline separated",r["Articles"][-1]["Authors"]==["Siyan Guo","Cong Zhao","Shusen Yang","Yingying Liang","Yimeng Wang","Qing Han"])
    owners=collections.Counter(p for b in a["Articles"] for p in b["ReadingPages"])
    ms=[];mapped=[]
    with pymupdf.open(pdf) as doc:
        for b,article in zip(a["Articles"],r["Articles"]):
            refs=article["ArticleReferences"];local=collections.Counter()
            for m in b["Markers"]:
                ms.append(m);n=m["PdfPage"]
                assert n in b["ReadingPages"] and owners[n]==1
                assert pymupdf.Rect(0,0,doc[n-1].cropbox.width,doc[n-1].cropbox.height).contains(pymupdf.Rect(m["BBox"]))
                if m["ReviewStatus"]=="mapped_candidate":
                    mapped.append(m)
                    for t in m["ReferenceTargets"]:
                        j=t["ReferenceIndex"]
                        assert type(j)==int and 0<=j<len(refs) and refs[j]["ref_no"]==t["ReferenceNumber"]
                        local[str(t["ReferenceNumber"])]+=1
                else:assert m["ReviewStatus"]=="needs_review" and m["ReviewReasons"]
            assert dict(local)==b["MappedCandidateMentionsByReference"]
    check(name+" marker coordinates, local indices, unique ownership and summary",len({m["MarkerId"] for m in ms})==len(ms)==counts[0] and len(mapped)==counts[1] and len(ms)-len(mapped)==counts[2] and sum(len(m["ReferenceTargets"]) for m in mapped)==counts[3])
    for n,raw,labels in examples:
        check(name+f" visually sampled page {n} marker {raw}",any(m["PdfPage"]==n and m["RawMarker"]==raw and [t["ReferenceNumber"] for t in m["ReferenceTargets"]]==labels for m in mapped))
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/"annotated.pdf";v19.write_highlight_pdf(pdf,dest,a)
        with pymupdf.open(dest) as doc:
            check(name+" copied PDF annotation count",sum(1 for p in doc for x in p.annots() if x.info.get("title")=="V19 unverified citation candidate")==len(ms))
    check(name+" source unchanged",v19.sha256_file(pdf)==digest)
    return {"Test":name,"ArticleCount":len(r["Articles"]),"Authors":sum(len(x["Authors"]) for x in r["Articles"]),"References":sum(len(x["ArticleReferences"]) for x in r["Articles"]),**a["Summary"]}
def parity(pdf,baseline):
    digest=v19.sha256_file(pdf)
    old=v193.run(pdf,baseline);new=v194.run(pdf,baseline)
    new["InTextCitationAnalysis"]["Version"]=old["InTextCitationAnalysis"]["Version"]
    check(pdf.name+" full V19.3 output parity except new version",new==old)
    check(pdf.name+" PDF unchanged",v19.sha256_file(pdf)==digest)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--is-2024-3",required=True,type=Path)
    p.add_argument("--is-2025-2",required=True,type=Path)
    p.add_argument("--previous-development",required=True,type=Path)
    p.add_argument("--cacm",required=True,type=Path);p.add_argument("--security",required=True,type=Path);p.add_argument("--tse",required=True,type=Path)
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    a=p.parse_args()
    # The prior Windows checkpoint used these exact physical fingerprints.
    for file,digest in FINGERPRINTS.items():check(file+" frozen",v19.sha256_file(a.baseline.with_name(file))==digest)
    report=[dev("IS_2024_3",a.is_2024_3,a.baseline),dev("IS_2025_2",a.is_2025_2,a.baseline)]
    for prefix in ("01","03","05","07","09","12"):
        paths=list(a.previous_development.glob(prefix+"_*.pdf"))
        if len(paths)!=1:p.error("Expected exactly one development file for "+prefix)
        # Reuse the audited fixture digest, not a filename-only check.
        import test_v19_3_pilot as t
        check(prefix+" prior development identity",v19.sha256_file(paths[0])==t.DEVELOPMENT[prefix][0])
        parity(paths[0],a.baseline)
    import test_v19_3_pilot as t
    for label,path in (("CACM",a.cacm),("Security",a.security),("TSE",a.tse)):
        check(label+" prior fixture identity",v19.sha256_file(path)==t.REGRESSION[label][0])
        parity(path,a.baseline)
    print("REPORT:",json.dumps(report,ensure_ascii=False),flush=True)
    print("PASS: V19.4 development pilot; fresh holdout untouched; independent evaluation pending.",flush=True)
if __name__=="__main__":main()
