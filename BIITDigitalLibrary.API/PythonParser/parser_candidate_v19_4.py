"""V19.4 IEEE Intelligent Systems layout adapter. Candidate-only, no database writes."""
import argparse
import collections
import json
import re
import unicodedata
from pathlib import Path
import pymupdf
import parser_candidate_v19 as v19
import parser_candidate_v19_1 as v191
import parser_candidate_v19_2 as v192
import parser_candidate_v19_3 as v193

VERSION = "V19.4"
PUBLICATION = "IEEE Intelligent Systems"
LAYOUTS = [
    ("is_adv_superscript", "AdvOT6028dd5b", "AdvOT0beba55a",
     r"AdvOT(?:8a0ae023|1e96886c\.I)(?:\+[\da-fA-F]+)?", "AdvOTd0603332.B"),
    ("is_adelle_superscript", "Montserrat-SemiBold", "AdelleSans-Semibold",
     r"AdelleSans-(?:Regular|Italic)", "AdelleSans-Bold"),
]
LABEL = re.compile(r"^(\d{1,3})\.\s+")
SECTION = re.compile(r"^(FEATURE ARTICLE|DEPARTMENT|COLUMN):")
def clean(t):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC",t).replace("\u00ad","")).strip()
def key(t):
    return "".join(c for c in clean(t).casefold() if c.isalnum())
def near(s, size):
    return abs(s["size"]-size)<.25
def byfont(s, font):
    return s["font"]==font or s["font"].startswith(font+"+")
def identifies(doc):
    if len(doc)<6:return False
    cover=doc[0].get_text().lower()
    toc=" ".join(doc[i].get_text() for i in range(2,min(4,len(doc))))
    return "computer.org/intelligent" in cover and "1541-1672" in toc
def footer(lines, height):
    return any(t==PUBLICATION and b[1]>height*.9 for b,t,s in lines)
def start(lines, layout, toc):
    _,titlefont,authorfont,_,_=layout
    sections=[t for b,t,s in lines if b[1]<100 and SECTION.match(t)]
    titles=[(b,t) for b,t,s in lines if b[1]<260 and all(byfont(x,titlefont) and near(x,20) for x in s)]
    if not sections or not titles:return None
    titles.sort()
    titles.sort(key=lambda r:(r[0][1],r[0][0]))
    title=clean(" ".join(t for b,t in titles))
    if key(title) not in toc:return None
    end=max(b[3] for b,t in titles)
    # Byline font is distinct from affiliation italic and body. Split only
    # punctuation/conjunctions, preserve original accents and author ordering.
    byrows=collections.defaultdict(list)
    for b,t,ss in lines:
        if end-1<=b[1]<min(end+175,340):
            for s in ss:
                if near(s,9) and (byfont(s,authorfont) or byfont(s,authorfont+"Itali") and s["text"].strip()==","):
                    byrows[round(s["origin"][1])].append((s["bbox"][0],s["bbox"][2],s["text"]))
    authors=[]
    for y,row in sorted(byrows.items()):
        pieces=[]; previous=None
        for x,right,t in sorted(row):
            if previous is not None and x-previous>1 and not t.startswith((" ",",")):pieces.append(" ")
            pieces.append(t);previous=right
        raw=clean("".join(pieces))
        for a in re.split(r"\s*,\s*|\s+and\s+|^and\s+",raw):
            a=re.sub(r"^and\s+", "", clean(a).strip(" ,"))
            if a and key(a) in toc and len(a.split())>=2 and a not in authors:authors.append(a)
            elif a:return None
    if not authors:return None
    return title,authors
def ordered_rows(lines,width):
    # Two-column body starts at ~48/64 and ~284/300. Use x0 instead
    # of bbox center; reject wide spans in the bibliography collector.
    for side in (0,1):
        rows=[(b,t,s) for b,t,s in lines if int(b[0]>width*.45)==side]
        for b,t,s in sorted(rows,key=lambda r:(round(r[0][1],1),r[0][0])):
            yield side,b,t,s
def bibliography(doc, all_lines, pages, layout, base):
    _,headfont,_,pattern,biofont=layout
    ref_font=re.compile(pattern + (r"|AdvP4C4E(?:59|74)" if layout[0]=="is_adv_superscript" else ""))
    headings=[(n,b) for n in pages for b,t,s in all_lines[n] if t=="REFERENCES" and all(byfont(x,headfont) and near(x,12) for x in s)]
    if len(headings)!=1:return [],{"Status":"unverified_heading","HeadingPages":[n for n,b in headings]},None
    hn,hbox=headings[0]
    hside=int(hbox[0]>doc[hn-1].rect.width*.45)
    records=[]; active=False; last_y=None; last_col=None
    for n in pages:
        if n<hn:continue
        page=doc[n-1]
        for side,b,t,ss in ordered_rows(all_lines[n],page.rect.width):
            if n==hn and (side<hside or side==hside and b[1]<hbox[3]-1):continue
            if b[1]<65 or b[3]>page.rect.height*.94:continue
            if active and any(byfont(s,biofont) and near(s,8) for s in ss):
                # Author biographies begin in bold; bibliography has ended.
                return finalize(records,base,hn,hbox)
            if not all(ref_font.fullmatch(s["font"]) and near(s,8) for s in ss):continue
            if b[2]-b[0]>page.rect.width*.48:continue
            m=LABEL.match(t)
            if m:
                records.append([int(m.group(1)),m.string[m.end():]])
                active=True
            elif active:
                # A long gap without a numbered label is not a continuation.
                if last_col==(n,side) and last_y is not None and b[1]-last_y>25:
                    # Leave suspicious lines out rather than truncate later numbered entries.
                    continue
                records[-1][1]+=" "+t
            else:continue
            last_y=b[1];last_col=(n,side)
    return finalize(records,base,hn,hbox)
def finalize(records,base,hn,hbox):
    nums=[n for n,t in records]
    audit={"HeadingPdfPage":hn,"SourceLabels":nums,"Status":"geometry_candidates","RawEntries":[{"ReferenceNumber":n,"RawReference":clean(t)} for n,t in records]}
    if not nums or nums!=list(range(1,len(nums)+1)):
        audit["Status"]="noncontiguous_or_duplicate_labels";return [],audit,(hn,hbox)
    refs=[]
    for n,t in records:
        r=base.parse_single_reference(n,clean(t))
        if r:refs.append(r)
    audit["UnparsedLabels"]=sorted(set(nums)-{r["ref_no"] for r in refs})
    return refs,audit,(hn,hbox)
def zero(data,pdf,baseline,reason):
    # Fail closed even if the baseline happened to misname this as a known title.
    z=v193.analyze(dict(data,Magazine=dict(data["Magazine"],Name=PUBLICATION)),pdf,baseline,[])
    a=z["InTextCitationAnalysis"];a["Version"]=VERSION
    a["IntelligentSystemsMetadataAudit"]={"Status":"unsupported","Reason":reason,"OriginalMagazine":data["Magazine"]}
    return z
def adapt(data,pdf,baseline,doc):
    base=v19.load_baseline(baseline)
    toc=key(" ".join(doc[i].get_text() for i in range(2,4)))
    all_lines={n:v193.page_lines(doc[n-1]) for n in range(5,len(doc)+1)}
    candidates=[]
    for layout in LAYOUTS:
        starts=[]
        for n,lines in all_lines.items():
            if footer(lines,doc[n-1].rect.height):
                a=start(lines,layout,toc)
                if a:starts.append((n,*a))
        if starts:candidates.append((layout,starts))
    if len(candidates)!=1:return zero(data,pdf,baseline,"No unique title/byline layout matching contents page")
    layout,starts=candidates[0]
    if len(starts)<2:return zero(data,pdf,baseline,"Insufficient article starts")
    profile=(layout[0],re.compile(layout[3]),(8.7,9.2),re.compile(layout[3]),(7.7,8.3),"decimal")
    result=dict(data,Magazine=dict(data["Magazine"],Name=PUBLICATION),Articles=[])
    audits=[]; bounds=[]; pagesets=[]
    for i,(n,title,authors) in enumerate(starts):
        stop=starts[i+1][0] if i+1<len(starts) else len(doc)+1
        pages=[]
        for p in range(n,stop):
            ls=all_lines[p]
            if not footer(ls,doc[p-1].rect.height) or any(t=="RETRACTION" and b[1]<100 for b,t,s in ls):break
            # A new title not validated by the TOC must not be assigned to
            # the preceding article.
            if p!=n and any(b[1]<260 and all(byfont(x,layout[1]) and near(x,20) for x in ss) for b,t,ss in ls):break
            pages.append(p)
        if not pages:continue
        refs,audit,bound=bibliography(doc,all_lines,pages,layout,base)
        if bound:
            hp,hb=bound; labels=[]
            for pn in pages:
                if pn<hp:continue
                width=doc[pn-1].rect.width
                for side,b,t,ss in ordered_rows(all_lines[pn],width):
                    if pn==hp and (side<int(hb[0]>width*.45) or side==int(hb[0]>width*.45) and b[1]<hb[3]-1):continue
                    m=LABEL.match(t)
                    if m and b[1]>65 and b[3]<doc[pn-1].rect.height*.94 and any(re.fullmatch(layout[3],s["font"]) and near(s,8) for s in ss):labels.append(int(m.group(1)))
            audit["ObservedNumberedLabels"]=labels
            if labels!=audit.get("SourceLabels",[]):
                refs=[];audit["Status"]="incomplete_or_ambiguous_label_inventory"
        result["Articles"].append({"Title":title,"PFrom":pages[0],"PTo":pages[-1],"Authors":authors,"ArticleReferences":refs})
        audits.append(audit);bounds.append(bound);pagesets.append(pages)
    result["TotalArticlesExtracted"]=len(result["Articles"])
    evidence,per_page=v192.profile_evidence(doc,[p for pages in pagesets for p in pages],profile)
    supported=v192.passes(evidence) and any(a["ArticleReferences"] for a in result["Articles"])
    if not supported:return zero(data,pdf,baseline,"Body or bibliography layout not evidenced")
    digest=v19.sha256_file(pdf);blocks=[]
    totals=collections.Counter(DetectedMarkers=0,MappedCandidateMarkers=0,NeedsReviewMarkers=0,MappedCandidateMentions=0)
    for i,(article,pages,audit,bound) in enumerate(zip(result["Articles"],pagesets,audits,bounds)):
        mapping=v191.ordinary_labels(article);markers=[];skipped=[]
        for n in pages:
            if not mapping or not bound or n>bound[0]:
                skipped.append({"PdfPage":n,"Reason":"no_verified_local_bibliography_or_after_reference_heading"});continue
            for m in v192.new_superscript_page(doc[n-1],article,i,mapping,digest,profile):
                if n==bound[0]:
                    box=m["BBox"]; h=bound[1];mid=doc[n-1].rect.width*.45
                    side=int(box[0]>mid);hside=int(h[0]>mid)
                    if side>hside or side==hside and box[1]>=h[1]:continue
                markers.append(m)
        markers=sorted({m["MarkerId"]:m for m in markers}.values(),key=lambda m:(m["PdfPage"],m["BBox"][1],m["BBox"][0],m["MarkerId"]))
        mapped=[m for m in markers if m["ReviewStatus"]=="mapped_candidate"]
        counts=collections.Counter(str(t["ReferenceNumber"]) for m in mapped for t in m["ReferenceTargets"])
        totals.update(DetectedMarkers=len(markers),MappedCandidateMarkers=len(mapped),NeedsReviewMarkers=len(markers)-len(mapped),MappedCandidateMentions=sum(counts.values()))
        blocks.append({"ArticleIndex":i,"Title":article["Title"],"Status":"pilot_candidates_only" if mapping else "no_verified_local_bibliography","ReadingPages":pages,"SkippedPages":skipped,"SourceLabelMap":[{"SourceReferenceLabel":label,"ReferenceIndex":j,"ReferenceNumber":article["ArticleReferences"][j]["ref_no"]} for label,indices in mapping.items() for j in indices],"Markers":markers,"MappedCandidateMentionsByReference":dict(counts),"MappedCandidateMentionsBySourceLabel":dict(counts)})
    result["InTextCitationAnalysis"]={"Version":VERSION,"PdfSha256":digest,"BaselineGitBlob":v19.git_blob_hash(baseline),"BaselineMatchesTestedVersion":v19.git_blob_hash(baseline)==v19.BASELINE_BLOB,"PublicationSupportedForPilot":True,"Status":"unverified_candidates","LayoutProfile":layout[0],"LayoutEvidence":evidence,"ReferenceIndexConvention":"zero-based index in returned ArticleReferences array","Summary":dict(totals),"Articles":blocks,"BibliographyRepairAudit":[],"IntelligentSystemsMetadataAudit":{"Status":"unverified_layout_reconstruction","OriginalMagazine":data["Magazine"],"OriginalArticleCount":len(data["Articles"]),"Bibliographies":audits},"Limitations":["Source contents and typography establish candidate article starts; only contiguous pages with publication footers are used. Unmatched or interrupted articles may be missed.","Numbered bibliography reconstructed from two-column geometry; metadata fields and marker mappings remain candidates requiring review.","Only two Intelligent Systems typography families observed on development PDFs. No general layout or OCR support.","No changes to V18.1 or V19.3. No database writes. No claim of precision or recall."]}
    return result
def run(pdf,baseline):
    data,captured=v191.parse_baseline(pdf,baseline)
    with pymupdf.open(pdf) as doc:
        if identifies(doc):return adapt(data,pdf,baseline,doc)
    # Non-IS path identical to V19.3 except version. Preserve all fields.
    result=v193.analyze(data,pdf,baseline,captured)
    result["InTextCitationAnalysis"]["Version"]=VERSION
    return result
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path);p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    p.add_argument("--output",required=True,type=Path);p.add_argument("--annotated-pdf",type=Path)
    a=p.parse_args()
    paths=[x.resolve() for x in [a.output,a.annotated_pdf] if x]
    if len(set(paths))!=len(paths) or any(x.exists() for x in paths):p.error("Output paths must be distinct and new.")
    result=run(a.pdf,a.baseline)
    with a.output.open("x",encoding="utf8") as f:json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    if a.annotated_pdf:v19.write_highlight_pdf(a.pdf,a.annotated_pdf,result["InTextCitationAnalysis"])
    print(json.dumps(result["InTextCitationAnalysis"]["Summary"],indent=2))
if __name__=="__main__":main()
