"""Regression and tamper rejection tests for the frozen V19.4 inputs."""
import argparse
import contextlib
import io
import json
from pathlib import Path
import score_v19_4_holdout as s

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--archive",required=True,type=Path)
    a=p.parse_args()
    s.self_test()
    before=s.fsha(a.archive)
    blobs,_=s.load_files(None,a.archive)
    def mutate(name,change):
        b=dict(blobs);d=s.readj(b[name]);change(d);b[name]=json.dumps(d).encode();return b
    def reject(name,b):
        try:
            with contextlib.redirect_stdout(io.StringIO()):s.audit_inputs(b)
        except (ValueError,KeyError,TypeError,IndexError) as e:
            print("PASS: rejected",name,"|",e)
        else:raise AssertionError("accepted "+name)
    reject("truth tampering",mutate("Ground_Truth.json",lambda d:d["Markers"].pop()))
    reject("incorrect source identity",mutate("2024_4_V19_4.json",lambda d:d["InTextCitationAnalysis"].update(PdfSha256="bad")))
    reject("unsupported status mismatch",mutate("2024_4_V19_4.json",lambda d:d["InTextCitationAnalysis"].update(PublicationSupportedForPilot=False)))
    reject("duplicate marker ID",mutate("2024_4_V19_4.json",lambda d:d["InTextCitationAnalysis"]["Articles"][0]["Markers"].append(d["InTextCitationAnalysis"]["Articles"][0]["Markers"][0])))
    reject("wrong target index",mutate("2024_4_V19_4.json",lambda d:d["InTextCitationAnalysis"]["Articles"][0]["Markers"][0]["ReferenceTargets"][0].update(ReferenceIndex=999)))
    reject("invalid rectangle",mutate("2024_4_V19_4.json",lambda d:d["InTextCitationAnalysis"]["Articles"][0]["Markers"][0].update(BBox=[0,0,9999,9999])))
    reject("missing receipt",{k:v for k,v in blobs.items() if k!="2025_4_V19_4_Receipt.json"})
    reject("modified receipt",mutate("2025_4_V19_4_Receipt.json",lambda d:d["Metrics"].update(DetectedMarkers=999)))
    pages,truth,ds=s.audit_inputs(blobs)
    assert len(pages)==6
    for v in s.VERSIONS:
        assert sum(len(ds[v,t][1][t,n]) for t,n in pages)==0
    assert sum(len(truth[k]) for k in pages)==36
    assert sum(len(m["Labels"]) for k in pages for m in truth[k])==37
    assert s.fsha(a.archive)==before
    print("PASS: archive input totals and eight integrity rejection cases; original archive unchanged")
if __name__=="__main__":main()
