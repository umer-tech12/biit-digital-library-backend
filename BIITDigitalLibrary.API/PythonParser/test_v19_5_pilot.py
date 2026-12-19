"""V19.5 source-checked diagnostic and legacy regression checks.
The former V19.4 holdout is now diagnostic data, not an independent V19.5 test.
Run with frozen V18.1–V19.4 and existing score_v19_4_holdout.py.
"""
import argparse
import collections
import json
import tempfile
from pathlib import Path
import pymupdf
import parser_candidate_v19 as v19
import parser_candidate_v19_4 as v194
import parser_candidate_v19_5 as v195
import test_v19_4_pilot as t194
import test_v19_3_pilot as t193
import score_v19_4_holdout as score

FINGERPRINTS=dict(t194.FINGERPRINTS,**{"parser_candidate_v19_4.py":"64c80ed0755c528e414735f8d193f0123e5b55010b7fbc6e742e6066ab2aa16a"})
DIAGNOSTIC={
 "2024_4":("d02402cb63717556690d0de3daeeeae2b01e21988c8cdedf2bdcd8eea843bc59",
          [(7,13,5,15),(14,24,4,20),(25,38,2,31),(39,50,5,20),(52,61,5,19),(62,74,3,20),(76,84,5,20),(85,89,1,5)],
          (234,228,6,274)),
 "2025_4":("c4691bc3e4912ff6c56e5a3f596cd0de0c93cb1dc4c80dc5d1ea9f4f545a9cbf",
          [(7,9,4,6),(10,20,10,22),(21,30,2,26),(31,38,3,17),(39,47,3,20),(48,56,3,20),(57,65,4,41),(66,74,2,23)],
          (224,222,2,260)),
}
KEYS=t194.KEYS


def check(label,condition):
    if not condition:raise AssertionError(label)
    print("PASS:",label,flush=True)


def actual(r):
    return [(a["PFrom"],a["PTo"],len(a["Authors"]),len(a["ArticleReferences"])) for a in r["Articles"]]


def marker_dict(r):
    return {m["MarkerId"]:m for b in r["InTextCitationAnalysis"]["Articles"] for m in b["Markers"]}


def check_integrity(name,pdf,r,expected_counts,annotate=True):
    a=r["InTextCitationAnalysis"]
    check(name+" supported and source fingerprint",a["PublicationSupportedForPilot"] and a["PdfSha256"]==v19.sha256_file(pdf) and r["Magazine"]["Name"]==v194.PUBLICATION)
    check(name+" candidate counts",tuple(a["Summary"][k] for k in KEYS)==expected_counts)
    owners=collections.Counter(p for b in a["Articles"] for p in b["ReadingPages"]);ids=set();mapped=0;mentions=0
    with pymupdf.open(pdf) as doc:
        assert len(r["Articles"])==len(a["Articles"])==len(a["IntelligentSystemsMetadataAudit"]["Bibliographies"])
        for i,(b,article,audit) in enumerate(zip(a["Articles"],r["Articles"],a["IntelligentSystemsMetadataAudit"]["Bibliographies"])):
            assert b["ArticleIndex"]==i and b["Title"]==article["Title"]
            assert b["ReadingPages"]==list(range(article["PFrom"],article["PTo"]+1))
            assert audit["Status"]=="geometry_candidates" and audit["ObservedNumberedLabels"]==audit["SourceLabels"] and not audit["UnparsedLabels"]
            source_map={x["SourceReferenceLabel"]:x["ReferenceIndex"] for x in b["SourceLabelMap"]}
            refs=article["ArticleReferences"]
            assert sorted(source_map.values())==list(range(len(refs)))
            assert len(source_map)==len(refs)
            assert {str(x) for x in audit["SourceLabels"]}==set(source_map)
            counts=collections.Counter();source_counts=collections.Counter()
            for m in b["Markers"]:
                n=m["PdfPage"]
                assert n in b["ReadingPages"] and owners[n]==1 and m["MarkerId"] not in ids
                ids.add(m["MarkerId"])
                assert pymupdf.Rect(0,0,doc[n-1].cropbox.width,doc[n-1].cropbox.height).contains(pymupdf.Rect(m["BBox"]))
                assert m["ReferenceTargets"] and len(set(t["SourceReferenceLabel"] for t in m["ReferenceTargets"]))==len(m["ReferenceTargets"])
                for t in m["ReferenceTargets"]:
                    label=t["SourceReferenceLabel"];j=t["ReferenceIndex"]
                    if j is not None:assert source_map[label]==j and refs[j]["ref_no"]==t["ReferenceNumber"]
                if m["ReviewStatus"]=="mapped_candidate":
                    assert not m["ReviewReasons"] and all(t["ReferenceIndex"] is not None for t in m["ReferenceTargets"])
                    mapped+=1
                    for t in m["ReferenceTargets"]:
                        counts[str(t["ReferenceNumber"])]+=1;source_counts[t["SourceReferenceLabel"]]+=1;mentions+=1
                else:assert m["ReviewStatus"]=="needs_review" and m["ReviewReasons"]
                if m["Style"]=="table_numeric_superscript":assert m["Context"]=="table"
            assert dict(counts)==b["MappedCandidateMentionsByReference"] and dict(source_counts)==b["MappedCandidateMentionsBySourceLabel"]
        assert all(n==1 for n in owners.values())
    check(name+" source labels, ownership, coordinates, unique IDs and accounting",
          (len(ids),mapped,len(ids)-mapped,mentions)==expected_counts)
    if annotate:
        with tempfile.TemporaryDirectory() as temp:
            output=Path(temp)/"annotated.pdf"
            v19.write_highlight_pdf(pdf,output,a)
            with pymupdf.open(output) as doc:
                check(name+" annotated copy matches marker count",sum(1 for p in doc for x in p.annots() if x.info.get("title")=="V19 unverified citation candidate")==len(ids))


def diagnostic(name,pdf,base):
    digest,ranges,counts=DIAGNOSTIC[name]
    check(name+" exact diagnostic source",v19.sha256_file(pdf)==digest)
    r=v195.run(pdf,base);print(name,"ACTUAL:",actual(r),r["InTextCitationAnalysis"]["Summary"],flush=True)
    check(name+" source-checked ranges, complete bylines and numbered reference inventory",actual(r)==ranges)
    check_integrity(name,pdf,r,counts)
    a=r["InTextCitationAnalysis"];by_start={x["PFrom"]:(x,b,au) for x,b,au in zip(r["Articles"],a["Articles"],a["IntelligentSystemsMetadataAudit"]["Bibliographies"])}
    if name=="2024_4":
        check("2024 p39 recovered complete accented author names",by_start[39][0]["Authors"]==["Luca Nannini","Jose Maria Alonso-Moral","Alejandro Catalá","Manuel Lama","Senén Barro"])
        check("2024 p62 retained complete degree-symbol title",by_start[62][0]["Title"]=="Tile-Weighted Rate-Distortion Optimized Packet Scheduling for 360° Virtual-Reality Video Streaming")
        ms=[m for m in by_start[76][1]["Markers"] if m["PdfPage"]==81]
        check("2024 p81 eighteen table markers, repeated label 1 preserved",len(ms)==18 and all(m["Style"]=="table_numeric_superscript" and m["ReviewStatus"]=="mapped_candidate" for m in ms) and [int(m["RawMarker"]) for m in ms]==[1,1,2,6,5,14,7,15,16,3,4,17,18,10,11,12,19,20])
    else:
        check("2025 p10 complete ten-author byline",len(by_start[10][0]["Authors"])==10 and by_start[10][0]["Authors"][-1]=="Venkatramanan S. Subrahmanian")
        src=by_start[7][1]["SourceLabelMap"];ms=[m for m in by_start[7][1]["Markers"] if m["PdfPage"]==8]
        check("2025 appendix labels A1..A6 separate from decimal labels",list(x["SourceReferenceLabel"] for x in src)==["A"+str(i) for i in range(1,7)] and len(ms)==3 and {m["RawMarker"] for m in ms}=={"A1","A2","A3"} and all(m["ReviewStatus"]=="mapped_candidate" for m in ms))
        check("2025 captured malformed source labels without losing bibliography entries",
              [(x["SourceReferenceLabel"],x["RawLabel"]) for x in by_start[10][2]["LabelPunctuationRepairs"]]==[(9,"[9.")] and
              [(x["SourceReferenceLabel"],x["RawLabel"]) for x in by_start[48][2]["LabelPunctuationRepairs"]]==[(14,"14")])
    check(name+" PDF unchanged",v19.sha256_file(pdf)==digest)
    return r


def diagnostic_score(results,truth_path):
    digest=score.fsha(truth_path);check("frozen AI-assisted diagnostic annotations",digest==score.TRUTH_SHA)
    truth=score.readj(truth_path.read_bytes());score.validate_truth(truth)
    for metric,expected in (("Location",36),("ExactGroup",36),("Mention",37),("MappedOnlyExactGroup",36),("MappedOnlyMention",37)):
        total=collections.Counter()
        for p in truth["Pages"]:
            k,n=p["Test"],p["PdfPage"]
            t=[score.item(m) for m in truth["Markers"] if m["Test"]==k and m["PdfPage"]==n]
            pr=[dict(Id=m["MarkerId"],BBox=m["BBox"],Labels=[x["SourceReferenceLabel"] for x in m["ReferenceTargets"]],ReviewStatus=m["ReviewStatus"])
                for b in results[k]["InTextCitationAnalysis"]["Articles"] for m in b["Markers"] if m["PdfPage"]==n]
            c,_=score.compare(t,pr,metric);total.update({k:c[k] for k in ("TP","FP","FN")})
        check("diagnostic six-page geometry + labels: "+metric, (total["TP"],total["FP"],total["FN"])==(expected,0,0))
    check("diagnostic truth unchanged",score.fsha(truth_path)==digest)


def old_is(name,pdf,base):
    digest,ranges,old_counts,_=t194.FROZEN[name]
    check(name+" exact prior development PDF",v19.sha256_file(pdf)==digest)
    old=v194.run(pdf,base);new=v195.run(pdf,base)
    check(name+" previous metadata and bibliography fields unchanged",
          {k:v for k,v in old.items() if k!="InTextCitationAnalysis"}=={k:v for k,v in new.items() if k!="InTextCitationAnalysis"} and actual(new)==ranges)
    om,nm=marker_dict(old),marker_dict(new);extra=[m for k,m in nm.items() if k not in om]
    check(name+" all previous marker records unchanged",all(nm.get(k)==m for k,m in om.items()))
    expected=[(34,l) for l in ["2","3"]*4] if name=="IS_2024_3" else []
    check(name+" only visually source-checked table additions",[(m["PdfPage"],m["RawMarker"]) for m in extra]==expected and all(m["Style"]=="table_numeric_superscript" and m["ReviewStatus"]=="mapped_candidate" for m in extra))
    n=len(extra);check_integrity(name,pdf,new,(old_counts[0]+n,old_counts[1]+n,old_counts[2],old_counts[3]+n),False)
    check(name+" PDF unchanged",v19.sha256_file(pdf)==digest)


def parity(pdf,base,digest):
    check(pdf.name+" exact prior fixture",v19.sha256_file(pdf)==digest)
    old=v194.run(pdf,base);new=v195.run(pdf,base)
    new["InTextCitationAnalysis"]["Version"]=old["InTextCitationAnalysis"]["Version"]
    check(pdf.name+" full V19.4 parity except version",new==old)
    check(pdf.name+" PDF unchanged",v19.sha256_file(pdf)==digest)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for a in ("is-2024-4","is-2025-4","is-2024-3","is-2025-2","previous-development","cacm","security","tse","diagnostic-truth"):
        p.add_argument("--"+a,required=True,type=Path)
    p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"));a=p.parse_args()
    for file,digest in FINGERPRINTS.items():check(file+" frozen",v19.sha256_file(a.baseline.with_name(file))==digest)
    results={n:diagnostic(n,pdf,a.baseline) for n,pdf in (("2024_4",a.is_2024_4),("2025_4",a.is_2025_4))}
    diagnostic_score(results,a.diagnostic_truth)
    for n,pdf in (("IS_2024_3",a.is_2024_3),("IS_2025_2",a.is_2025_2)):old_is(n,pdf,a.baseline)
    for prefix in ("01","03","05","07","09","12"):
        paths=list(a.previous_development.glob(prefix+"_*.pdf"))
        if len(paths)!=1:p.error("Expected exactly one development file for "+prefix)
        parity(paths[0],a.baseline,t193.DEVELOPMENT[prefix][0])
    for label,pdf in (("CACM",a.cacm),("Security",a.security),("TSE",a.tse)):
        parity(pdf,a.baseline,t193.REGRESSION[label][0])
    for file,digest in FINGERPRINTS.items():check(file+" remains unchanged",v19.sha256_file(a.baseline.with_name(file))==digest)
    print("PASS: V19.5 pilot. Diagnostic data reused, fresh independent evaluation pending.",flush=True)


if __name__=="__main__":main()
