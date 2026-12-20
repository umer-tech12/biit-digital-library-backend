"""Adapted V19.4 structural validator; explicit appendix label mapping."""
import collections,math,re
import pymupdf
BASELINE_BLOB="61b20a53b8171e807533ff2aeea761c39a8d38ca"
SUMMARY_KEYS=("DetectedMarkers","MappedCandidateMarkers","NeedsReviewMarkers","MappedCandidateMentions")
def need(ok,msg):
    if not ok: raise ValueError(msg)

def validate_output(data, info, version):
    """Structural checks, NOT truth checks. Returns metrics or raises."""
    a = data["InTextCitationAnalysis"]
    articles = data["Articles"]
    mag = data["Magazine"]
    need(a["Version"] == version and a["PdfSha256"].upper() == info["sha256"],
         "Wrong parser version or PDF hash in JSON")
    need(a["BaselineGitBlob"] == BASELINE_BLOB and a["BaselineMatchesTestedVersion"] is True,
         "Wrong V18.1 baseline blob")
    supported = a["PublicationSupportedForPilot"]
    need(type(supported) is bool, "Invalid support flag")
    expected_state = "unverified_candidates" if supported else "unsupported_layout_or_unverified_ownership"
    need(a["Status"] == expected_state, "Analysis status inconsistent with support flag")
    sections = a["Articles"]
    need([r["ArticleIndex"] for r in sections] == list(range(len(articles))),
         "Analysis article indices do not match returned articles")
    need(data["TotalArticlesExtracted"]==len(articles),"Total article count mismatch")
    page_total = info["pages"]
    owners = collections.Counter(n for s in sections for n in s["ReadingPages"])
    counts = collections.Counter({k: 0 for k in SUMMARY_KEYS})
    marker_ids = set()
    reasons = collections.Counter()
    article_states = collections.Counter()
    skipped = 0
    unresolved = 0
    with pymupdf.open(info["path"]) as doc:
        need(len(doc) == page_total, "PDF page count changed")
        for s, art in zip(sections, articles):
            need(s["Title"] == art["Title"], "Analysis title differs from article title")
            pages = s["ReadingPages"]
            need(len(set(pages)) == len(pages) and all(type(n) is int and 1 <= n <= page_total for n in pages),
                 "Invalid analysis reading pages")
            article_states[s["Status"]] += 1
            skipped += len(s["SkippedPages"])
            refs = art["ArticleReferences"]
            by_ref = collections.Counter()
            by_label = collections.Counter()
            for m in s["Markers"]:
                mid = m["MarkerId"]
                need(isinstance(mid, str) and mid and mid not in marker_ids, "Duplicate/invalid marker ID")
                marker_ids.add(mid)
                n = m["PdfPage"]
                need(type(n) is int and n in pages and owners[n] == 1, "Marker outside uniquely owned article page")
                bbox = m["BBox"]
                need(len(bbox) == 4 and all(type(x) in (int, float) and math.isfinite(x) for x in bbox),
                     "Invalid marker rectangle")
                rect = pymupdf.Rect(bbox)
                page = doc[n-1]
                need(not rect.is_empty and pymupdf.Rect(0, 0, page.cropbox.width, page.cropbox.height).contains(rect),
                     "Marker rectangle outside page")
                targets = m["ReferenceTargets"]
                need(isinstance(targets, list) and targets, "Marker without reference targets")
                state = m["ReviewStatus"]
                need(state in ("mapped_candidate", "needs_review"), "Unexpected marker status")
                counts["DetectedMarkers"] += 1
                if state == "mapped_candidate":
                    need(not m["ReviewReasons"], "Mapped marker unexpectedly carries review reasons")
                    counts["MappedCandidateMarkers"] += 1
                else:
                    need(bool(m["ReviewReasons"]), "Review marker lacks review reason")
                    counts["NeedsReviewMarkers"] += 1
                    reasons.update(m["ReviewReasons"])
                geom=m["PageGeometry"]
                need(geom["CoordinateSystem"]=="pymupdf-unrotated-page-points" and abs(geom["PageWidth"]-page.cropbox.width)<.01 and abs(geom["PageHeight"]-page.cropbox.height)<.01 and geom["Rotation"]==page.rotation,"Marker coordinate metadata mismatch")
                for t in targets:
                    need(isinstance(t["SourceReferenceLabel"],str) and re.fullmatch(r"A?[1-9][0-9]*",t["SourceReferenceLabel"]),"Invalid source label")
                    ri = t["ReferenceIndex"]
                    if ri is None:
                        unresolved += 1
                        need(state != "mapped_candidate", "Mapped marker has unresolved target")
                    else:
                        need(type(ri) is int and 0 <= ri < len(refs) and refs[ri]["ref_no"] == t["ReferenceNumber"],
                             "Reference index/number mismatch")
                    if ri is not None:
                        label=t["SourceReferenceLabel"]
                        need(any(x["SourceReferenceLabel"]==label and x["ReferenceIndex"]==ri and x["ReferenceNumber"]==t["ReferenceNumber"] for x in s["SourceLabelMap"]),"Target differs from local source-label map")
                    if state == "mapped_candidate":
                        counts["MappedCandidateMentions"] += 1
                        by_ref[str(t["ReferenceNumber"])] += 1
                        by_label[t.get("SourceReferenceLabel", str(t["ReferenceNumber"]))] += 1
            need(dict(by_ref) == s["MappedCandidateMentionsByReference"] and
                 dict(by_label) == s["MappedCandidateMentionsBySourceLabel"],
                 "Per-reference or per-label counts inconsistent")
    need(all(type(a["Summary"][k]) is int and counts[k] == a["Summary"][k] for k in SUMMARY_KEYS),
         "Document summary differs from actual marker records")
    need(supported or counts["DetectedMarkers"] == 0, "Unsupported layout emitted candidates")
    repairs = a["BibliographyRepairAudit"]
    for repair in repairs:
        i = repair["ArticleIndex"]
        need(type(i) is int and 0 <= i < len(articles) and
             repair["Status"] == "unverified_geometry_repair" and
             repair["AfterCount"] == len(articles[i]["ArticleReferences"]),
             "Malformed repair audit")
    # V19.6 supports a mixed issue while withholding unsafe local articles.
    # An audit can contain candidate bibliography rows even when the profile
    # evidence fails; no returned references or markers may then survive.
    mixed=a["LayoutProfile"]=="is_mixed_superscript"
    accepted=None
    if mixed:
        need(version in ("V19.6","V19.7") and supported,"Unexpected mixed layout")
        profiles=a["LayoutEvidence"]["ArticleProfiles"]
        need([r["ArticleIndex"] for r in profiles]==list(range(len(articles))),"Mixed article profile indices differ")
        need(all(type(r["AcceptedForPilot"]) is bool for r in profiles),"Invalid article acceptance")
        accepted=[r["AcceptedForPilot"] for r in profiles]
        need(any(accepted),"Mixed layout with no accepted articles")
        for section,article,profile in zip(sections,articles,profiles):
            ok=profile["AcceptedForPilot"]
            need(profile["LayoutProfile"]==section["LayoutProfile"] and section["Status"]==("pilot_candidates_only" if ok else "no_verified_local_bibliography"),"Mixed article status/profile mismatch")
            if not ok:
                need(not article["ArticleReferences"] and not section["Markers"] and not section["SourceLabelMap"],"Rejected local article emitted candidates")
            else:
                need(bool(article["ArticleReferences"]) and bool(section["SourceLabelMap"]),"Accepted local article missing bibliography")
    audit = a.get("IntelligentSystemsMetadataAudit", {})
    if mixed:need(audit.get("Status")=="unverified_layout_reconstruction","Missing mixed bibliography audit")
    if audit.get("Status") == "unverified_layout_reconstruction":
        biblios = audit["Bibliographies"]
        need(len(biblios) == len(articles), "IS bibliography audit count differs")
        for index,(b, art) in enumerate(zip(biblios, articles)):
            if mixed and not accepted[index]:
                need(not art["ArticleReferences"],"Rejected mixed article returned bibliography")
                continue
            if mixed:need(b["Status"]=="geometry_candidates","Accepted mixed article lacks candidate bibliography audit")
            if b["Status"] == "geometry_candidates":
                need(b["SourceLabels"] == b["ObservedNumberedLabels"],
                     "IS bibliography label inventories differ")
                labels=b["SourceLabels"]
                if labels and all(isinstance(n,str) and re.fullmatch(r"A[1-9][0-9]*",n) for n in labels):
                    need(labels==["A"+str(i+1) for i in range(len(labels))] and not b["UnparsedLabels"],"Invalid appendix inventory")
                    expected_numbers=list(range(1,len(labels)+1))
                    need([r["SourceReferenceLabel"] for r in b["RawEntries"]]==labels and [r["ReferenceNumber"] for r in b["RawEntries"]]==expected_numbers,"Appendix raw label/index mismatch")
                else:
                    need(all(type(n) is int and n>0 for n in labels),"Invalid decimal inventory")
                    expected_numbers=[n for n in labels if n not in b["UnparsedLabels"]]
                need([r["ref_no"] for r in art["ArticleReferences"]]==expected_numbers,
                     "IS bibliography indices differ from audited source labels")
            else:
                need(not art["ArticleReferences"], "Unverified IS bibliography emitted reference rows")
    # V19.7 adds a conditional boundary audit. Fallback results may omit it.
    validate_boundary_audit(a, articles, version, page_total)
    def valid_range(art):
        lo, hi = art.get("PFrom"), art.get("PTo")
        return type(lo) is int and type(hi) is int and 1 <= lo <= hi <= page_total
    metrics = dict(
        Publication=mag["Name"], Year=mag.get("Year"), Volume=mag.get("Volume"),
        Issue=mag.get("Issue"), LayoutProfile=a["LayoutProfile"], AnalysisStatus=a["Status"],
        SupportedForPilot=supported, Articles=len(articles),
        AuthorEntries=sum(len(x["Authors"]) for x in articles),
        References=sum(len(x["ArticleReferences"]) for x in articles),
        ArticlesWithoutAuthors=sum(not x["Authors"] for x in articles),
        ArticlesWithoutReferences=sum(not x["ArticleReferences"] for x in articles),
        InvalidArticleRanges=sum(not valid_range(x) for x in articles),
        RepairSections=len(repairs), RepairedReferenceRows=sum(len(x["ChangedReferenceNumbers"]) for x in repairs),
        UnresolvedTargetMentions=unresolved, SkippedPageEntries=skipped,
        MappedMarkerCoveragePct=round(100*counts["MappedCandidateMarkers"]/counts["DetectedMarkers"], 4)
        if counts["DetectedMarkers"] else None, **dict(counts),
    )
    return metrics, {"ReviewReasonCounts":dict(reasons), "ArticleStatusCounts":dict(article_states)}



def validate_boundary_audit(a, articles, version, page_total):
    entries=a.get("ArticleBoundaryRecoveryAudit")
    if entries is None:
        return
    need(version=="V19.7" and a["PublicationSupportedForPilot"] and a["LayoutProfile"]=="is_mixed_superscript","Unexpected boundary audit")
    need(isinstance(entries,list) and bool(entries),"Empty or invalid boundary audit")
    sections=a["Articles"]
    profiles=a["LayoutEvidence"]["ArticleProfiles"]
    # Confirm the repaired intervals are coherent, not ground-truth metadata.
    starts={}
    last_end=0
    for art,section,profile in zip(articles,sections,profiles):
        lo,hi=art["PFrom"],art["PTo"]
        need(type(lo) is int and type(hi) is int and last_end < lo <= hi <= page_total,"Invalid or overlapping recovered article intervals")
        need(all(lo<=p<=hi for p in section["ReadingPages"]),"Reading page outside recovered interval")
        starts[lo]=(art,section,profile)
        last_end=hi
    used=set()
    for item in entries:
        lo,cut=item["OriginalStartPdfPage"],item["RecoveredStartPdfPage"]
        need(type(lo) is int and type(cut) is int and lo<cut and lo in starts and cut in starts and lo not in used and cut not in used,"Invalid or duplicate boundary split")
        used.update((lo,cut))
        need(item["TitleFontVariant"]=="Montserrat-Bold" and item["LayoutProfile"]=="is_adelle_superscript" and item["Evidence"]=="unique_toc_title_ordered_byline_and_two_independent_decimal_bibliographies" and item["Status"]=="unverified_candidates","Malformed boundary recovery evidence")
        need(starts[lo][0]["PTo"]==cut-1,"Recovered intervals not adjacent")
        for art,section,profile in (starts[lo],starts[cut]):
            need(profile["AcceptedForPilot"] is True and profile["LayoutProfile"]==item["LayoutProfile"] and section["Status"]=="pilot_candidates_only" and bool(art["ArticleReferences"]),"Recovered owner lacks accepted local bibliography")
