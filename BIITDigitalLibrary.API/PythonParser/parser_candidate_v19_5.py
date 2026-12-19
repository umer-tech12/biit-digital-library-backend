"""V19.5 Intelligent Systems pilot: TOC-verified starts, appendix and table citations.

All records remain review candidates. Frozen versions are imported, never edited.
No PDF identity, fixture page number, or article title selects a layout.
"""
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
import parser_candidate_v19_4 as v194

VERSION = "V19.5"
SECTION = re.compile(r"^(?:FEATURE ARTICLE|THEME ARTICLE|DEPARTMENT|COLUMN):|^GUEST EDITORS[’'] INTRODUCTION$")
APPENDIX = re.compile(r"^A([1-9]\d{0,2})\.\s+")
clean, key, near, byfont = v194.clean, v194.key, v194.near, v194.byfont


def accent_key(value):
    return key("".join(c for c in unicodedata.normalize("NFKD", value) if not unicodedata.combining(c)))


def author_parts(value):
    return [clean(s).strip(" ,") for s in re.split(r"\s*,\s*|\s+and\s+|^and\s+",clean(value)) if clean(s).strip(" ,")]


def title_rows(lines, layout):
    # Every alphabetic title span must have the established title typography.
    # Allow a small embedded nonword glyph (e.g. broken degree symbol) only
    # with surrounding title spans; actual text is recovered against the TOC.
    titlefont = layout[1]
    rows=[]
    for b,t,ss in lines:
        if b[1]>=260:continue
        good=[s for s in ss if byfont(s,titlefont) and near(s,20)]
        extra=[s for s in ss if not (byfont(s,titlefont) and near(s,20))]
        if not good or any(len(s["text"].strip())>3 or any(c.isalnum() for c in s["text"]) for s in extra):continue
        rows.append((b,t,ss))
    return sorted(rows,key=lambda r:(r[0][1],r[0][0]))


def toc_match(toc_pages, title):
    """Unique consecutive TOC title lines, followed by the actual TOC byline.
    Preserve accents/degree from source TOC, not an invented symbol mapping."""
    wanted=key(title)
    if not wanted:return None
    matches=[]
    for lines in toc_pages:
        for i in range(len(lines)):
            parts=[]
            for j in range(i,min(i+10,len(lines))):
                parts.append(lines[j][1])
                candidate=clean(" ".join(parts))
                k=key(candidate)
                if not wanted.startswith(k):break
                if k!=wanted:continue
                authored=[]
                previous=lines[j][0]
                for bb,t,ss in lines[j+1:j+12]:
                    if not all(byfont(s,"AdelleSans-Light") for s in ss) or not 0<bb[1]-previous[1]<25:break
                    authored.append(t);previous=bb
                names=author_parts(" ".join(authored))
                if names and all(len(a.split())>=2 for a in names):
                    matches.append((candidate,names))
                break
    return matches[0] if len(matches)==1 else None


def start(lines,layout,toc_pages):
    sections=[t for b,t,ss in lines if b[1]<100 and SECTION.match(t)]
    rows=title_rows(lines,layout)
    if not sections or not rows:return None
    rawtitle=clean(" ".join(t for _,t,_ in rows))
    matched=toc_match(toc_pages,rawtitle)
    if not matched:return None
    title,names=matched
    end=max(b[3] for b,_,_ in rows)
    # Gather only byline typography; base-letter names in old embedded fonts
    # may lose an accent overlay. Verify full ordered byline, not membership
    # of individual names anywhere in the issue. TOC supplies exact spelling.
    byrows=collections.defaultdict(list)
    authorfont=layout[2]
    for b,t,ss in lines:
        if not end-1<=b[1]<min(end+390,560):continue
        for s in ss:
            if near(s,9) and (byfont(s,authorfont) or byfont(s,authorfont+"Itali") and s["text"].strip()==","):
                byrows[round(s["origin"][1])].append((s["bbox"][0],s["bbox"][2],s["text"]))
    actual=[]
    last_y=None
    for y,row in sorted(byrows.items()):
        if last_y is not None and y-last_y>55:break
        last_y=y
        pieces=[];previous=None
        for x,right,t in sorted(row):
            if previous is not None and x-previous>1 and not t.startswith((" ",",")):pieces.append(" ")
            pieces.append(t);previous=right
        actual.extend(author_parts("".join(pieces)))
    # Remove a leading conjunction after split at comma; verify as ordered list.
    actual=[re.sub(r"^and\s+","",a) for a in actual]
    expected=[re.sub(r"^and\s+","",a) for a in names]
    if [accent_key(a) for a in actual]!=[accent_key(a) for a in expected]:return None
    # Preserve V19.4 spelling on normal clean input; TOC canonical title is
    # selected only when visibly corroborated symbols were lost/rejected.
    title = title if any(ord(c)<32 for c in rawtitle) else rawtitle
    return title,expected


def appendix_bibliography(doc,all_lines,pages,layout,base):
    """Single verified appendix (A1..An); never coerce A-label to decimal."""
    headings=[]
    for n in pages:
        ls=all_lines[n]
        for b,t,ss in ls:
            if t=="APPENDIX: RELATED" and all(byfont(s,layout[1]) and near(s,12) for s in ss):
                continuation=[bb for bb,tt,sp in ls if tt=="ARTICLES" and abs(bb[0]-b[0])<3 and 0<bb[1]-b[1]<20 and all(byfont(s,layout[1]) and near(s,12) for s in sp)]
                if len(continuation)==1:
                    h=pymupdf.Rect(b)|pymupdf.Rect(continuation[0]);headings.append((n,tuple(h)))
    if len(headings)!=1:return [],{"Status":"unverified_appendix_heading"},None,{}
    hn,hbox=headings[0];hside=int(hbox[0]>doc[hn-1].rect.width*.45)
    font=re.compile(layout[3]);records=[];observed=[];last=None;lastside=None;ended=False
    for n in pages:
        if n<hn:continue
        if ended:break
        page=doc[n-1]
        for side,b,t,ss in v194.ordered_rows(all_lines[n],page.rect.width):
            if n==hn and (side<hside or side==hside and b[1]<hbox[3]-1):continue
            if b[1]<65 or b[3]>page.rect.height*.94:continue
            m=APPENDIX.match(t)
            if m and any(font.fullmatch(s["font"]) and near(s,8) for s in ss):observed.append("A"+m.group(1))
            if records and any(byfont(s,layout[4]) and near(s,8) for s in ss):ended=True;break
            if not all(font.fullmatch(s["font"]) and near(s,8) for s in ss) or b[2]-b[0]>page.rect.width*.48:continue
            if m:records.append(["A"+m.group(1),m.string[m.end():]])
            elif records and last is not None and ((n,side)!=lastside or b[1]-last<=25):records[-1][1]+=" "+t
            else:continue
            last=b[1];lastside=(n,side)
    labels=[x[0] for x in records]
    audit={"Status":"geometry_candidates","HeadingPdfPage":hn,"SourceLabels":labels,"ObservedNumberedLabels":observed,
           "RawEntries":[{"SourceReferenceLabel":l,"ReferenceNumber":i+1,"RawReference":clean(t)} for i,(l,t) in enumerate(records)]}
    if not labels or labels!=observed or labels!=["A"+str(i+1) for i in range(len(labels))]:
        audit["Status"]="incomplete_or_ambiguous_appendix_labels";return [],audit,(hn,hbox),{}
    refs=[];mapping={}
    for i,(label,t) in enumerate(records):
        ref=base.parse_single_reference(i+1,clean(t))
        if not ref:
            audit["Status"]="unparsed_appendix_label";audit["UnparsedLabels"]=[label];return [],audit,(hn,hbox),{}
        mapping[label]=[len(refs)];refs.append(ref)
    audit["UnparsedLabels"]=[]
    return refs,audit,(hn,hbox),mapping


def decimal_bibliography(doc,all_lines,pages,layout,base):
    refs,audit,bound=v194.bibliography(doc,all_lines,pages,layout,base)
    source_lines=all_lines
    # Only repair a demonstrated gap in an otherwise bounded bibliography,
    # with exact alternative punctuation and surrounding sequential labels.
    # The source text remains unaltered; only a local line copy is normalized.
    repairs=[]
    if bound and audit.get("Status")=="noncontiguous_or_duplicate_labels" and layout[0]=="is_adelle_superscript":
        hp,hb=bound;sequence=[]
        for pn in pages:
            if pn<hp:continue
            width=doc[pn-1].rect.width
            for side,b,t,ss in v194.ordered_rows(all_lines[pn],width):
                if pn==hp and (side<int(hb[0]>width*.45) or side==int(hb[0]>width*.45) and b[1]<hb[3]-1):continue
                if b[1]<65 or b[3]>doc[pn-1].rect.height*.94:continue
                if not all(re.fullmatch(layout[3],x["font"]) and near(x,8) for x in ss):continue
                if b[2]-b[0]>width*.48:continue
                m=v194.LABEL.match(t)
                if m:sequence.append((int(m.group(1)),pn,side,b,t,None));continue
                alt=re.match(r"^(?:\[([1-9]\d{0,2})\.\s+|([1-9]\d{0,2})\t\s*)(?=[A-Z]\.\s)",t)
                if alt:
                    n=int(alt.group(1) or alt.group(2));sequence.append((n,pn,side,b,t,str(n)+". "+t[alt.end():]))
        ids=[x[0] for x in sequence]
        ordinary=[x[0] for x in sequence if x[-1] is None]
        if ids==list(range(1,len(ids)+1)) and ordinary==audit.get("SourceLabels") and all(
            x[-1] is None or 0<i<len(sequence)-1 and sequence[i-1][-1] is None and sequence[i+1][-1] is None and
            any(y[1]==x[1] and y[2]==x[2] and abs(y[3][0]-x[3][0])<=15 for y in (sequence[i-1],sequence[i+1]))
            for i,x in enumerate(sequence)):
            replacements={(x[1],x[3],x[4]):x[-1] for x in sequence if x[-1] is not None}
            source_lines=dict(all_lines)
            for pn in pages:
                source_lines[pn]=[(b,replacements.get((pn,b,t),t),ss) for b,t,ss in all_lines[pn]]
            repaired,ra,rb=v194.bibliography(doc,source_lines,pages,layout,base)
            if ra.get("Status")=="geometry_candidates" and ra.get("SourceLabels")==ids and not ra.get("UnparsedLabels") and len(repaired)==len(ids):
                refs,audit,bound=repaired,ra,rb
                repairs=[{"PdfPage":x[1],"SourceReferenceLabel":x[0],"RawLabel":x[4].split("\t")[0],"Reason":"source punctuation anomaly corroborated by consecutive local label inventory and geometry"} for x in sequence if x[-1] is not None]
            else:source_lines=all_lines
    if bound:
        hp,hb=bound;labels=[]
        for pn in pages:
            if pn<hp:continue
            width=doc[pn-1].rect.width
            for side,b,t,ss in v194.ordered_rows(source_lines[pn],width):
                if pn==hp and (side<int(hb[0]>width*.45) or side==int(hb[0]>width*.45) and b[1]<hb[3]-1):continue
                m=v194.LABEL.match(t)
                if m and b[1]>65 and b[3]<doc[pn-1].rect.height*.94 and any(re.fullmatch(layout[3],s["font"]) and near(s,8) for s in ss):labels.append(int(m.group(1)))
        audit["ObservedNumberedLabels"]=labels
        if labels!=audit.get("SourceLabels",[]) or audit.get("UnparsedLabels"):
            refs=[];audit["Status"]="incomplete_or_ambiguous_label_inventory"
    if repairs:audit["LabelPunctuationRepairs"]=repairs
    return refs,audit,bound,v191.ordinary_labels({"ArticleReferences":refs})


def table_markers(page,article,index,mapping,digest,profile):
    """Conservative grid + textual method-column context, separate from prose.
    Require smaller body size, superscript and different color, adjacent
    textual method label, a verified grid and a unique method-column cell.
    No globally widened prose threshold and no numeric result cells."""
    _,font,_,_,_,_=profile
    seeds=[]
    for ss in v19.page_lines(page):
        for i,s in enumerate(ss):
            if not s["flags"]&1 or not font.fullmatch(s["font"]):continue
            if i==0 or ss[i-1]["flags"]&1:continue
            j=i
            while j<len(ss) and ss[j]["flags"]&1:j+=1
            group=[x for x in ss[i:j] if x["text"].strip()]
            if not group:continue
            raw="".join(x["text"] for x in group).strip();labels=v191.security_labels(raw)
            if not labels or any(not l.isdigit() for l in labels):continue
            left=ss[i-1]
            if not font.fullmatch(left["font"]) or not 7.7<=left["size"]<=8.3 or not re.search(r"[A-Za-z]{2}",left["text"]):continue
            if not all(font.fullmatch(x["font"]) and .60<=x["size"]/left["size"]<=.83 and x["color"]!=left["color"] for x in group):continue
            if abs(group[0]["bbox"][0]-left["bbox"][2])>2:continue
            if any(x["text"].strip() for x in ss[j:]):continue
            rect=pymupdf.Rect(group[0]["bbox"])
            for x in group[1:]:rect|=pymupdf.Rect(x["bbox"])
            full=rect|pymupdf.Rect(left["bbox"])
            seeds.append((raw,labels,rect,full))
    if not seeds:return
    tables=page.find_tables().tables
    # Extract grid evidence within the lifetime of the original page.
    cells=[]
    for table in tables:
        columns=[i for i,t in enumerate(table.header.names) if clean(t or "").casefold()=="method"]
        if len(columns)!=1 or table.row_count<3 or table.col_count<3:continue
        col=columns[0]
        for row in table.rows[1:]:
            if col<len(row.cells) and row.cells[col]:cells.append(pymupdf.Rect(row.cells[col]))
    for raw,labels,rect,full in seeds:
        if sum(cell.contains(full) for cell in cells)!=1:continue
        m=v191.make_marker(page,article,index,mapping,raw,"table_numeric_superscript",labels,rect,digest,[])
        if m:m["Context"]="table";yield m


def before_heading(m,page,bound):
    if not bound or page.number+1>bound[0]:return False
    if page.number+1<bound[0]:return True
    b=m["BBox"];h=bound[1];mid=page.rect.width*.45
    side=int(b[0]>mid);hside=int(h[0]>mid)
    return side<hside or side==hside and b[1]<h[1]


def zero(data,pdf,baseline,reason):
    z=v194.zero(data,pdf,baseline,reason);z["InTextCitationAnalysis"]["Version"]=VERSION
    return z


def adapt(data,pdf,baseline,doc):
    base=v19.load_baseline(baseline)
    toc_pages=[v193.page_lines(doc[i]) for i in range(2,4)]
    all_lines={n:v193.page_lines(doc[n-1]) for n in range(5,len(doc)+1)}
    candidates=[]
    for layout in v194.LAYOUTS:
        starts=[]
        for n,ls in all_lines.items():
            if v194.footer(ls,doc[n-1].rect.height):
                a=start(ls,layout,toc_pages)
                if a:starts.append((n,*a))
        if starts:candidates.append((layout,starts))
    if len(candidates)!=1:return zero(data,pdf,baseline,"No unique TOC-matched title/byline layout")
    layout,starts=candidates[0]
    if len(starts)<2:return zero(data,pdf,baseline,"Insufficient article starts")
    profile=(layout[0],re.compile(layout[3]),(8.7,9.2),re.compile(layout[3]),(7.7,8.3),"decimal")
    result=dict(data,Magazine=dict(data["Magazine"],Name=v194.PUBLICATION),Articles=[])
    audits=[];bounds=[];pagesets=[];mappings=[]
    for i,(n,title,authors) in enumerate(starts):
        stop=starts[i+1][0] if i+1<len(starts) else len(doc)+1;pages=[]
        for pn in range(n,stop):
            ls=all_lines[pn]
            if not v194.footer(ls,doc[pn-1].rect.height) or any(t=="RETRACTION" and b[1]<100 for b,t,s in ls):break
            if pn!=n and title_rows(ls,layout):break
            pages.append(pn)
        if not pages:continue
        appendix=any(t=="APPENDIX: RELATED" for pn in pages for _,t,_ in all_lines[pn])
        decimal=any(t=="REFERENCES" for pn in pages for _,t,_ in all_lines[pn])
        if appendix and decimal:
            refs,audit,bound,mapping=[],{"Status":"mixed_sections_need_review"},None,{}
        elif appendix:
            refs,audit,bound,mapping=appendix_bibliography(doc,all_lines,pages,layout,base)
        else:
            refs,audit,bound,mapping=decimal_bibliography(doc,all_lines,pages,layout,base)
        result["Articles"].append({"Title":title,"PFrom":pages[0],"PTo":pages[-1],"Authors":authors,"ArticleReferences":refs})
        audits.append(audit);bounds.append(bound);pagesets.append(pages);mappings.append(mapping)
    result["TotalArticlesExtracted"]=len(result["Articles"])
    evidence,_=v192.profile_evidence(doc,[p for pages in pagesets for p in pages],profile)
    if not (v192.passes(evidence) and any(a["ArticleReferences"] for a in result["Articles"])):
        return zero(data,pdf,baseline,"Body or bibliography layout not evidenced")
    digest=v19.sha256_file(pdf);blocks=[]
    totals=collections.Counter(DetectedMarkers=0,MappedCandidateMarkers=0,NeedsReviewMarkers=0,MappedCandidateMentions=0)
    for i,(article,pages,audit,bound,mapping) in enumerate(zip(result["Articles"],pagesets,audits,bounds,mappings)):
        markers=[];skipped=[]
        for n in pages:
            if not mapping or not bound or n>bound[0]:
                skipped.append({"PdfPage":n,"Reason":"no_verified_local_bibliography_or_after_reference_heading"});continue
            page=doc[n-1]
            for m in v192.new_superscript_page(page,article,i,mapping,digest,profile):
                if not before_heading(m,page,bound):continue
                # Only audited appendix labels can remove the old generic
                # appendix warning. Preserve all math/ambiguity review reasons.
                if m["Style"]=="appendix_superscript" and all(t["SourceReferenceLabel"].startswith("A") and t["ReferenceIndex"] is not None for t in m["ReferenceTargets"]):
                    m["ReviewReasons"]=[r for r in m["ReviewReasons"] if r!="appendix_source_label_not_audited"]
                    m["ReviewStatus"]="needs_review" if m["ReviewReasons"] else "mapped_candidate"
                markers.append(m)
            for m in table_markers(page,article,i,mapping,digest,profile):
                if before_heading(m,page,bound):markers.append(m)
        markers=sorted({m["MarkerId"]:m for m in markers}.values(),key=lambda m:(m["PdfPage"],m["BBox"][1],m["BBox"][0],m["MarkerId"]))
        mapped=[m for m in markers if m["ReviewStatus"]=="mapped_candidate"]
        counts=collections.Counter(str(t["ReferenceNumber"]) for m in mapped for t in m["ReferenceTargets"])
        source_counts=collections.Counter(t["SourceReferenceLabel"] for m in mapped for t in m["ReferenceTargets"])
        totals.update(DetectedMarkers=len(markers),MappedCandidateMarkers=len(mapped),NeedsReviewMarkers=len(markers)-len(mapped),MappedCandidateMentions=sum(counts.values()))
        blocks.append({"ArticleIndex":i,"Title":article["Title"],"Status":"pilot_candidates_only" if mapping else "no_verified_local_bibliography","ReadingPages":pages,"SkippedPages":skipped,
                       "SourceLabelMap":[{"SourceReferenceLabel":label,"ReferenceIndex":j,"ReferenceNumber":article["ArticleReferences"][j]["ref_no"]} for label,indices in mapping.items() for j in indices],"Markers":markers,"MappedCandidateMentionsByReference":dict(counts),"MappedCandidateMentionsBySourceLabel":dict(source_counts)})
    result["InTextCitationAnalysis"]={"Version":VERSION,"PdfSha256":digest,"BaselineGitBlob":v19.git_blob_hash(baseline),"BaselineMatchesTestedVersion":v19.git_blob_hash(baseline)==v19.BASELINE_BLOB,
        "PublicationSupportedForPilot":True,"Status":"unverified_candidates","LayoutProfile":layout[0],"LayoutEvidence":evidence,"ReferenceIndexConvention":"zero-based index in returned ArticleReferences array",
        "Summary":dict(totals),"Articles":blocks,"BibliographyRepairAudit":[],"IntelligentSystemsMetadataAudit":{"Status":"unverified_layout_reconstruction","OriginalMagazine":data["Magazine"],"OriginalArticleCount":len(data["Articles"]),"Bibliographies":audits},
        "Limitations":["TOC-constrained article starts and typography remain layout-specific and may miss unsupported variants.",
                       "Single appendix namespace only; mixed decimal and appendix sections withheld for review.",
                       "Table detector limited to smaller superscripts in verified grid method-column cells; other tables may be missed.",
                       "All markers, metadata and source-label mappings are candidates, not verified citations. No database writes."]}
    return result


def run(pdf,baseline):
    data,captured=v191.parse_baseline(pdf,baseline)
    with pymupdf.open(pdf) as doc:
        if v194.identifies(doc):return adapt(data,pdf,baseline,doc)
    r=v193.analyze(data,pdf,baseline,captured)
    r["InTextCitationAnalysis"]["Version"]=VERSION
    return r


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path);p.add_argument("--baseline",type=Path,default=Path(__file__).with_name("parser_candidate_v18_1.py"))
    p.add_argument("--output",required=True,type=Path);p.add_argument("--annotated-pdf",type=Path)
    a=p.parse_args();paths=[x.resolve() for x in [a.output,a.annotated_pdf] if x]
    if len(set(paths))!=len(paths) or any(x.exists() for x in paths):p.error("Output paths must be distinct and new.")
    r=run(a.pdf,a.baseline)
    with a.output.open("x",encoding="utf8") as f:json.dump(r,f,ensure_ascii=False,indent=2,allow_nan=False)
    if a.annotated_pdf:v19.write_highlight_pdf(a.pdf,a.annotated_pdf,r["InTextCitationAnalysis"])
    print(json.dumps(r["InTextCitationAnalysis"]["Summary"],indent=2))


if __name__=="__main__":main()
