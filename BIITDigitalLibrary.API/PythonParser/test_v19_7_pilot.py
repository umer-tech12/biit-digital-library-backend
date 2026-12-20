"""V19.7 diagnostic recovery + exact V19.6 regression parity.
Previously evaluated 2025/3 is development data, not a fresh holdout.
All 16 regression PDFs are required unless --local-partial is explicit.
"""
import argparse
import collections
import copy
import json
from pathlib import Path

import pymupdf
import parser_candidate_v19_7 as v197
import parser_candidate_v19_6 as v196
import test_v19_5_pilot as t195
import test_v19_3_pilot as t193
import score_v19_4_holdout as score

v19,v195=t195.v19,t195.v195
check=t195.check
FINGERPRINTS=dict(t195.FINGERPRINTS, **{
    "parser_candidate_v19_5.py":"5a63e9c09a6d30c2799bea1e647ad0a3bc568865f7764217a8c3ed3827619cab",
    "parser_candidate_v19_6.py":"58691447be05042668e3e526557e725077062cb249f9f9d57eb2ceb11489366d",
    "score_v19_4_holdout.py":"fdc7d0738e114f758459c949b1bbc5e5009360ba30ec7f9f162a333939a3f819",
})
DIAGNOSTIC_SHA="a6041c44c68de6b60ab4c2357dd42e814be356ea859425c063bc72f2ca6f8163"
TRUTH_SHA="cfda8ac6577006bca67e68f02d7459ea0ad57a919bbde705870ba34ac9362971"
RESULT_SHA="131f4ae43463b04d505aaed1600a41545c07d8c2384840dcae3f32a2573d560a"
EXPECTED=[(7,11,2,9),(12,17,5,16),(18,24,3,14),(25,29,4,26),(30,40,3,21),(41,50,8,20),(51,60,5,20),(61,69,7,19),(70,81,2,26)]
COUNTS=(204,203,1,242)
REGRESSION={
    "is-2024-3":t195.t194.FROZEN["IS_2024_3"][0],
    "is-2025-2":t195.t194.FROZEN["IS_2025_2"][0],
    "is-2024-4":t195.DIAGNOSTIC["2024_4"][0],
    "is-2025-4":t195.DIAGNOSTIC["2025_4"][0],
    "is-2024-5":"10456b4f6e780129541d97fa43e41ffb34835762fddec2653182d8bd6ab2110d",
    "is-2025-6":"5e0b5e42ad7b3870744836d6c95365d7934e088bc1febd5fb37275dc1d38bbe6",
    "is-2024-2":"ecad28547bfb993dbc4277f41981bc0d506db091f3eae03d50dc5809c8193ead",
    "cacm":t193.REGRESSION["CACM"][0],
    "security":t193.REGRESSION["Security"][0],
    "tse":t193.REGRESSION["TSE"][0],
}


def norm_block(block):
    b=copy.deepcopy(block)
    b.pop("ArticleIndex")
    for m in b["Markers"]:m.pop("MarkerId")
    return b


def integrity_inputs(pdf,truth,previous):
    for label,p,h in (("diagnostic PDF",pdf,DIAGNOSTIC_SHA),
                      ("reviewed diagnostic truth",truth,TRUTH_SHA),
                      ("frozen V19.6 prediction",previous,RESULT_SHA)):
        check(label+" identity",v19.sha256_file(p)==h)


def guard_tests(pdf):
    with pymupdf.open(pdf) as doc:
        starts,lines=v196.find_starts(doc)
        candidates=v197.discover(doc,starts,lines)
        check("source-confirmed alternate start",len(candidates)==1 and candidates[0][0]==12)
        new=candidates[0]
        check("unique independent split",[(x[0],y[0]) for x,y in v197.select_splits(starts,candidates,lines,len(doc))]==[(7,12)])
        check("duplicate alternate start rejected",v197.select_splits(starts,candidates+candidates,lines,len(doc)) is None)
        same_title=(new[0],starts[0][1],new[2],new[3])
        check("duplicate TOC title rejected",v197.select_splits(starts,[same_title],lines,len(doc)) is None)
        same_page=(starts[0][0],new[1],new[2],new[3])
        check("existing page conflict rejected",v197.select_splits(starts,[same_page],lines,len(doc)) is None)
        another=(13,"Synthetic competing article",new[2],new[3])
        check("multiple alternatives in same interval rejected",v197.select_splits(starts,[new,another],lines,len(doc)) is None)
        missing=dict(lines);missing[17]=[x for x in lines[17] if x[1]!="REFERENCES"]
        check("missing second bibliography heading rejected",v197.select_splits(starts,candidates,missing,len(doc)) is None)
        duplicate=dict(lines);duplicate[17]=lines[17]+[next(x for x in lines[17] if x[1]=="REFERENCES")]
        check("duplicate bibliography heading rejected",v197.select_splits(starts,candidates,duplicate,len(doc)) is None)
        no_byline=dict(lines)
        no_byline[12]=[(b,t,[s for s in ss if not v195.byfont(s,new[3][2])])
                       for b,t,ss in lines[12]]
        no_byline[12]=[x for x in no_byline[12] if x[2]]
        check("alternate title without ordered byline rejected",not v197.discover(doc,starts,no_byline))
        alt=(new[3][0],"Montserrat-Bold",*new[3][2:])
        check("alternate title without TOC rejected",v195.start(lines[12],alt,[[],[]]) is None)


def diagnostic(pdf,base,truthpath,previous):
    integrity_inputs(pdf,truthpath,previous)
    old=score.readj(previous.read_bytes())
    check("V19.6 frozen baseline counts",t195.actual(old)[0]==(7,17,2,0) and
          tuple(old["InTextCitationAnalysis"]["Summary"][k] for k in t195.KEYS)==(177,176,1,201))
    guard_tests(pdf)
    r=v197.run(pdf,base);a=r["InTextCitationAnalysis"]
    print("ACTUAL:",t195.actual(r),a["Summary"],flush=True)
    check("nine nonoverlapping source-checked article ranges",t195.actual(r)==EXPECTED and a["LayoutProfile"]==v196.MIXED)
    t195.check_integrity("2025_3",pdf,r,COUNTS)
    check("first two complete owner bylines",
          r["Articles"][0]["Authors"]==["Tianxing Wang","Can Wang"] and
          r["Articles"][1]["Authors"]==["Mohammad Nadeem","Shahab Saquib Sohail","Erik Cambria","Björn W. Schuller","Amir Hussain"])
    check("first two independent reference inventories",
          [b["SourceLabels"] for b in a["IntelligentSystemsMetadataAudit"]["Bibliographies"][:2]]==[list(range(1,10)),list(range(1,17))])
    check("all nine independent article profiles accepted",all(x["AcceptedForPilot"] for x in a["LayoutEvidence"]["ArticleProfiles"]))
    check("source-verified alternate-title recovery audit",len(a["ArticleBoundaryRecoveryAudit"])==1 and a["ArticleBoundaryRecoveryAudit"][0]["RecoveredStartPdfPage"]==12)
    check("seven later article metadata records unchanged",old["Articles"][1:]==r["Articles"][2:])
    check("seven later citation blocks unchanged except shifted article index and regenerated marker IDs",
          [norm_block(b) for b in old["InTextCitationAnalysis"]["Articles"][1:]]==[norm_block(b) for b in a["Articles"][2:]])
    check("recovered first and second article marker ownership",[len(b["Markers"]) for b in a["Articles"][:2]]==[9,18])
    check("skipped entries reduced from 18 to 7",sum(len(b["SkippedPages"]) for b in a["Articles"])==7)
    truth=score.readj(truthpath.read_bytes())
    ms=list(t195.marker_dict(r).values())
    for metric in ("Location","ExactGroup","Mention","MappedOnlyLocation","MappedOnlyExactGroup","MappedOnlyMention"):
        counts=collections.Counter()
        for page in truth["Pages"]:
            if page["Test"]!="2025_3":continue
            n=page["PdfPage"]
            t=[score.item(m) for m in truth["Markers"] if m["Test"]=="2025_3" and m["PdfPage"]==n]
            pr=[dict(Id=m["MarkerId"],BBox=m["BBox"],Labels=[x["SourceReferenceLabel"] for x in m["ReferenceTargets"]],ReviewStatus=m["ReviewStatus"])
                for m in ms if m["PdfPage"]==n]
            row,_=score.compare(t,pr,metric)
            counts.update({k:row[k] for k in ("TP","FP","FN")})
        expected=19 if metric.endswith("Mention") else 12
        check("reused 4-page diagnostic "+metric,tuple(counts[k] for k in ("TP","FP","FN"))==(expected,0,0))
    integrity_inputs(pdf,truthpath,previous)


def parity(pdf,base,digest):
    check(pdf.name+" exact regression identity",v19.sha256_file(pdf)==digest)
    old=v196.run(pdf,base);new=v197.run(pdf,base)
    new["InTextCitationAnalysis"]["Version"]=old["InTextCitationAnalysis"]["Version"]
    check(pdf.name+" full V19.6 parity except version",old==new)
    check(pdf.name+" unchanged",v19.sha256_file(pdf)==digest)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ("is-2025-3","diagnostic-truth","previous-result"):
        p.add_argument("--"+arg,type=Path,required=True)
    for arg in REGRESSION:p.add_argument("--"+arg,type=Path)
    p.add_argument("--previous-development",type=Path)
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    p.add_argument("--local-partial",action="store_true",help="Explicitly incomplete local regression run; not a full pilot PASS")
    a=p.parse_args()
    paths={f:Path(__import__(f[:-3]).__file__) for f in FINGERPRINTS}
    for f,h in FINGERPRINTS.items():check(f+" frozen",v19.sha256_file(paths[f])==h)
    check("baseline is verified imported version",v19.sha256_file(a.baseline)==FINGERPRINTS["parser_candidate_v18_1.py"])
    fixtures=[];missing=[]
    for arg,digest in REGRESSION.items():
        pdf=getattr(a,arg.replace("-","_"))
        if pdf is None or not pdf.is_file():missing.append(arg)
        else:fixtures.append((pdf,digest))
    for prefix in ("01","03","05","07","09","12"):
        ps=list(a.previous_development.glob(prefix+"_*.pdf")) if a.previous_development else []
        if len(ps)!=1:missing.append("development-"+prefix)
        else:fixtures.append((ps[0],t193.DEVELOPMENT[prefix][0]))
    if missing and not a.local_partial:p.error("Missing required regression fixtures: "+", ".join(missing))
    if missing:print("LOCAL PARTIAL; missing: "+", ".join(missing),flush=True)
    diagnostic(a.is_2025_3,a.baseline,a.diagnostic_truth,a.previous_result)
    for pdf,digest in fixtures:parity(pdf,a.baseline,digest)
    for f,h in FINGERPRINTS.items():check(f+" unchanged",v19.sha256_file(paths[f])==h)
    print(f"PASS: {len(fixtures)}/16 V19.6 regression fixtures",flush=True)
    print("PASS: V19.7 diagnostic and "+("partial local regression" if missing else "full regression")+" pilot. No fresh independent accuracy claim.",flush=True)


if __name__=="__main__":main()
