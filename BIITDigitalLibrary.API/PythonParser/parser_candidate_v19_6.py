"""V19.6 bounded mixed-layout Intelligent Systems pilot.
Single-profile and unrelated publications delegate unchanged to V19.5.
Mixed-profile detection is TOC/typography based, never fixture based.
All extraction output remains unverified; source PDFs are read-only.
"""
import argparse
import collections
import json
import re
from pathlib import Path
import pymupdf
import parser_candidate_v19_5 as v195

v19, v191, v192, v193, v194 = v195.v19, v195.v191, v195.v192, v195.v193, v195.v194
VERSION = "V19.6"
MIXED = "is_mixed_superscript"


def find_starts(doc):
    toc = [v193.page_lines(doc[i]) for i in range(2,4)]
    all_lines = {n:v193.page_lines(doc[n-1]) for n in range(5,len(doc)+1)}
    starts=[]
    for layout in v194.LAYOUTS:
        for n,ls in all_lines.items():
            if v194.footer(ls,doc[n-1].rect.height):
                a=v195.start(ls,layout,toc)
                if a:starts.append((n,*a,layout))
    return sorted(starts,key=lambda x:x[0]),all_lines


def profile_for(layout):
    return (layout[0],re.compile(layout[3]),(8.7,9.2),re.compile(layout[3]),(7.7,8.3),"decimal")


def bibliography(doc,all_lines,pages,layout,base):
    appendix=any(t=="APPENDIX: RELATED" for pn in pages for _,t,_ in all_lines[pn])
    decimal=any(t=="REFERENCES" for pn in pages for _,t,_ in all_lines[pn])
    if appendix and decimal:return [],{"Status":"mixed_sections_need_review"},None,{}
    if appendix:return v195.appendix_bibliography(doc,all_lines,pages,layout,base)
    refs,audit,bound,mapping=v195.decimal_bibliography(doc,all_lines,pages,layout,base)
    if layout[0]!="is_adelle_superscript" or audit.get("Status")!="unverified_heading":return refs,audit,bound,mapping
    # Only a single literal REFERENCES heading across this article may use
    # the observed alternate bold heading face, independent of the title.
    headings=[(pn,b,ss) for pn in pages for b,t,ss in all_lines[pn] if t=="REFERENCES"]
    if len(headings)!=1:return refs,audit,bound,mapping
    if not all(v195.byfont(s,"Montserrat-Bold") and v195.near(s,12) for s in headings[0][2]):return refs,audit,bound,mapping
    alt=(layout[0],"Montserrat-Bold",*layout[2:])
    r,a,b,m=v195.decimal_bibliography(doc,all_lines,pages,alt,base)
    if a.get("Status")=="geometry_candidates" and r and a.get("ObservedNumberedLabels")==a.get("SourceLabels") and not a.get("UnparsedLabels"):
        a["HeadingFontVariant"]="Montserrat-Bold"
        return r,a,b,m
    return refs,audit,bound,mapping


def rotated_table_markers(page,article,index,mapping,digest,layout,profile):
    """Narrow 90-degree author/year grid; require genuine raised local marker.
    On vertical text the superscript flag can be absent. Use the writing
    direction, physical x baseline displacement, adjacency, font/size and
    color, and a unique grid cell in the row of the author/year header.
    No mutation of page rotation or coordinate remapping.
    """
    if layout[0]!="is_adv_superscript":return
    font=profile[1]
    rows=[]
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines",[]):
            if tuple(line.get("dir",()))!=(0.0,-1.0):continue
            ss=[s for s in line["spans"] if s["text"].strip()]
            if ss:rows.append(("".join(s["text"] for s in line["spans"]).strip(),ss))
    headers=[ss for t,ss in rows if v195.clean(t).casefold()=="authors, year" and all(v195.byfont(s,layout[4]) and v195.near(s,8) for s in ss)]
    captions=[ss for t,ss in rows if re.match(r"^TABLE\s+[1-9]\d*\.",t)]
    if len(headers)!=1 or not captions:return
    def bbox(ss):
        rect=pymupdf.Rect(ss[0]["bbox"])
        for s in ss[1:]:rect|=pymupdf.Rect(s["bbox"])
        return rect
    h=bbox(headers[0]);grids=[]
    # find_tables detects the physical rectangular grid even when its
    # extracted header order is reversed by rotated text.
    for table in page.find_tables().tables:
        if table.row_count<3 or table.col_count<3:continue
        for row in table.rows:
            cells=[pymupdf.Rect(c) for c in row.cells if c]
            hits=[i for i,c in enumerate(cells) if c.contains(h)]
            if len(hits)==1:grids.append([c for i,c in enumerate(cells) if i!=hits[0] and c.x0>h.x0])
    if len(grids)!=1:return
    cells=grids[0]
    for _,ss in rows:
        for i,s in enumerate(ss):
            if not i or not font.fullmatch(s["font"]):continue
            left=ss[i-1];raw=s["text"].strip();labels=v191.security_labels(raw)
            if not labels or not all(l.isdigit() for l in labels):continue
            before="".join(x["text"] for x in ss[:i]).strip()
            after="".join(x["text"] for x in ss[i+1:]).strip()
            # Author text ends in a comma; a following four-digit year is
            # permitted, unlike numeric data cells or arbitrary equations.
            if not re.search(r"[A-Za-z]{2}",before) or not before.endswith(","):continue
            if after and not re.fullmatch(r"(?:19|20)\d{2}",after):continue
            if not font.fullmatch(left["font"]) or not v195.near(left,8):continue
            if not .60<=s["size"]/left["size"]<=.83 or s["color"]==left["color"]:continue
            if not 1.5<=left["origin"][0]-s["origin"][0]<=4.5:continue
            if abs(s["origin"][1]-left["bbox"][1])>2:continue
            rect=pymupdf.Rect(s["bbox"]);full=bbox(ss)
            if sum(c.contains(full) for c in cells)!=1:continue
            m=v191.make_marker(page,article,index,mapping,raw,"table_numeric_superscript",labels,rect,digest,[])
            if m:m["Context"]="table";yield m


def zero(data,pdf,baseline,reason):
    result=v195.zero(data,pdf,baseline,reason)
    result["InTextCitationAnalysis"]["Version"]=VERSION
    return result


def mixed(data,pdf,baseline,doc,starts,all_lines):
    if len({s[0] for s in starts})!=len(starts):return zero(data,pdf,baseline,"Conflicting TOC-matched article ownership across layouts")
    base=v19.load_baseline(baseline);digest=v19.sha256_file(pdf)
    result=dict(data,Magazine=dict(data["Magazine"],Name=v194.PUBLICATION),Articles=[])
    blocks=[];audits=[];layout_audit=[];evidences=[]
    totals=collections.Counter(DetectedMarkers=0,MappedCandidateMarkers=0,NeedsReviewMarkers=0,MappedCandidateMentions=0)
    for k,(n,title,authors,layout) in enumerate(starts):
        stop=starts[k+1][0] if k+1<len(starts) else len(doc)+1
        pages=[]
        for pn in range(n,stop):
            ls=all_lines[pn]
            if not v194.footer(ls,doc[pn-1].rect.height) or any(t=="RETRACTION" and b[1]<100 for b,t,s in ls):break
            if pn!=n and any(v195.title_rows(ls,l) for l in v194.LAYOUTS):break
            pages.append(pn)
        if not pages:continue
        profile=profile_for(layout)
        refs,audit,bound,mapping=bibliography(doc,all_lines,pages,layout,base)
        e,_=v192.profile_evidence(doc,pages,profile)
        accepted=bool(v192.passes(e) and bound and mapping and audit.get("Status")=="geometry_candidates")
        if not accepted:
            # Never expose unverified mappings when a local profile or its
            # bibliography does not meet the existing evidence checks.
            mapping={};refs=[];bound=None
        article={"Title":title,"PFrom":pages[0],"PTo":pages[-1],"Authors":authors,"ArticleReferences":refs}
        index=len(result["Articles"]);result["Articles"].append(article);audits.append(audit)
        evidences.append(e);layout_audit.append({"ArticleIndex":index,"LayoutProfile":layout[0],"Evidence":e,"AcceptedForPilot":accepted})
        markers=[];skipped=[]
        for pn in pages:
            if not accepted or pn>bound[0]:
                skipped.append({"PdfPage":pn,"Reason":"no_verified_local_bibliography_or_after_reference_heading"});continue
            page=doc[pn-1]
            for m in v192.new_superscript_page(page,article,index,mapping,digest,profile):
                if not v195.before_heading(m,page,bound):continue
                if m["Style"]=="appendix_superscript" and all(t["SourceReferenceLabel"].startswith("A") and t["ReferenceIndex"] is not None for t in m["ReferenceTargets"]):
                    m["ReviewReasons"]=[r for r in m["ReviewReasons"] if r!="appendix_source_label_not_audited"]
                    m["ReviewStatus"]="needs_review" if m["ReviewReasons"] else "mapped_candidate"
                markers.append(m)
            for detector,args in ((v195.table_markers,(profile,)),(rotated_table_markers,(layout,profile))):
                # Rotated grid coordinates cannot safely use ordinary two-column
                # bibliography ordering on the heading page itself.
                if detector is rotated_table_markers and pn==bound[0]:continue
                for m in detector(page,article,index,mapping,digest,*args):
                    if v195.before_heading(m,page,bound):markers.append(m)
        markers=sorted({m["MarkerId"]:m for m in markers}.values(),key=lambda m:(m["PdfPage"],m["BBox"][1],m["BBox"][0],m["MarkerId"]))
        mapped=[m for m in markers if m["ReviewStatus"]=="mapped_candidate"]
        counts=collections.Counter(str(t["ReferenceNumber"]) for m in mapped for t in m["ReferenceTargets"])
        source_counts=collections.Counter(t["SourceReferenceLabel"] for m in mapped for t in m["ReferenceTargets"])
        totals.update(DetectedMarkers=len(markers),MappedCandidateMarkers=len(mapped),NeedsReviewMarkers=len(markers)-len(mapped),MappedCandidateMentions=sum(counts.values()))
        blocks.append({"ArticleIndex":index,"Title":title,"LayoutProfile":layout[0],"Status":"pilot_candidates_only" if accepted else "no_verified_local_bibliography","ReadingPages":pages,"SkippedPages":skipped,
                       "SourceLabelMap":[{"SourceReferenceLabel":label,"ReferenceIndex":j,"ReferenceNumber":refs[j]["ref_no"]} for label,indices in mapping.items() for j in indices],"Markers":markers,"MappedCandidateMentionsByReference":dict(counts),"MappedCandidateMentionsBySourceLabel":dict(source_counts)})
    if not any(a["AcceptedForPilot"] for a in layout_audit):return zero(data,pdf,baseline,"No mixed-layout article with verified local evidence")
    result["TotalArticlesExtracted"]=len(result["Articles"])
    evidence={"BodyTextCharacters":sum(e["BodyTextCharacters"] for e in evidences),"ReferenceLabelLines":sum(e["ReferenceLabelLines"] for e in evidences),"ReferenceHeadingPages":sorted({p for e in evidences for p in e["ReferenceHeadingPages"]}),"ArticleProfiles":layout_audit}
    blob=v19.git_blob_hash(baseline)
    result["InTextCitationAnalysis"]={"Version":VERSION,"PdfSha256":digest,"BaselineGitBlob":blob,"BaselineMatchesTestedVersion":blob==v19.BASELINE_BLOB,
        "PublicationSupportedForPilot":True,"Status":"unverified_candidates","LayoutProfile":MIXED,"LayoutEvidence":evidence,"ReferenceIndexConvention":"zero-based index in returned ArticleReferences array",
        "Summary":dict(totals),"Articles":blocks,"BibliographyRepairAudit":[],"IntelligentSystemsMetadataAudit":{"Status":"unverified_layout_reconstruction","OriginalMagazine":data["Magazine"],"OriginalArticleCount":len(data["Articles"]),"Bibliographies":audits},
        "Limitations":["Mixed TOC-matched Intelligent Systems profiles only; uncertain ownership or local bibliography withheld.","Rotated table support restricted to evidenced AdvOT author/year grids with 90-degree writing direction.","All records are candidates; no database writes or full-library accuracy claim."]}
    return result


def run(pdf,baseline):
    with pymupdf.open(pdf) as doc:
        if v194.identifies(doc):
            starts,lines=find_starts(doc)
            if len({s[3][0] for s in starts})>1:
                data,_=v191.parse_baseline(pdf,baseline)
                return mixed(data,pdf,baseline,doc,starts,lines)
    result=v195.run(pdf,baseline)
    result["InTextCitationAnalysis"]["Version"]=VERSION
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path);p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"));p.add_argument("--output",type=Path,required=True);p.add_argument("--annotated-pdf",type=Path)
    a=p.parse_args()
    paths=[a.pdf.resolve(),a.baseline.resolve(),a.output.resolve()]+([a.annotated_pdf.resolve()] if a.annotated_pdf else [])
    if len(paths)!=len(set(paths)):p.error("Input, parser and output paths must differ")
    for out in (a.output,a.annotated_pdf):
        if out and out.exists():p.error("Refusing to overwrite output: "+str(out))
    result=run(a.pdf,a.baseline)
    with a.output.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2)
    if a.annotated_pdf:v19.write_highlight_pdf(a.pdf,a.annotated_pdf,result["InTextCitationAnalysis"])


if __name__=="__main__":main()
