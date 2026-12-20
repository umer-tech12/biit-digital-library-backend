"""Frozen V19.6 holdout runner and scoring adapter. No inference in check/score."""
import argparse, collections, csv, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path, PureWindowsPath
import pymupdf
import frozen_matching_v19_4 as core
from structure_v19_6 import validate_output, need

HERE=Path(__file__).resolve().parent
VERSIONS=("V19.5","V19.6")
IDS={
"2024_2":("IS_2024_2.pdf","ECAD28547BFB993DBC4277F41981BC0D506DB091F3EAE03D50DC5809C8193EAD",80,9206985),
"2025_3":("IS_2025_3.pdf","A6041C44C68DE6B60AB4C2357DD42E814BE356EA859425C063BC72F2CA6F8163",84,44589700)}
SALT="BIIT-V19.6-BLIND-HOLDOUT-2026-12-20"
TRUTH="CFDA8AC6577006BCA67E68F02D7459EA0AD57A919BBDE705870BA34AC9362971"
DRAFT="138030820FD0CC5543EEE5ADADA65DAA9A8D1592B8F57165A88598CC96ACBFF3"
PAGE_LIST="87D1846ED7D3D6803A82C7B96E21B1273E967900FA2FC273F4BBC284D71434DB"
SAMPLE_MANIFEST="3850F31D21EAC53FEB2B1F4E7D216E7B9A12FB5A7951B0EBE9D7464CF61E5ACF"
CORE="FDC7D0738E114F758459C949B1BBC5E5009360BA30EC7F9F162A333939A3F819"
CHECKPOINT="7dabb2eb394eb115ed3374405f811133b8fdd59c"
PINNED={
"V19_6_Scoring_Protocol.txt":"6860617FAE3EDFF1B25AFA7E752BC8809A547F984ED09D81B743D4C64A5405F2",
"V19_6_Ground_Truth_Freeze_SHA256.csv":"B59044F720B27BF9040D1DE41ABBC3A4C180C401DFC6DC6555B73434AF48A36D",
"V19_6_PreHoldout_Freeze_SHA256.csv":"FC605D8D2D2AD34F2E953EDB6E854BC4A988470FE146BE911C15E6B26D0C329F",
"FYP2_V19_6_Benchmark/Benchmark_Manifest.csv":"E3FF06583E82696206C7CCE33E2DBE9494E6AE2B9F4EF24B59AA964914459BD9",
"V19_6_Blind_Manual_Samples/Sample_Manifest.json":SAMPLE_MANIFEST}
PARSER_NAMES={f"parser_candidate_{v}.py" for v in ("v18_1","v19","v19_1","v19_2","v19_3","v19_4","v19_5","v19_6")}|{"test_v19_6_pilot.py","V19_6_Prototype_Checkpoint.txt","score_v19_4_holdout.py"}
TRUTH_NAMES={"Ground_Truth.json","Ground_Truth_Reviewed.json","Citation_Markers.csv","Page_Inventory.csv","verify_blind_truth.py","STEP_V19_6_Blind_Truth_Readme.txt","2024_2_Annotated_Review.pdf","2025_3_Annotated_Review.pdf"}
SAMPLES={"2024_2_Pages_12_32_51_75.pdf":"76E09C33A0DB28EB3DA22D65A7F31EAEB4597FB07F493E877BA49A8551AF7D1F",
"2025_3_Pages_13_27_47_80.pdf":"F100670F23E4363E9F03C52A9675D4F51A6FFB47E24E4F71995D8F752F2F2A56"}
SUMMARY={"Pages":8,"Markers":17,"Mentions":24,"ProseMarkers":17,"ProseMentions":24,"TableMarkers":0,"TableMentions":0}
KEYS=core.KEYS
core.IDS=IDS
core.VERSIONS=VERSIONS

def sha(p):return core.fsha(p)
def readj(p):return json.loads(p.read_text(encoding="utf-8-sig"))
def writej(p,data):
    with p.open("x",encoding="utf-8") as f:json.dump(data,f,indent=2,ensure_ascii=False,allow_nan=False);f.write("\n")
def writecsv(p,rows):
    fields=list(dict.fromkeys(k for r in rows for k in r))
    with p.open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def csvrows(p):return list(csv.DictReader(p.read_text(encoding="utf-8-sig").splitlines()))
def selected(digest,n):return [min(range(n*i//4+1,n*(i+1)//4+1),key=lambda p:hashlib.sha256(f"{SALT}|{digest}|{p}".encode()).digest()) for i in range(4)]
def verify_hash(p,h):need(p.is_file() and sha(p)==h,"Hash mismatch: "+str(p))
def checked_manifest(p,folder,names):
    rows=csvrows(p);d={PureWindowsPath(r["Path"]).name:r["Hash"].upper() for r in rows}
    need(len(rows)==len(d)==len(names) and set(d)==names and all(r["Algorithm"].upper()=="SHA256" for r in rows),"Freeze inventory mismatch: "+str(p))
    for n,h in d.items():verify_hash(folder/n,h)
    return d

def validate_truth(t):
    need(t["SchemaVersion"]=="BIIT-V19.6-blind-1" and t["Status"]=="HUMAN_REVIEW_CONFIRMED_BY_NAMED_REVIEWER" and t["HumanReviewer"]=="Muhammad Umer Sajid" and t["InferenceInspected"] is False,"Wrong frozen truth status")
    need(t["ReviewedDraftSha256"]==DRAFT and t["OriginalPageListSha256"]==PAGE_LIST and t["SampleManifestSha256"]==SAMPLE_MANIFEST and t["Summary"]==SUMMARY,"Wrong truth provenance/summary")
    pages={};truth=collections.defaultdict(list);ids=set();boxes=set()
    for p in t["Pages"]:
        test=p["Test"];f,h,n,_=IDS[test];pn=p["PdfPage"];k=(test,pn)
        need(k not in pages and pn in selected(h,n) and p["Filename"]==f and p["PdfSha256"]==h and p["SamplePage"]==selected(h,n).index(pn)+1,"Wrong truth page")
        need(p["GroundTruthStatus"]==t["Status"] and p["SampleFile"]==test+"_Pages_"+"_".join(map(str,selected(h,n)))+".pdf" and p["SampleSha256"]==SAMPLES[p["SampleFile"]] and p["Rotation"]==0,"Invalid truth page metadata")
        need(all(core.boxok(b,p["PageWidth"],p["PageHeight"]) for b in p["TableRegions"]),"Wrong table region")
        pages[k]=p
    need(set(pages)=={(t,p) for t,(_,h,n,_) in IDS.items() for p in selected(h,n)},"Incomplete truth pages")
    for m in t["Markers"]:
        k=(m["Test"],m["PdfPage"]);p=pages[k];b=m["BBox"]
        need(m["MarkerId"] not in ids and (k,tuple(b)) not in boxes and all(m[v]==p[v] for v in ("Filename","PdfSha256","SamplePage")),"Wrong truth marker identity")
        ids.add(m["MarkerId"]);boxes.add((k,tuple(b)))
        need(core.boxok(b,p["PageWidth"],p["PageHeight"]) and core.labels_ok(m["Labels"]) and all(re.fullmatch(r"A?[1-9][0-9]*",x) for x in m["Labels"]),"Invalid truth marker geometry/label")
        need(m["Scope"].title()==core.scope(b,p["TableRegions"]),"Wrong truth scope")
        truth[k].append(dict(core.item(m),Scope=m["Scope"].title()))
    totals={"Pages":len(pages)}
    for s in core.SCOPES:
        pre="" if s=="All" else s;counts=[0,0]
        for k,p in pages.items():
            a=[m for m in truth[k] if s=="All" or m["Scope"]==s]
            c,n=len(a),sum(len(m["Labels"]) for m in a)
            need((c,n)==(p[pre+"MarkerCount"],p[pre+"MentionCount"]),"Wrong page truth counts")
            counts[0]+=c;counts[1]+=n
        totals.update({pre+"Markers":counts[0],pre+"Mentions":counts[1]})
    need(totals==SUMMARY,"Wrong truth totals")
    return pages,truth

def validate_sample_manifest(sm):
    need(sm["Version"]=="V19.6" and sm["Seed"]==SALT and sm["ParserInferenceExecuted"] is False and sm["GroundTruthStatus"]=="PENDING" and sm["TotalSamplePages"]==8 and sm["PagesPerPDF"]==4 and sm["SampleCSV_SHA256"]==PAGE_LIST,"Sample manifest policy mismatch")
    need(sm["Inputs"]=={"ParserFreezeSha256":PINNED["V19_6_PreHoldout_Freeze_SHA256.csv"],"BenchmarkManifestSha256":PINNED["FYP2_V19_6_Benchmark/Benchmark_Manifest.csv"]},"Sample manifest inputs mismatch")
    need(len(sm["Samples"])==2 and {x["Test"] for x in sm["Samples"]}==set(IDS),"Wrong sample source set")
    for x in sm["Samples"]:
        f,h,n,_=IDS[x["Test"]]; pp=selected(h,n)
        name=x["Test"]+"_Pages_"+"_".join(map(str,pp))+".pdf"
        need(x["SourceFilename"]==f and x["SourceSha256"]==h and x["SourcePageCount"]==n and x["SelectedPhysicalPages"]==pp and x["SampleFilename"]==name and x["SampleSha256"]==SAMPLES[name],"Wrong sample identity")

def verify_tools():
    manifest=HERE/"Package_SHA256.json";d=readj(manifest)
    need(set(d)=={"evaluate_v19_6.py","structure_v19_6.py","frozen_matching_v19_4.py","STEP_V19_6_Evaluation_Readme.txt"},"Wrong tool manifest inventory")
    for f,h in d.items():verify_hash(HERE/f,h)
    need(d["frozen_matching_v19_4.py"]==CORE,"Matching core altered")
    return {"Package_SHA256.json":sha(manifest),**d}

def preflight(root,require_freeze=True):
    need(sys.version_info[:3]==(3,15,2) and pymupdf.VersionBind=="1.28.2","Frozen runtime must be Python 3.15.2 / PyMuPDF 1.28.2")
    tools=verify_tools()
    tools_freeze=root/"V19_6_Evaluation_Tools_Freeze_SHA256.csv"
    if require_freeze:
        need(checked_manifest(tools_freeze,HERE,set(tools))==tools,"Frozen tool bytes differ from package")
    tool_freeze_sha=sha(tools_freeze) if require_freeze else None
    parser=root/"BIITDigitalLibrary-FYP2"/"BIITDigitalLibrary.API"/"PythonParser"
    td=root/"V19_6_Blind_Ground_Truth";sd=root/"V19_6_Blind_Manual_Samples";bd=root/"FYP2_V19_6_Benchmark"
    for f,h in PINNED.items():verify_hash(root/f,h)
    head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=parser,text=True).strip()
    need(head==CHECKPOINT,"Git checkpoint differs")
    need(not subprocess.check_output(["git","status","--porcelain"],cwd=parser,text=True).strip(),"Repository must be clean")
    sm=readj(sd/"Sample_Manifest.json")
    validate_sample_manifest(sm)
    bm=csvrows(bd/"Benchmark_Manifest.csv")
    need(len(bm)==2 and {PureWindowsPath(r["Path"]).name:r["Hash"].upper() for r in bm}=={f:h for f,h,_,_ in IDS.values()} and all(r["Algorithm"].upper()=="SHA256" for r in bm),"Benchmark source inventory mismatch")
    pf=checked_manifest(root/"V19_6_PreHoldout_Freeze_SHA256.csv",parser,PARSER_NAMES)
    tf=checked_manifest(root/"V19_6_Ground_Truth_Freeze_SHA256.csv",td,TRUTH_NAMES)
    need(pf["score_v19_4_holdout.py"]==CORE and tf["Ground_Truth_Reviewed.json"]==TRUTH and tf["Ground_Truth.json"]==DRAFT,"Frozen source/truth mismatched")
    pages,truth=validate_truth(readj(td/"Ground_Truth_Reviewed.json"))
    verify_hash(sd/"Blind_Page_Sample.csv",PAGE_LIST)
    pr=csvrows(sd/"Blind_Page_Sample.csv");need(len(pr)==8 and len({(x["Test"],int(x["PdfPage"])) for x in pr})==8,"Invalid sample list")
    for r in pr:
        p=pages[r["Test"],int(r["PdfPage"])]
        need(all(str(p[k])==r[k] for k in ("Filename","PdfSha256","SamplePage","SampleSha256")) and p["SampleFile"]==r["SampleFilename"] and r["GroundTruthStatus"]=="PENDING","Sample list mismatch")
    for f,h in SAMPLES.items():verify_hash(sd/f,h)
    hold=bd/"Holdout";need({p.name for p in hold.glob("*.pdf")}=={v[0] for v in IDS.values()},"Unexpected holdout set")
    info={}
    for test,(f,h,n,size) in IDS.items():
        path=hold/f;verify_hash(path,h);need(path.stat().st_size==size,"Wrong source size")
        with pymupdf.open(path) as doc:
            need(len(doc)==n and not doc.needs_pass,"Wrong source page count")
            sample_name=next(p["SampleFile"] for (t,_),p in pages.items() if t==test)
            with pymupdf.open(sd/sample_name) as sample:
                need(len(sample)==4,"Wrong sample page count")
                for pn in selected(h,n):
                    p=pages[test,pn];a=doc[pn-1];b=sample[p["SamplePage"]-1]
                    need(a.rect==b.rect and a.cropbox==b.cropbox and a.rotation==b.rotation and a.get_text()==b.get_text(),"Source/sample page mismatch")
                    need(abs(a.rect.width-p["PageWidth"])<.01 and abs(a.rect.height-p["PageHeight"])<.01,"Truth dimensions mismatch")
        info[test]=dict(path=path,sha256=h,pages=n)
    snap=dict(Tools=tools,ToolFreezeSha256=tool_freeze_sha,GitCheckpoint=CHECKPOINT,SampleManifestSha256=SAMPLE_MANIFEST,Manifests=PINNED,ParserFiles=pf,TruthFiles=tf,PageListSha256=PAGE_LIST,SampleHashes=SAMPLES,TruthSha256=TRUTH,Versions=list(VERSIONS),SourceIdentities={k:list(v) for k,v in IDS.items()},Python=sys.version.split()[0],PyMuPDF=pymupdf.VersionBind)
    return parser,info,pages,truth,snap

def verify_unchanged(root,snap):
    ctx=preflight(root);need(ctx[-1]==snap,"Frozen configuration changed");return ctx

def new_output(p):
    need(not p.exists(),"Output exists: "+str(p));p.mkdir(parents=False)

def run_all(root,output):
    parser,info,pages,truth,snap=preflight(root)
    print("PASS: preregistered source, truth, tool, parser and protocol integrity",flush=True)
    need(output==root/"FYP2_V19_6_Holdout_Evaluation","Use designated evaluation output")
    new_output(output);writej(output/"Run_Manifest.json",snap)
    records=[];halt=False
    for test in IDS:
        for v in VERSIONS:
            prefix=test+"_"+v.replace(".","_");target=output/(prefix+".json");log=output/(prefix+"_process.log")
            f,h,n,_=IDS[test]
            row=dict(Test=test,Filename=f,PdfSha256=h,Pages=n,ParserVersion=v,Outcome="not_run",StructureCheck="not_run",SourceUnchanged="not_checked",FrozenFilesUnchanged="not_checked",ResultFile=target.name,LogFile=log.name)
            if not halt:
                try:
                    verify_unchanged(root,snap)
                    print("RUN",test,v,flush=True)
                    start=time.perf_counter()
                    with log.open("xb") as stream:
                        proc=subprocess.run([sys.executable,"-B",str(parser/("parser_candidate_"+v.lower().replace(".","_")+".py")),str(info[test]["path"]),"--baseline",str(parser/"parser_candidate_v18_1.py"),"--output",str(target)],cwd=parser,stdout=stream,stderr=subprocess.STDOUT,timeout=900,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1",PYTHONUTF8="1"))
                    row.update(ReturnCode=proc.returncode,ElapsedSeconds=round(time.perf_counter()-start,3))
                    need(proc.returncode==0,"Parser exit failure")
                    d=readj(target);metrics,_=validate_output(d,info[test],v);row.update(metrics,StructureCheck="PASS",Outcome="completed_supported" if metrics["SupportedForPilot"] else "completed_unsupported")
                    # Same frozen scorer prediction schema checks, no scoring here.
                    row.update(SourceUnchanged="PASS",FrozenFilesUnchanged="PASS")
                    core.validate_predictions(d,row,test,v,pages)
                except Exception as e:
                    row.update(Outcome="failed",StructureCheck="FAIL",Error=str(e))
                try:
                    verify_unchanged(root,snap);row.update(SourceUnchanged="PASS",FrozenFilesUnchanged="PASS")
                except Exception as e:
                    row.update(Outcome="integrity_failure",StructureCheck="FAIL",SourceUnchanged="FAIL",FrozenFilesUnchanged="FAIL",Error=str(e));halt=True
            else:row["Outcome"]="not_run_integrity_halt"
            row["ResultSha256"]=sha(target) if target.exists() else None;row["LogSha256"]=sha(log) if log.exists() else None
            writej(output/(prefix+"_Receipt.json"),row);records.append(row)
            print("RESULT:",json.dumps(row,ensure_ascii=True),flush=True)
    good=all(r["StructureCheck"]=="PASS" and r["Outcome"].startswith("completed_") for r in records)
    writecsv(output/"Holdout_Report.csv",records)
    writej(output/"Holdout_Summary.json",dict(RunCount=4,Comparable=good,FinalIntegrity="FAIL" if halt else "PASS",Results=records))
    print("PASS: all four runs complete; scoring pending" if good else "FAIL: incomplete comparison; no accuracy computed")
    return 0 if good else 2

def compute(pages,truth,data):
    per=[];details=[];diag=[]
    for v in VERSIONS:
        for k,p in sorted(pages.items()):
            t,pn=k;sup,pred,owners=data[v,t];gt=truth[k];pp=pred[k]
            diag.append(dict(Version=v,Test=t,PdfPage=pn,Supported=sup,ReadingPageOwners=owners[pn],GroundTruthMarkers=len(gt),PredictedMarkers=len(pp)))
            for s in core.SCOPES:
                a=[m for m in gt if s=="All" or m["Scope"]==s];b=[m for m in pp if s=="All" or m["Scope"]==s]
                for metric in core.METRICS:
                    c,ds=core.compare(a,b,metric);meta=dict(Version=v,Test=t,PdfPage=pn,Supported=sup,Scope=s,Metric=metric)
                    per.append(dict(meta,**c))
                    for outcome,x,y in ds:details.append(dict(meta,Outcome=outcome,TruthId=x["Id"] if x else "",PredictionId=y["Id"] if y else "",TruthLabels="|".join(x["Labels"]) if x else "",PredictionLabels="|".join(y["Labels"]) if y else "",TruthBBox=json.dumps(x["BBox"]) if x else "",PredictionBBox=json.dumps(y["BBox"]) if y else ""))
    agg=[];pdf=[]
    for v in VERSIONS:
        for s in core.SCOPES:
            for m in core.METRICS:
                base=[r for r in per if r["Version"]==v and r["Scope"]==s and r["Metric"]==m]
                for subset in ("All8Pages","SupportedOnly","CommonSupportedOnly"):
                    rows=[r for r in base if subset=="All8Pages" or (r["Supported"] and (subset=="SupportedOnly" or all(data[w,r["Test"]][0] for w in VERSIONS)))]
                    agg.append(dict(Version=v,Subset=subset,Scope=s,Metric=m,Pages=len(rows),**core.aggregate(rows)))
                for t in IDS:
                    rows=[r for r in base if r["Test"]==t];pdf.append(dict(Version=v,Test=t,Supported=data[v,t][0],Scope=s,Metric=m,Pages=len(rows),**core.aggregate(rows)))
    return agg,pdf,per,details,diag

def score(root,output):
    _,info,pages,truth,snap=preflight(root)
    source=root/"FYP2_V19_6_Holdout_Evaluation"
    need(readj(source/"Run_Manifest.json")==snap,"Run manifest differs from pinned configuration")
    report=readj(source/"Holdout_Summary.json")
    need(report["RunCount"]==4 and report["Comparable"] is True and report["FinalIntegrity"]=="PASS","Incomplete/failed holdout runs")
    recs={(r["Test"],r["ParserVersion"]):r for r in report["Results"]};need(len(report["Results"])==len(recs)==4,"Duplicate/missing receipt")
    data={};hashes={n:sha(source/n) for n in ("Run_Manifest.json","Holdout_Summary.json","Holdout_Report.csv")}
    for t in IDS:
        for v in VERSIONS:
            prefix=t+"_"+v.replace(".","_");rn=prefix+"_Receipt.json";r=readj(source/rn)
            need(r==recs[t,v] and r["ResultFile"]==prefix+".json" and r["LogFile"]==prefix+"_process.log","Receipt mismatch")
            for f,h in ((r["ResultFile"],r["ResultSha256"]),(r["LogFile"],r["LogSha256"])):verify_hash(source/f,h);hashes[f]=h
            hashes[rn]=sha(source/rn)
            d=readj(source/r["ResultFile"])
            actual,_=validate_output(d,info[t],v);need(all(r[k]==val for k,val in actual.items()),"Structural receipt mismatch")
            data[v,t]=core.validate_predictions(d,r,t,v,pages)
    agg,pdf,per,details,diag=compute(pages,truth,data)
    verify_unchanged(root,snap)
    for n,h in hashes.items():verify_hash(source/n,h)
    need(output==root/"FYP2_V19_6_Formal_Scores","Use designated scoring output")
    new_output(output)
    for f,rows in (("Aggregate.csv",agg),("Per_PDF.csv",pdf),("Per_Page.csv",per),("Comparison_Detail.csv",details),("Page_Diagnostics.csv",diag)):writecsv(output/f,rows)
    primary=[r for r in agg if r["Subset"]=="All8Pages" and r["Scope"]=="All" and r["Metric"] in ("ExactGroup","Mention")]
    writej(output/"Primary_Scores.json",primary)
    writej(output/"Score_Manifest.json",dict(Configuration=snap,PredictionInputHashes=hashes,Status="HUMAN_REVIEWED_TEAM_HOLDOUT_SAMPLE",Limitations=["Eight sampled pages only","Team-reviewed AI-assisted annotations, not external certification","No bibliography identity or full-library accuracy measurement"]))
    print(json.dumps(primary,indent=2));print("PASS: formal scoring, frozen inputs unchanged",flush=True)

def self_test():
    verify_tools();core.self_test()
    need(selected(IDS["2024_2"][1],80)==[12,32,51,75] and selected(IDS["2025_3"][1],84)==[13,27,47,80],"Sample ranking")
    print("PASS: frozen sample selection and matching core")
    # Simulate full score tables, including unsupported, table, zero-truth and review cases.
    pages={};truth=collections.defaultdict(list);data={}
    for t,(_,h,n,_) in IDS.items():
        for pn in selected(h,n):pages[t,pn]={}
    k=("2024_2",12);m=dict(Id="m",BBox=[0,0,10,10],Labels=["1"],Scope="Prose")
    truth[k]=[m]
    for v in VERSIONS:
        for t in IDS:
            pp=collections.defaultdict(list);supported=v=="V19.6"
            if supported and t==k[0]:pp[k]=[dict(m,ReviewStatus="mapped_candidate")]
            data[v,t]=(supported,pp,collections.Counter())
    agg,_,per,_,_=compute(pages,truth,data)
    def find(v,m):return next(r for r in agg if (r["Version"],r["Subset"],r["Scope"],r["Metric"])==(v,"All8Pages","All",m))
    need((find("V19.5","Mention")["FN"],find("V19.6","Mention")["TP"],len(per))==(1,1,288),"All-eight-page scoring failed")
    need(find("V19.5","Mention")["PrecisionPct"] is None,"Undefined precision")
    neg=("2024_2",32)
    data["V19.6","2024_2"][1][neg]=[dict(m,Id="false-positive",ReviewStatus="needs_review")]
    agg,_,_,_,_=compute(pages,truth,data)
    need(find("V19.6","Mention")["FP"]==1 and find("V19.6","MappedOnlyMention")["FP"]==0,"Negative-page or review filtering failed")
    table=next(r for r in agg if r["Version"]=="V19.6" and r["Subset"]=="All8Pages" and r["Scope"]=="Table" and r["Metric"]=="Mention")
    need(table["RecallPct"] is None and table["PrecisionPct"] is None,"Empty table denominator policy")
    print("PASS: 8-page aggregation, unsupported misses, negative-page false positives, mapped-only scopes, undefined table scores")
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("stage",choices=["self-test","check","evaluate","score"]);p.add_argument("--root",type=Path);p.add_argument("--output",type=Path);a=p.parse_args()
    if a.stage=="self-test":self_test();return
    need(a.root is not None,"--root required");root=a.root.resolve()
    if a.stage=="check":preflight(root,require_freeze=False);self_test();print("PASS: full local preflight; NO PARSER RUN");return
    need(a.output is not None,"--output required")
    if a.stage=="evaluate":self_test();return run_all(root,a.output.resolve())
    score(root,a.output.resolve())
if __name__=="__main__":
    try:sys.exit(main())
    except Exception as e:print("STOP:",type(e).__name__,str(e),file=sys.stderr);sys.exit(1)
