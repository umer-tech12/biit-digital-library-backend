"""V19.8 targeted diagnostic and V19.7 regression parity.
Default: all 19 prior full-PDF regression fixtures on Windows.
--local-partial --fixture-dir explicitly allows an incomplete local run.
No fresh holdout accuracy claim and no database writes.
"""
import argparse
import collections
import concurrent.futures
import copy
import json
from pathlib import Path

import pymupdf
import parser_candidate_v19_8 as v198
import parser_candidate_v19_7 as v197
import test_v19_7_pilot as t197

v19, v195, v194 = v198.v19, v198.v195, v198.v194
t195, score, check = t197.t195, t197.score, t197.check
FINGERPRINTS = dict(t197.FINGERPRINTS, **{
    "parser_candidate_v19_7.py": "bc1e67a4cc69f09fbcfc8bbb3e65b385fab7b73920322a2802497f42de256c9a",
    "test_v19_7_pilot.py": "f255a37433c31d02974b752e0d42f37bcbcb7c00de2e2739b3cd3d2daf5b96f2",
})
DIAGNOSTIC_SHA = "f94d003daaeeb2e02fa06cb873c3d8816913849891e38d60b99e5f7dd700203c"
TRUTH_SHA = "deb9a9336faf77fbbaad83c26ffe8a11673a86b17f973a9df306e2a2e1a21b01"
RESULT_SHA = "c839ddea7e23cf021787a850a48557e134c3a55948e43bb06fd5abf6d6d98d4e"
EXPECTED = [(7,17,6,20),(18,26,2,15),(27,35,5,20),(36,46,5,20),
            (47,53,4,16),(54,58,5,10),(59,63,4,10),(64,71,4,11)]
COUNTS = (206,203,3,217)
REGRESSION = dict(t197.REGRESSION, **{
    "is-2025-3": t197.DIAGNOSTIC_SHA,
    "is-2024-6": "aa9ec60d4cd16b470aef497b172d470120488e0ee24af61405315ce611af0943",
    "is-2025-1": "d90944ff2e0288937d83fbccf2b68efe46d4a33dda5761e5116ddda2af18292b",
})


def guards(pdf, old):
    with pymupdf.open(pdf) as doc:
        toc = [v198.v193.page_lines(doc[i]) for i in range(2,4)]
        lines = v198.v193.page_lines(doc[53])
        layout = v198.LAYOUT
        frozen = copy.deepcopy(lines)
        check("original ordered byline rejects punctuation anomaly", v195.start(lines,layout,toc) is None)
        normalized, bbox = v198.normalize_affiliation_period(lines,layout)
        check("exactly one affiliation period removed in line copy", bbox is not None and
              sum(len(s) for _,_,s in normalized)==sum(len(s) for _,_,s in lines)-1 and lines==frozen)
        check("recovered full ordered byline", v198.recover_start(lines,toc)[1]==[
            "Mengjia Niu","Jiawen Zhu","Hezhe Qiao","Hamed Haddadi","Guansong Pang"])
        check("no recovery when original already accepts", v198.recover_start(normalized,toc) is None)
        check("missing TOC rejected", v198.recover_start(lines,[[],[]]) is None)
        check("duplicate TOC rejected", v198.recover_start(lines,toc+toc) is None)
        def modified_dot(change):
            ls=copy.deepcopy(lines)
            for _,_,spans in ls:
                if len(spans)>=3 and spans[-1]["text"].strip()=="." and v195.byfont(spans[-2],layout[2]+"Itali"):
                    change(spans)
                    break
            return ls
        check("genuine initial is never stripped", v198.normalize_affiliation_period(
            modified_dot(lambda ss: ss[-1].update(text="J.")),layout)[1] is None)
        check("nonadjacent punctuation rejected", v198.normalize_affiliation_period(
            modified_dot(lambda ss: ss[-1].update(bbox=(ss[-1]["bbox"][0]+8,*ss[-1]["bbox"][1:]))),layout)[1] is None)
        check("different baseline rejected", v198.normalize_affiliation_period(
            modified_dot(lambda ss: ss[-1].update(origin=(ss[-1]["origin"][0],ss[-1]["origin"][1]+3))),layout)[1] is None)
        check("nonitalic predecessor rejected", v198.normalize_affiliation_period(
            modified_dot(lambda ss: ss[-2].update(font=layout[2])),layout)[1] is None)
        check("nonterminal period rejected", v198.normalize_affiliation_period(
            modified_dot(lambda ss: ss.append(copy.deepcopy(ss[-1]))),layout)[1] is None)
        wrong=copy.deepcopy(lines)
        for _,_,spans in wrong:
            for s in spans:
                if s["text"].strip()=="Hamed Haddadi":s["text"]="Other Author"
        check("wrong author rejected despite punctuation normalization", v198.recover_start(wrong,toc) is None)
        reordered=copy.deepcopy(lines)
        for _,_,spans in reordered:
            for s in spans:
                if s["text"].strip()=="Hamed Haddadi":s["text"]="Guansong Pang"
                elif s["text"].strip()=="Guansong Pang":s["text"]="Hamed Haddadi"
        check("reordered byline rejected", v198.recover_start(reordered,toc) is None)
        candidate = v198.discover(doc,old["Articles"])
        check("unique wholly unowned source interval", candidate is not None and candidate[0]==5 and candidate[4]==list(range(54,59)))
        occupied=copy.deepcopy(old["Articles"]);occupied[4]["PTo"]=58
        check("already-owned pages never recovered", v198.discover(doc,occupied) is None)
        overlap=copy.deepcopy(old["Articles"]);overlap[4]["PTo"]=59
        check("overlapping owners rejected", v198.discover(doc,overlap) is None)
        duplicate=copy.deepcopy(old["Articles"]);duplicate[4]["Title"]=candidate[1]
        check("duplicate article title rejected", v198.discover(doc,duplicate) is None)


def diagnostic(pdf, baseline, truthpath, previous, local_result=None):
    inputs = [(pdf,DIAGNOSTIC_SHA),(truthpath,TRUTH_SHA),(previous,RESULT_SHA)]
    for p,h in inputs:check(p.name+" frozen diagnostic identity",v19.sha256_file(p)==h)
    old = score.readj(previous.read_bytes())
    check("V19.7 frozen diagnostic counts",t195.actual(old)==EXPECTED[:5]+EXPECTED[6:] and
          tuple(old["InTextCitationAnalysis"]["Summary"][k] for k in t195.KEYS)==(196,193,3,207))
    guards(pdf,old)
    if local_result:
        r = score.readj(local_result.read_bytes())
    else:
        r = v198.run(pdf,baseline)
    a=r["InTextCitationAnalysis"]
    check("V19.8 eight source-checked article ranges", t195.actual(r)==EXPECTED and a["Version"]=="V19.8" and a["LayoutProfile"]==v198.LAYOUT[0])
    t195.check_integrity("2025_5",pdf,r,COUNTS)
    check("five complete new authors",r["Articles"][5]["Authors"]==[
        "Mengjia Niu","Jiawen Zhu","Hezhe Qiao","Hamed Haddadi","Guansong Pang"])
    check("recovered reference labels 1..10",a["IntelligentSystemsMetadataAudit"]["Bibliographies"][5]["SourceLabels"]==list(range(1,11)))
    check("recovery audit",len(a["AffiliationPunctuationRecoveryAudit"])==1 and
          a["AffiliationPunctuationRecoveryAudit"][0]["RecoveredStartPdfPage"]==54 and
          a["AffiliationPunctuationRecoveryAudit"][0]["RecoveredEndPdfPage"]==58)
    oa=old["InTextCitationAnalysis"]
    check("all seven earlier article metadata records unchanged",old["Articles"]==r["Articles"][:5]+r["Articles"][6:])
    old_blocks=oa["Articles"]
    new_blocks=a["Articles"][:5]+a["Articles"][6:]
    def norm(b):
        b=t197.norm_block(b)
        b["Markers"].sort(key=lambda m:json.dumps(m,sort_keys=True))
        return b
    check("all seven prior citation blocks unchanged except shifted index and regenerated marker IDs",
          list(map(norm,old_blocks))==list(map(norm,new_blocks)))
    audits=a["IntelligentSystemsMetadataAudit"]["Bibliographies"]
    check("all seven prior bibliography audits unchanged",oa["IntelligentSystemsMetadataAudit"]["Bibliographies"]==audits[:5]+audits[6:])
    check("ten new markers with exact owner and local label inventory",collections.Counter(m["PdfPage"] for m in a["Articles"][5]["Markers"])=={55:2,56:7,57:1} and
          collections.Counter(t["SourceReferenceLabel"] for m in a["Articles"][5]["Markers"] for t in m["ReferenceTargets"])=={str(i):1 for i in range(1,11)} and
          all(m["ReviewStatus"]=="mapped_candidate" for m in a["Articles"][5]["Markers"]))
    truth=score.readj(truthpath.read_bytes())
    ms=list(t195.marker_dict(r).values())
    for metric in ("Location","ExactGroup","Mention","MappedOnlyLocation","MappedOnlyExactGroup","MappedOnlyMention"):
        counts=collections.Counter()
        for p in truth["Pages"]:
            if p["Test"]!="2025_5":continue
            n=p["PdfPage"]
            t=[score.item(m) for m in truth["Markers"] if m["Test"]=="2025_5" and m["PdfPage"]==n]
            pr=[dict(Id=m["MarkerId"],BBox=m["BBox"],Labels=[x["SourceReferenceLabel"] for x in m["ReferenceTargets"]],ReviewStatus=m["ReviewStatus"])
                for m in ms if m["PdfPage"]==n]
            row,_=score.compare(t,pr,metric)
            counts.update({k:row[k] for k in ("TP","FP","FN")})
        check("reused 4-page diagnostic "+metric+" TP=7 FP=0 FN=0",tuple(counts[k] for k in ("TP","FP","FN"))==(7,0,0))
    for p,h in inputs:check(p.name+" unchanged",v19.sha256_file(p)==h)


def parity(pdf,base,digest):
    check(pdf.name+" exact regression identity",v19.sha256_file(pdf)==digest)
    old=v197.run(pdf,base)
    new=v198.run(pdf,base)
    new["InTextCitationAnalysis"]["Version"]=old["InTextCitationAnalysis"]["Version"]
    check(pdf.name+" full V19.7 parity except version",old==new)
    check(pdf.name+" PDF unchanged",v19.sha256_file(pdf)==digest)


def windows_paths(root):
    lib=root/"DigitalLibrary_Backup"/"Digital_Library"
    p={}
    for y,issue,version,kind in [(2024,3,4,"Development"),(2025,2,4,"Development"),
        (2024,4,4,"Holdout"),(2025,4,4,"Holdout"),(2024,5,5,"Holdout"),(2025,6,5,"Holdout"),
        (2024,2,6,"Holdout"),(2025,3,6,"Holdout"),(2024,6,7,"Holdout"),(2025,1,7,"Holdout")]:
        p[f"is-{y}-{issue}"]=root/f"FYP2_V19_{version}_Benchmark"/kind/f"IS_{y}_{issue}.pdf"
    p["cacm"]=root/"BIIT_DigitalLibrary_Storage"/"Test"/"PDFs"/"6fa1ea8f1cc4c4e40364a23566f1cceb19403654f301b895ceb0c6083c8a4690.pdf"
    p["security"]=lib/"BIIT Digital Library(Magazines) (13)"/"IEEE Security & Privacy"/"2024"/"1.pdf"
    p["tse"]=lib/"BIIT Digital Library(Magazines) (73)"/"IEEE Transactions on Software Engineering"/"2025"/"3.pdf"
    return p


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,default=Path(r"D:\FYP"))
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    p.add_argument("--local-partial",action="store_true")
    p.add_argument("--fixture-dir",type=Path)
    p.add_argument("--local-result",type=Path,help="Previously generated local V19.8 diagnostic output; local partial mode only")
    p.add_argument("--jobs",type=int,default=1)
    a=p.parse_args()
    if a.jobs<1 or a.jobs>4:p.error("--jobs must be 1..4")
    if (a.fixture_dir or a.local_result) and not a.local_partial:p.error("local options require --local-partial")
    folder=Path(__file__).resolve().parent
    for f,h in FINGERPRINTS.items():check(f+" frozen",v19.sha256_file(folder/f)==h)
    check("baseline is verified imported version",v19.sha256_file(a.baseline)==FINGERPRINTS["parser_candidate_v18_1.py"])
    fixtures=[];missing=[]
    if a.fixture_dir:
        # Local testing locates files by their original SHA256 rather than
        # pretending that exported blind sample PDFs are full issues.
        by_hash={v19.sha256_file(f):f for f in a.fixture_dir.rglob("*.pdf") if f.is_file()}
        pdf=a.fixture_dir/"upload"/"IS_2025_5.pdf"
        truth=a.fixture_dir/"upload"/"Ground_Truth_Reviewed(1).json"
        previous=a.fixture_dir/"upload"/"2025_5_V19_7.json"
        for name,h in list(REGRESSION.items())+[(f"development-{k}",v[0]) for k,v in t197.t193.DEVELOPMENT.items()]:
            if h in by_hash:fixtures.append((by_hash[h],h))
            else:missing.append(name)
    else:
        root=a.root
        pdf=root/"FYP2_V19_7_Benchmark"/"Holdout"/"IS_2025_5.pdf"
        truth=root/"V19_7_Blind_Ground_Truth"/"Ground_Truth_Reviewed.json"
        previous=root/"FYP2_V19_7_Holdout_Evaluation"/"2025_5_V19_7.json"
        for name,path in windows_paths(root).items():
            if path.is_file():fixtures.append((path,REGRESSION[name]))
            else:missing.append(name)
        dev=root/"FYP2_V19_2_Benchmark"/"Development"
        for prefix,v in t197.t193.DEVELOPMENT.items():
            paths=list(dev.glob(prefix+"_*.pdf"))
            if len(paths)==1:fixtures.append((paths[0],v[0]))
            else:missing.append("development-"+prefix)
    if missing and not a.local_partial:p.error("Missing full regression fixtures: "+", ".join(missing))
    if missing:print("LOCAL PARTIAL; unavailable: "+", ".join(missing),flush=True)
    diagnostic(pdf,a.baseline,truth,previous,a.local_result)
    if a.jobs==1:
        for f,h in fixtures:parity(f,a.baseline,h)
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=a.jobs) as pool:
            for future in [pool.submit(parity,f,a.baseline,h) for f,h in fixtures]:
                future.result()
    for f,h in FINGERPRINTS.items():check(f+" unchanged",v19.sha256_file(folder/f)==h)
    print(f"PASS: {len(fixtures)}/19 V19.7 regression fixtures",flush=True)
    print("PASS: V19.8 diagnostic and "+("partial local regression" if missing or a.local_partial else "full regression")+" pilot. No fresh independent accuracy claim.",flush=True)


if __name__=="__main__":main()
