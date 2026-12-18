"""Offline V19.4 checkpoint scoring; reusable matching core for compatible future adapters."""
import argparse
import collections
import csv
import hashlib
import io
import json
import math
import re
import sys
import zipfile
from pathlib import Path, PureWindowsPath

VERSION = "1.0"
TRUTH_SHA = "1D21CCD769F563C7316A8FF38DE73493C4B8CF1FDF015726285AABEA894ECED9"
PARSER_FREEZE_SHA = "2B78392D15F89D7348767625A93917F0672712A26C899E19E27D85B5F4B95F87"
BENCHMARK_SHA = "D1D4F40C889049A2802CE1EEF7F638C42A11C4283B51EEFAAA0334A255A78B8B"
SAMPLE_MANIFEST_SHA = "A5CCBCB6F141F4F6D96ACD66D2F0F55C141D956D138E5422146B6F66E891BF3B"
SALT = "BIIT-V19.4-FRESH-HOLDOUT-2026-12-19-v1"
BASELINE = "61b20a53b8171e807533ff2aeea761c39a8d38ca"
IDS = {
    "2024_4": ("IS_2024_4.pdf", "D02402CB63717556690D0DE3DAEEEAE2B01E21988C8CDEDF2BDCD8EEA843BC59",92,11978460),
    "2025_4": ("IS_2025_4.pdf", "C4691BC3E4912FF6C56E5A3F596CD0DE0C93CB1DC4C80DC5D1EA9F4F545A9CBF",76,14183827),
}
VERSIONS = ("V19.3","V19.4")
KEYS = ("DetectedMarkers","MappedCandidateMarkers","NeedsReviewMarkers","MappedCandidateMentions")
TRUTH_FILES = {
    "Ground_Truth.json":TRUTH_SHA,
    "Citation_Markers.csv":"A495E47BEAA96D6D07B1D35C691041B05D5721D90B1A24C670D4D08882FF0258",
    "Page_Inventory.csv":"CDC661188449181D9FAB8DDBFE103AC8CBAC0F341F6A1B509482676C7782C918",
    "verify_blind_truth.py":"6FC1CFBA767E4CFD77070CF83BC3BD73F5148BCBD793DFC46E934192319D1F19",
    "STEP_24_1_Readme.txt":"DFF15F420C35A84AEE70D0CF506377901160B41707ED4DD6A703195FE7522B8D",
}
METRICS = ("Location","ExactGroup","Mention","MappedOnlyLocation","MappedOnlyExactGroup","MappedOnlyMention")
SCOPES=("All","Prose","Table")
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(b): return hashlib.sha256(b).hexdigest().upper()
def fsha(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):h.update(b)
    return h.hexdigest().upper()
def readj(b):return json.loads(b.decode("utf-8-sig"))
def csvrows(b):return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
def basename(s):return PureWindowsPath(s).name
def freeze_rows(b):
    rows=csvrows(b); d={basename(r["Path"]):r["Hash"].upper() for r in rows}
    need(len(d)==len(rows) and all(r["Algorithm"].upper()=="SHA256" for r in rows),"Malformed freeze manifest")
    return d
def sample_pages(d,n):
    return sorted(sorted(range(1,n+1),key=lambda p:hashlib.sha256(f"{SALT}|{d}|{p}".encode("ascii")).digest())[:3])
def boxok(b,w,h,tol=0):
    return isinstance(b,list) and len(b)==4 and all(type(x) in (int,float) and math.isfinite(x) for x in b) and -tol<=b[0]<b[2]<=w+tol and -tol<=b[1]<b[3]<=h+tol
def labels_ok(l):
    return isinstance(l,list) and bool(l) and all(isinstance(x,str) and bool(x) for x in l)
def area(b):return (b[2]-b[0])*(b[3]-b[1])
def overlap(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0]))
    iy=max(0,min(a[3],b[3])-max(a[1],b[1]))
    inter=ix*iy
    return inter/min(area(a),area(b)),inter/(area(a)+area(b)-inter)
def loc(a,b):
    # Strict positive overlap, no center-distance-only matches. Prevent huge boxes.
    # A small marker nested in a group may match, but too-wide boxes cannot.
    iom,iou=overlap(a["BBox"],b["BBox"])
    return (iom>=0.5 and iou>=0.20)
def scope(b,regions):
    x=(b[0]+b[2])/2;y=(b[1]+b[3])/2
    return "Table" if any(r[0]<=x<=r[2] and r[1]<=y<=r[3] for r in regions) else "Prose"
def item(m):
    return dict(Id=m["MarkerId"],BBox=m["BBox"],Labels=m["Labels"])
def mention_items(items):
    return [dict(Id=f'{m["Id"]}#{i+1}',BBox=m["BBox"],Labels=[label])
            for m in items for i,label in enumerate(m["Labels"])]
def maximum_match(truth,pred,metric):
    """Maximum cardinality bipartite matching, deterministic tie order.
    Geometry and labels are tested per metric independently, never match across pages."""
    edges=[]
    for a in truth:
        can=[]
        for j,b in enumerate(pred):
            if not loc(a,b):continue
            if metric!="Location" and collections.Counter(a["Labels"])!=collections.Counter(b["Labels"]):continue
            can.append(j)
        can.sort(key=lambda j:(-overlap(a["BBox"],pred[j]["BBox"])[1],pred[j]["Id"],j))
        edges.append(can)
    prev={}
    def augment(i,seen):
        for j in edges[i]:
            if j in seen:continue
            seen.add(j)
            if j not in prev or augment(prev[j],seen):prev[j]=i;return True
        return False
    for i in range(len(truth)):augment(i,set())
    return sorted((i,j) for j,i in prev.items())
def counts(tp,fp,fn):
    return dict(TP=tp,FP=fp,FN=fn,GroundTruth=tp+fn,Predicted=tp+fp,
        PrecisionPct=round(100*tp/(tp+fp),4) if tp+fp else None,
        RecallPct=round(100*tp/(tp+fn),4) if tp+fn else None,
        F1Pct=round(200*tp/(2*tp+fp+fn),4) if 2*tp+fp+fn else None)
def compare(truth,pred,metric):
    mapped=metric.startswith("MappedOnly")
    k=metric.removeprefix("MappedOnly")
    if mapped:pred=[m for m in pred if m["ReviewStatus"]=="mapped_candidate"]
    if k=="Mention":truth,pred=mention_items(truth),mention_items(pred)
    pairs=maximum_match(truth,pred,k)
    mt={i for i,j in pairs};mp={j for i,j in pairs}
    details=[("TP",truth[i],pred[j]) for i,j in pairs]
    details += [("FN",a,None) for i,a in enumerate(truth) if i not in mt]
    details += [("FP",None,b) for j,b in enumerate(pred) if j not in mp]
    return counts(len(pairs),len(pred)-len(pairs),len(truth)-len(pairs)),details
def validate_truth(t):
    need(t["SchemaVersion"]=="BIIT-V19.4-blind-1" and t["Status"]=="AI_ASSISTED_DRAFT_PENDING_HUMAN_REVIEW" and t["InferenceInspected"] is False and t["HumanReviewer"] is None,"Wrong truth status/schema")
    pages={}
    for p in t["Pages"]:
        key=(p["Test"],p["PdfPage"]);f,h,n,_=IDS[p["Test"]]
        need(key not in pages and p["Filename"]==f and p["PdfSha256"]==h and p["PdfPage"] in sample_pages(h,n),"Unexpected/duplicate truth page")
        need(p["Rotation"]==0 and p["PageWidth"]>0 and p["PageHeight"]>0 and all(boxok(b,p["PageWidth"],p["PageHeight"]) for b in p["TableRegions"]),"Invalid truth page geometry")
        need(p["SamplePage"]==sample_pages(h,n).index(p["PdfPage"])+1,"Sample index mismatch")
        pages[key]=p
    need(set(pages)=={(t,n) for t,(_,h,pc,_) in IDS.items() for n in sample_pages(h,pc)},"Incomplete preregistered pages")
    gt=collections.defaultdict(list);ids=set()
    for m in t["Markers"]:
        k=(m["Test"],m["PdfPage"]);p=pages[k]
        need(m["MarkerId"] not in ids and m["PdfSha256"]==p["PdfSha256"] and m["Filename"]==p["Filename"] and m["SamplePage"]==p["SamplePage"],"Invalid/duplicate truth identity")
        ids.add(m["MarkerId"])
        need(boxok(m["BBox"],p["PageWidth"],p["PageHeight"]) and labels_ok(m["Labels"]),"Invalid truth geometry/labels")
        need(m["Scope"].title()==scope(m["BBox"],p["TableRegions"]),"Truth scope mismatch")
        need(all(re.fullmatch(r"A?[1-9][0-9]*",x) for x in m["Labels"]),"Invalid truth label")
        gt[k].append(m)
    tally=dict(Pages=len(pages),Markers=0,Mentions=0,ProseMarkers=0,ProseMentions=0,TableMarkers=0,TableMentions=0)
    for k,p in pages.items():
        for s in SCOPES:
            a=[m for m in gt[k] if s=="All" or m["Scope"].title()==s]
            c=len(a);n=sum(len(m["Labels"]) for m in a);pre="" if s=="All" else s
            need(p[pre+"MarkerCount"]==c and p[pre+"MentionCount"]==n,"Truth page count mismatch")
            tally[pre+"Markers"]+=c;tally[pre+"Mentions"]+=n
    need(tally==t["Summary"],"Truth aggregate count mismatch")
    return pages,gt
def validate_predictions(d,r,t,v,pages):
    f,h,n,_=IDS[t];a=d["InTextCitationAnalysis"];arts=d["Articles"];sections=a["Articles"]
    need(a["Version"]==v and a["PdfSha256"].upper()==h and a["BaselineGitBlob"]==BASELINE and a["BaselineMatchesTestedVersion"] is True,"Wrong parser identity")
    sup=a["PublicationSupportedForPilot"]
    need(type(sup) is bool and a["Status"]==("unverified_candidates" if sup else "unsupported_layout_or_unverified_ownership"),"Invalid support flag/status")
    need(r["Test"]==t and r["ParserVersion"]==v and r["Filename"]==f and r["PdfSha256"].upper()==h and r["Pages"]==n and r["ReturnCode"]==0,"Receipt identity mismatch")
    need(r["Outcome"]==("completed_supported" if sup else "completed_unsupported") and r["SupportedForPilot"]==sup and all(r[k]=="PASS" for k in ("StructureCheck","SourceUnchanged","FrozenFilesUnchanged")),"Receipt failure or inconsistent support")
    need(len(arts)==len(sections)==r["Articles"]==d["TotalArticlesExtracted"] and [s["ArticleIndex"] for s in sections]==list(range(len(arts))),"Article count/index mismatch")
    need(r["AuthorEntries"]==sum(len(x["Authors"]) for x in arts) and r["References"]==sum(len(x["ArticleReferences"]) for x in arts),"Receipt metadata count mismatch")
    owners=collections.Counter(p for s in sections for p in s["ReadingPages"]);ids=set()
    out=collections.defaultdict(list);tally=collections.Counter({k:0 for k in KEYS})
    for art,s in zip(arts,sections):
        need(art["Title"]==s["Title"] and all(type(p) is int and 1<=p<=n for p in s["ReadingPages"]) and len(s["ReadingPages"])==len(set(s["ReadingPages"])),"Invalid section")
        refs=art["ArticleReferences"]
        for m in s["Markers"]:
            mid=m["MarkerId"];pn=m["PdfPage"];state=m["ReviewStatus"];geom=m["PageGeometry"]
            need(isinstance(mid,str) and mid and mid not in ids and pn in s["ReadingPages"] and owners[pn]==1,"Invalid prediction ID/page ownership")
            ids.add(mid)
            need(geom["CoordinateSystem"]=="pymupdf-unrotated-page-points" and boxok(m["BBox"],geom["PageWidth"],geom["PageHeight"],.002),"Invalid prediction geometry")
            need(state in ("mapped_candidate","needs_review") and bool(m["ReviewReasons"])==(state=="needs_review"),"Invalid review status")
            targets=m["ReferenceTargets"];ls=[x["SourceReferenceLabel"] for x in targets]
            need(labels_ok(ls),"Missing explicit source label; adapter required")
            for x in targets:
                idx=x["ReferenceIndex"]
                need((idx is None and state=="needs_review") or (type(idx) is int and 0<=idx<len(refs) and refs[idx]["ref_no"]==x["ReferenceNumber"]),"Invalid local reference target")
            tally["DetectedMarkers"]+=1
            if state=="mapped_candidate":tally["MappedCandidateMarkers"]+=1;tally["MappedCandidateMentions"]+=len(ls)
            else:tally["NeedsReviewMarkers"]+=1
            k=(t,pn)
            if k in pages:
                p=pages[k]
                need(abs(geom["PageWidth"]-p["PageWidth"])<.01 and abs(geom["PageHeight"]-p["PageHeight"])<.01 and geom["Rotation"]==p["Rotation"],"Sample prediction geometry mismatch")
                out[k].append(dict(Id=mid,BBox=m["BBox"],Labels=ls,ReviewStatus=state,Scope=scope(m["BBox"],p["TableRegions"]),ArticleIndex=s["ArticleIndex"]))
    need(all(tally[k]==a["Summary"][k]==r[k] for k in KEYS) and (sup or tally["DetectedMarkers"]==0),"Marker summary discrepancy")
    return sup,out,owners
def load_files(root,archive):
    if archive:
        with zipfile.ZipFile(archive) as z:
            names=z.namelist(); names=[n for n in names if not n.endswith(("/", "\\"))]
            names2=[basename(n) for n in names];need(len(names2)==len(set(names2)),"Ambiguous archive basenames")
            blobs={basename(n):z.read(n) for n in names}
        return blobs, {}
    truth=root/"V19_4_Blind_Ground_Truth";result=root/"FYP2_V19_4_Holdout_Evaluation"
    paths={p.name:p for p in result.iterdir() if p.is_file()}
    paths["Ground_Truth.json"]=truth/"Ground_Truth.json"
    for n in ("V19_4_Ground_Truth_Freeze_SHA256.csv","V19_4_PreHoldout_Freeze_SHA256.csv"):paths[n]=root/n
    return {n:p.read_bytes() for n,p in paths.items()}, paths
def audit_inputs(blobs,root=None):
    def b(n):return blobs[n]
    run=readj(b("Run_Manifest.json"));gt=readj(b("Ground_Truth.json"))
    need(sha(b("Ground_Truth.json"))==TRUTH_SHA==run["TruthSha256"] and run["TruthFilename"]=="Ground_Truth.json","Truth hash mismatch")
    need(freeze_rows(b("V19_4_Ground_Truth_Freeze_SHA256.csv"))==TRUTH_FILES,"Ground truth freeze disagreement")
    need(sha(b("V19_4_PreHoldout_Freeze_SHA256.csv"))==PARSER_FREEZE_SHA==run["FreezeManifestSha256"],"Parser freeze hash mismatch")
    pf=freeze_rows(b("V19_4_PreHoldout_Freeze_SHA256.csv"))
    need(len(pf)==8 and pf==run["FrozenFiles"],"Parser freeze entries mismatch")
    need(run["BenchmarkManifestSha256"]==BENCHMARK_SHA and run["SampleManifestSha256"]==SAMPLE_MANIFEST_SHA and run["SampleSalt"]==SALT and run["Versions"]==list(VERSIONS),"Wrong benchmark/sample/run configuration")
    need({i["Test"]:(i["Filename"],i["Sha256"],i["Pages"],i["Size"]) for i in run["Inputs"]}==IDS and len(run["Inputs"])==2,"Wrong source inputs")
    pages,truth=validate_truth(gt)
    summary=readj(b("Holdout_Summary.json"))
    need(summary["RunCount"]==4 and summary["StructurallyValidCompletedRuns"]==4 and summary["FinalIntegrity"]=="PASS" and not summary["IntegrityIssues"],"Structural run failed")
    recs={(r["Test"],r["ParserVersion"]):r for r in summary["Results"]}
    need(len(recs)==len(summary["Results"])==4,"Incomplete/duplicate run receipts")
    if root:
        td=root/"V19_4_Blind_Ground_Truth"
        parser=root/"BIITDigitalLibrary-FYP2"/"BIITDigitalLibrary.API"/"PythonParser"
        for name,h in TRUTH_FILES.items():need(fsha(td/name)==h,"Changed truth freeze file: "+name)
        for name,h in pf.items():need(fsha(parser/name)==h,"Changed parser freeze file: "+name)
        sd=root/"V19_4_Blind_Manual_Samples"
        sm=sd/"Sample_Manifest.json"; need(fsha(sm)==SAMPLE_MANIFEST_SHA,"Changed sample manifest")
        smj=readj(sm.read_bytes())
        need(smj["InferenceRun"] is False and fsha(sd/"Blind_Page_Sample.csv")==smj["PageListSha256"],"Changed preregistration")
        need({(x["Test"],int(x["PdfPage"]),x["SampleFile"],int(x["SamplePage"]),x["PdfSha256"]) for x in csvrows((sd/"Blind_Page_Sample.csv").read_bytes())}=={(p["Test"],p["PdfPage"],p["SampleFile"],p["SamplePage"],p["PdfSha256"]) for p in pages.values()},"Sample list differs from truth")
        for p in pages.values():need(fsha(sd/p["SampleFile"])==p["SampleSha256"]==smj["SampleHashes"][p["SampleFile"]],"Changed sample PDF")
        bd=root/"FYP2_V19_4_Benchmark";need(fsha(bd/"Benchmark_Manifest.csv")==BENCHMARK_SHA,"Changed benchmark manifest")
        for f,h,n,size in IDS.values():
            pdf=bd/"Holdout"/f
            need(pdf.stat().st_size==size and fsha(pdf)==h,"Changed full holdout PDF")
    print("PASS: frozen truth, parser freeze manifest, preregistered page identities and four completion receipts")
    print("PASS: original PDFs, sample manifests, five truth files and eight parser files rehashed" if root else "NOTE: archive audit only; complete on-disk source/manifest rehash requires --root")
    datasets={}
    for v in VERSIONS:
        for t in IDS:
            prefix=t+"_"+v.replace(".","_")
            r=readj(b(prefix+"_Receipt.json"))["Metrics"]
            need(r==recs[t,v] and r["ResultFile"]==prefix+".json","Receipt/summary disagreement")
            datasets[v,t]=validate_predictions(readj(b(prefix+".json")),r,t,v,pages)
    print("PASS: four result files cross-checked against receipts and complete marker accounting")
    return pages,truth,datasets
def write_csv(p,rows):
    with p.open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def aggregate(rows):
    return counts(*(sum(r[k] for r in rows) for k in ("TP","FP","FN")))
def score(blobs,root,output):
    pages,truth,data=audit_inputs(blobs,root)
    per=[];detail=[];diagnostics=[]
    for v in VERSIONS:
        for k,p in sorted(pages.items()):
            t,pn=k;sup,pred,owners=data[v,t]
            gt=[dict(item(m),Scope=m["Scope"].title()) for m in truth[k]]
            pp=pred[k]
            diagnostics.append(dict(Version=v,Test=t,PdfPage=pn,Supported=sup,ReadingPageOwners=owners[pn],GroundTruthMarkers=len(gt),PredictedMarkers=len(pp),GroundTruthMentions=sum(len(m["Labels"]) for m in gt),PredictedMentions=sum(len(m["Labels"]) for m in pp)))
            for s in SCOPES:
                a=[m for m in gt if s=="All" or m["Scope"]==s]
                b=[m for m in pp if s=="All" or m["Scope"]==s]
                for metric in METRICS:
                    c,ds=compare(a,b,metric)
                    meta=dict(Version=v,Test=t,PdfPage=pn,Supported=sup,Scope=s,Metric=metric)
                    per.append(dict(meta,**c))
                    for outcome,x,y in ds:detail.append(dict(meta,Outcome=outcome,TruthId=x["Id"] if x else "",PredictionId=y["Id"] if y else "",TruthLabels="|".join(x["Labels"]) if x else "",PredictionLabels="|".join(y["Labels"]) if y else "",TruthBBox=json.dumps(x["BBox"]) if x else "",PredictionBBox=json.dumps(y["BBox"]) if y else ""))
    agg=[];pdf=[]
    for v in VERSIONS:
        for s in SCOPES:
            for metric in METRICS:
                base=[r for r in per if r["Version"]==v and r["Scope"]==s and r["Metric"]==metric]
                for subset in ("All6Pages","SupportedOnly","CommonSupportedOnly"):
                    rows=[r for r in base if subset=="All6Pages" or (r["Supported"] and (subset=="SupportedOnly" or all(data[w,r["Test"]][0] for w in VERSIONS)))]
                    agg.append(dict(Version=v,Subset=subset,Scope=s,Metric=metric,Pages=len(rows),**aggregate(rows)))
                for t in IDS:
                    rows=[r for r in base if r["Test"]==t]
                    pdf.append(dict(Version=v,Test=t,Supported=data[v,t][0],Scope=s,Metric=metric,Pages=len(rows),**aggregate(rows)))
    need(not output.exists(),"Output directory already exists; use a new path")
    output.mkdir(parents=True)
    write_csv(output/"Aggregate.csv",agg);write_csv(output/"Per_PDF.csv",pdf);write_csv(output/"Per_Page.csv",per)
    write_csv(output/"Page_Diagnostics.csv",diagnostics)
    if detail:write_csv(output/"Comparison_Detail.csv",detail)
    manifest=dict(ScorerVersion=VERSION,ScorerSha256=fsha(Path(__file__)),AuditMode="full_local" if root else "archive_only",
        Status="PRELIMINARY_AI_ASSISTED_GROUND_TRUTH",InputHashes={n:sha(b) for n,b in sorted(blobs.items())},
        Matching="Maximum cardinality; positive overlap IoM >= 0.50 and IoU >= 0.20; group label multiset; mention uses parent bbox and explicit source label; no cross-page matches",
        ScopePolicy="Table if marker center inside declared table regions; Prose is everything else; all pages include both. Unsupported misses retained.",
        Limitations=["Human review pending","Six sampled pages only","No reference identity or article metadata accuracy measurement","Geometry thresholds chosen after outputs existed; zero predictions makes thresholds immaterial here","Archive receipt cross-check not cryptographic proof of prediction bytes at run time","Future checkpoints require a new pinned input adapter"])
    (output/"Score_Manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    primary=[r for r in agg if r["Subset"]=="All6Pages" and r["Scope"]=="All" and r["Metric"] in ("Location","ExactGroup","Mention")]
    (output/"Preliminary_Scores.json").write_text(json.dumps(primary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(primary,indent=2));print("OUTPUT:",output)
def self_test():
    def m(i,labels,b=(0,0,10,10),state="mapped_candidate"):return dict(Id=i,Labels=labels,BBox=list(b),ReviewStatus=state)
    def eq(t,p,metric,want):
        c,_=compare(t,p,metric);need(tuple(c[k] for k in ("TP","FP","FN"))==want,f"self-test {metric} wrong: {c}")
    a=m("a",["2","20"]);b=m("b",["2"]);c=m("c",["20"])
    eq([a],[a],"ExactGroup",(1,0,0))
    eq([a],[m("ordered",["20","2"])],"ExactGroup",(1,0,0))
    eq([a],[b,c],"ExactGroup",(0,2,1))
    eq([a],[b,c],"Mention",(2,0,0))
    eq([a],[b,c],"Location",(1,1,0))
    eq([b,c],[a],"Mention",(2,0,0))
    eq([a],[m("bad",["2","21"])],"Mention",(1,1,1))
    eq([b],[m("appendix",["A2"])],"Mention",(0,1,1))
    eq([b],[b,m("dup",["2"])],"ExactGroup",(1,1,0))
    eq([b],[m("away",["2"],(11,0,21,10))],"Location",(0,1,1))
    eq([b],[m("huge",["2"],(0,0,100,100))],"Location",(0,1,1))
    review=m("review",["2"],state="needs_review")
    eq([b],[review],"Mention",(1,0,0));eq([b],[review],"MappedOnlyMention",(0,0,1))
    eq([b],[],"Mention",(0,0,1));eq([], [b],"Mention",(0,1,0))
    need(counts(0,0,1)["PrecisionPct"] is None and counts(0,0,1)["F1Pct"]==0 and counts(0,0,0)["F1Pct"] is None,"Undefined metric policy")
    # t1 can match p1/p2; t2 only p1. Augmenting path must reassign t1.
    t1=m("t1",["1"],(0,0,10,10));t2=m("t2",["1"],(5,0,15,10))
    p1=m("p1",["1"],(4,0,14,10));p2=m("p2",["1"],(0,0,6,10))
    eq([t1,t2],[p1,p2],"ExactGroup",(2,0,0))
    need(scope([1,1,2,2],[[0,0,3,3]])=="Table" and scope([4,4,5,5],[[0,0,3,3]])=="Prose","Scope policy")
    print("PASS: exact and reordered groups, merged/split mentions, wrong labels, appendix namespace, duplicates, distant/oversized boxes, review filtering, unsupported misses, zero-page/undefined metrics, maximum matching, table scope")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--self-test",action="store_true");g.add_argument("--root",type=Path);g.add_argument("--archive",type=Path)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    if a.self_test:self_test();return
    need(a.output is not None,"--output required")
    blobs,paths=load_files(a.root,a.archive)
    before={n:fsha(p) for n,p in paths.items()}
    arc_before=fsha(a.archive) if a.archive else None
    score(blobs,a.root,a.output)
    need(all(fsha(paths[n])==h for n,h in before.items()) and (not a.archive or fsha(a.archive)==arc_before),"Inputs changed during scoring")
    print("PASS: loaded inputs unchanged; no parser execution or database write")
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,zipfile.BadZipFile) as e:
        print("FAIL:",e,file=sys.stderr);sys.exit(1)
