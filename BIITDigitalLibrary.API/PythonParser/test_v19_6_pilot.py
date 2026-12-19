"""Mixed-layout diagnostic and exact V19.5 regression parity. Not holdout accuracy."""
import argparse
import collections
import json
from pathlib import Path
import pymupdf
import parser_candidate_v19_6 as v196
import test_v19_5_pilot as t195
import test_v19_3_pilot as t193
import score_v19_4_holdout as score

v19,v195=t195.v19,t195.v195
check=t195.check
FINGERPRINTS=dict(t195.FINGERPRINTS, **{
    "parser_candidate_v19_5.py":"5a63e9c09a6d30c2799bea1e647ad0a3bc568865f7764217a8c3ed3827619cab",
    "score_v19_4_holdout.py":"fdc7d0738e114f758459c949b1bbc5e5009360ba30ec7f9f162a333939a3f819"})
TRUTH_REVIEWED="2c6de8ae5576ce3461aa6cb13400b12fe0803eff716cad14e71a0acdcc664709"
TRUTH_DRAFT="92bc718f976bb5c1937d3218820f03e3c8fdf8108745226b3c000dec1e62354e"
DIAGNOSTIC_SHA="10456b4f6e780129541d97fa43e41ffb34835762fddec2653182d8bd6ab2110d"
EXPECTED=[(7,13,3,13),(14,21,5,43),(22,26,2,20),(27,38,3,19),(39,48,4,20),(49,58,4,24),(59,67,3,19),(68,79,6,20),(80,83,1,7),(84,91,4,15)]
COUNTS=(274,272,2,325)


def diagnostic(pdf,base,truthpath,allow_draft):
    check("exact 2024/5 diagnostic PDF",v19.sha256_file(pdf)==DIAGNOSTIC_SHA)
    old=v195.run(pdf,base)
    check("V19.5 unsupported with zero markers",not old["InTextCitationAnalysis"]["PublicationSupportedForPilot"] and old["InTextCitationAnalysis"]["Summary"]["DetectedMarkers"]==0)
    r=v196.run(pdf,base);a=r["InTextCitationAnalysis"]
    print("ACTUAL:",t195.actual(r),a["Summary"],flush=True)
    check("mixed issue recovered with unique article ranges and source label inventories",t195.actual(r)==EXPECTED and a["LayoutProfile"]==v196.MIXED)
    t195.check_integrity("2024_5",pdf,r,COUNTS)
    check("five articles in each profile",collections.Counter(b["LayoutProfile"] for b in a["Articles"])=={"is_adelle_superscript":5,"is_adv_superscript":5})
    check("all ten article-profile evidence checks accepted",all(x["AcceptedForPilot"] for x in a["LayoutEvidence"]["ArticleProfiles"]))
    first=a["IntelligentSystemsMetadataAudit"]["Bibliographies"][0]
    check("p13 heading variant and labels 1..13",first["HeadingFontVariant"]=="Montserrat-Bold" and first["SourceLabels"]==list(range(1,14)))
    ms=list(t195.marker_dict(r).values())
    table=[m for m in ms if m.get("Context")=="table"]
    check("p30 and p31 rotated table labels with unique physical markers",collections.Counter((m["PdfPage"],m["RawMarker"]) for m in table)==collections.Counter([(30,str(i)) for i in (1,2,3,8,9,12,13,14)]+[(31,"4"),(31,"15")]) and all(m["ReviewStatus"]=="mapped_candidate" for m in table))
    c=next(b for b in a["Articles"] if b["ReadingPages"][0]==27)
    check("rotated table markers confined to source article",all(m["MarkerId"] in {x["MarkerId"] for x in c["Markers"]} for m in table))
    # Fail closed on a simulated second match at the same article start.
    with pymupdf.open(pdf) as doc:
        starts,lines=v196.find_starts(doc)
        foreign=next(x[3] for x in starts if x[3][0]!=starts[0][3][0])
        conflict=starts+[(starts[0][0],starts[0][1],starts[0][2],foreign)]
        ambiguous=v196.mixed(old,pdf,base,doc,conflict,lines)["InTextCitationAnalysis"]
        check("simulated overlapping TOC ownership fails closed",not ambiguous["PublicationSupportedForPilot"] and ambiguous["Summary"]["DetectedMarkers"]==0)
        altered=dict(lines);h=next(x for x in lines[13] if x[1]=="REFERENCES");altered[13]=lines[13]+[h]
        refs,_,_,mapping=v196.bibliography(doc,altered,list(range(7,14)),starts[0][3],v19.load_baseline(base))
        check("simulated duplicate alternate heading withheld",not refs and not mapping)
    digest=score.fsha(truthpath).lower()
    check("frozen diagnostic truth identity",digest==TRUTH_REVIEWED or allow_draft and digest==TRUTH_DRAFT)
    print("Diagnostic annotation source:","reviewed" if digest==TRUTH_REVIEWED else "local draft; Windows reviewed reproduction pending",flush=True)
    truth=score.readj(truthpath.read_bytes())
    for metric,expected in (("Location",15),("ExactGroup",15),("Mention",16),("MappedOnlyLocation",15),("MappedOnlyExactGroup",15),("MappedOnlyMention",16)):
        counts=collections.Counter()
        for page in truth["Pages"]:
            if page["Test"]!="2024_5":continue
            n=page["PdfPage"]
            t=[score.item(m) for m in truth["Markers"] if m["Test"]=="2024_5" and m["PdfPage"]==n]
            pr=[dict(Id=m["MarkerId"],BBox=m["BBox"],Labels=[x["SourceReferenceLabel"] for x in m["ReferenceTargets"]],ReviewStatus=m["ReviewStatus"]) for m in ms if m["PdfPage"]==n]
            row,_=score.compare(t,pr,metric);counts.update({k:row[k] for k in ("TP","FP","FN")})
        check("reused diagnostic 4-page "+metric,tuple(counts[k] for k in ("TP","FP","FN"))==(expected,0,0))
    check("source and diagnostic truth unchanged",v19.sha256_file(pdf)==DIAGNOSTIC_SHA and score.fsha(truthpath).lower()==digest)


def parity(pdf,base,digest):
    check(pdf.name+" exact regression identity",v19.sha256_file(pdf)==digest)
    old=v195.run(pdf,base);new=v196.run(pdf,base)
    new["InTextCitationAnalysis"]["Version"]=old["InTextCitationAnalysis"]["Version"]
    check(pdf.name+" full V19.5 parity except version",new==old)
    check(pdf.name+" PDF unchanged",v19.sha256_file(pdf)==digest)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("is-2024-5","diagnostic-truth","is-2024-3","is-2025-2","is-2024-4","is-2025-4","previous-development","cacm","security","tse"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--is-2025-6",type=Path,help="Previous supported holdout, now regression only")
    p.add_argument("--allow-local-draft",action="store_true",help="Local development only; do not use instead of reviewed truth on Windows")
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"));a=p.parse_args()
    paths={f:Path(getattr(__import__(f[:-3]),"__file__")) for f in FINGERPRINTS if f!="score_v19_4_holdout.py"}
    paths["score_v19_4_holdout.py"]=Path(score.__file__)
    for f,h in FINGERPRINTS.items():check(f+" frozen",v19.sha256_file(paths[f])==h)
    check("baseline is the verified imported version",v19.sha256_file(a.baseline)==FINGERPRINTS["parser_candidate_v18_1.py"])
    diagnostic(a.is_2024_5,a.baseline,a.diagnostic_truth,a.allow_local_draft)
    for pdf,digest in ((a.is_2024_3,t195.t194.FROZEN["IS_2024_3"][0]),(a.is_2025_2,t195.t194.FROZEN["IS_2025_2"][0]),(a.is_2024_4,t195.DIAGNOSTIC["2024_4"][0]),(a.is_2025_4,t195.DIAGNOSTIC["2025_4"][0])):parity(pdf,a.baseline,digest)
    for prefix in ("01","03","05","07","09","12"):
        paths_found=list(a.previous_development.glob(prefix+"_*.pdf"))
        if len(paths_found)!=1:p.error("Expected one development PDF for "+prefix)
        parity(paths_found[0],a.baseline,t193.DEVELOPMENT[prefix][0])
    for label,pdf in (("CACM",a.cacm),("Security",a.security),("TSE",a.tse)):parity(pdf,a.baseline,t193.REGRESSION[label][0])
    if a.is_2025_6:parity(a.is_2025_6,a.baseline,"5e0b5e42ad7b3870744836d6c95365d7934e088bc1febd5fb37275dc1d38bbe6")
    else:print("NOTE: 2025/6 optional regression not available in this run",flush=True)
    for f,h in FINGERPRINTS.items():check(f+" unchanged",v19.sha256_file(paths[f])==h)
    print("PASS: V19.6 diagnostic and regression pilot. No fresh independent accuracy claim.",flush=True)

if __name__=="__main__":main()
