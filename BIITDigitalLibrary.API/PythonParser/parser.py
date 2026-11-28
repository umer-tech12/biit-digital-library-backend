import sys
import os
import re
import json
import argparse
import unicodedata
from operator import itemgetter
import pymupdf


def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r'[\ufffe\u00ad]\s*\n\s*', '', text)
    text = text.replace('\ufffe', '').replace('\u00ad', '')
    text = re.sub(r'([a-zA-Z]{2,})-\s*\n\s*([a-z]{2,})', r'\1\2', text)
    return text


def clean_inline(text: str) -> str:
    text = normalize_text(text)
    text = re.sub(r'([a-zA-Z]{2,})-\s+([a-z]{2,})', r'\1\2', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def get_sorted_page_blocks(page) -> list:
    raw_blocks = page.get_text("blocks")
    page_width = page.rect.width
    page_height = page.rect.height

    text_blocks = []
    for b in raw_blocks:
        if len(b) < 7:
            continue
        x0, y0, x1, y1, txt, block_no, block_type = b
        if block_type != 0:
            continue
        txt_clean = normalize_text(txt).strip()
        if not txt_clean:
            continue
        # Only skip thin running header/footer strips, never full multi-line text columns
        block_height = y1 - y0
        if block_height < 35 and (y0 < 32 or y1 > page_height - 28):
            continue
        text_blocks.append({
            "x0": x0,
            "y0": y0,
            "x1": x1,
            "y1": y1,
            "width": x1 - x0,
            "text": txt_clean,
        })

    top_banners = []
    columns = []
    for blk in text_blocks:
        if blk["y0"] < page_height * 0.45 and blk["width"] > page_width * 0.55:
            top_banners.append(blk)
        else:
            columns.append(blk)

    top_banners.sort(key=lambda b: (round(b["y0"], 1), round(b["x0"], 1)))

    def col_bucket(blk):
        mid_x = (blk["x0"] + blk["x1"]) / 2.0
        if page_width > 500:
            if blk["width"] < page_width * 0.34:
                if mid_x < page_width * 0.36:
                    return 0
                if mid_x < page_width * 0.68:
                    return 1
                return 2
            return 0 if blk["x0"] < page_width * 0.45 else 1
        return 0

    columns.sort(key=lambda b: (col_bucket(b), round(b["y0"], 1)))
    return top_banners + columns


def get_column_ordered_text(page) -> str:
    blocks = get_sorted_page_blocks(page)
    return "\n".join(b["text"] for b in blocks)


def smart_title_case(name: str) -> str:
    acronyms = {"IEEE", "ACM", "IEEE/ACM", "AI", "IT", "TV", "PC", "SIG", "IOT", "CS"}
    minor = {"on", "of", "the", "and", "in", "for", "to", "with", "a", "an", "by"}
    words = name.split()
    out = []
    for idx, w in enumerate(words):
        upper_w = w.upper()
        if upper_w in acronyms:
            out.append("IoT" if upper_w == "IOT" else upper_w)
        elif idx > 0 and w.lower() in minor:
            out.append(w.lower())
        else:
            out.append(w.capitalize())
    return " ".join(out)


KNOWN_PUBLICATIONS = [
    ("COMMUNICATIONS OF THE ACM", "Communications of the ACM", "ACM"),
    ("IEEE/ACM TRANSACTIONS ON NETWORKING", "IEEE/ACM Transactions on Networking", "IEEE/ACM"),
    ("IEEE TRANSACTIONS ON ARTIFICIAL INTELLIGENCE", "IEEE Transactions on Artificial Intelligence", "IEEE"),
    ("IEEE TRANSACTIONS ON SOFTWARE ENGINEERING", "IEEE Transactions on Software Engineering", "IEEE Computer Society"),
    ("IEEE TRANSACTIONS ON PATTERN ANALYSIS AND MACHINE INTELLIGENCE", "IEEE Transactions on Pattern Analysis and Machine Intelligence", "IEEE Computer Society"),
    ("IEEE TRANSACTIONS ON KNOWLEDGE AND DATA ENGINEERING", "IEEE Transactions on Knowledge and Data Engineering", "IEEE Computer Society"),
    ("IEEE TRANSACTIONS ON MOBILE COMPUTING", "IEEE Transactions on Mobile Computing", "IEEE Computer Society"),
    ("IEEE TRANSACTIONS ON PARALLEL AND DISTRIBUTED SYSTEMS", "IEEE Transactions on Parallel and Distributed Systems", "IEEE Computer Society"),
    ("IEEE TRANSACTIONS ON FUZZY SYSTEMS", "IEEE Transactions on Fuzzy Systems", "IEEE"),
    ("IEEE TRANSACTIONS ON PRIVACY", "IEEE Transactions on Privacy", "IEEE"),
    ("IEEE INTELLIGENT SYSTEMS", "IEEE Intelligent Systems", "IEEE Computer Society"),
    ("IEEE SECURITY & PRIVACY", "IEEE Security & Privacy", "IEEE Computer Society"),
    ("IEEE SECURITY AND PRIVACY", "IEEE Security & Privacy", "IEEE Computer Society"),
    ("IEEE INTERNET COMPUTING", "IEEE Internet Computing", "IEEE Computer Society"),
    ("IEEE PERVASIVE COMPUTING", "IEEE Pervasive Computing", "IEEE Computer Society"),
    ("IEEE MULTIMEDIA", "IEEE MultiMedia", "IEEE Computer Society"),
    ("IEEE SOFTWARE", "IEEE Software", "IEEE Computer Society"),
]


def extract_magazine_metadata(doc) -> dict:
    front_parts = []
    for idx, page in enumerate(doc):
        if idx >= 5:
            break
        front_parts.append(normalize_text(page.get_text("text")))
    front_text = "\n".join(front_parts)
    upper_front = re.sub(r'\s+', ' ', front_text.upper())

    mag_name = None
    publisher = None

    for key, canonical, pub in KNOWN_PUBLICATIONS:
        if key in upper_front:
            mag_name = canonical
            publisher = pub
            break

    if not mag_name:
        m = re.search(
            r'\b(IEEE(?:/ACM)?\s+(?:TRANSACTIONS\s+ON|JOURNAL\s+OF|LETTERS\s+ON)\s+[A-Z][A-Z0-9\s,&\-]{3,70})',
            upper_front,
        )
        if m:
            raw = m.group(1)
            raw = re.split(
                r'\b(?:VOL|VOLUME|NO|NUMBER|ISSUE|ISSN|DIGITAL\s+OBJECT|DOI|IS\s+PUBLISHED|THIS\s+FULLY|JANUARY|FEBRUARY|MARCH|APRIL|MAY|JUNE|JULY|AUGUST|SEPTEMBER|OCTOBER|NOVEMBER|DECEMBER)\b',
                raw,
            )[0].strip(" ,.-")
            words = raw.split()
            half = len(words) // 2
            if half >= 2 and words[:half] == words[half:2 * half]:
                words = words[:half]
            mag_name = smart_title_case(" ".join(words))
            publisher = "ACM" if ("ACM" in mag_name.upper() and "IEEE" not in mag_name.upper()) else "IEEE"
        elif "IEEE COMPUTER SOCIETY" in upper_front:
            mag_name = "IEEE Computer"
            publisher = "IEEE Computer Society"
        else:
            mag_name = "IEEE/ACM Publication"
            publisher = "IEEE"

    vol_match = re.search(r'Vol(?:ume)?\.?\s*(\d+)', front_text, re.IGNORECASE)
    num_match = re.search(r'(?:No\.|Number|Issue)\s*(\d+)', front_text, re.IGNORECASE)

    # Prefer Month + Year (e.g. JUNE 2025) so page numbers like 2016 are not mistaken for Year
    month_year_match = re.search(
        r'\b(?:JAN(?:UARY)?|FEB(?:RUARY)?|MAR(?:CH)?|APR(?:IL)?|MAY|JUN(?:E)?|JUL(?:Y)?|AUG(?:UST)?|SEP(?:TEMBER)?|OCT(?:OBER)?|NOV(?:EMBER)?|DEC(?:EMBER)?)\.?\s*,?\s*(20\d{2})\b',
        front_text,
        re.IGNORECASE,
    )
    year_match = month_year_match or re.search(r'\b(20\d{2})\b', front_text)

    editor_match = re.search(
        r'Editor(?:s|-in-Chief|\s+in\s+Chief)?[:\s\n]+([A-Z][a-zA-Z\.\-]+(?:\s+[A-Z]\.?)?\s+[A-Z][a-zA-Z\-]+)',
        front_text,
    )
    editor = editor_match.group(1).strip() if editor_match else "Editorial Board"
    if any(bad in editor.lower() for bad in ["board", "emeritus", "associate", "department"]):
        editor = "Editorial Board"

    return {
        "Name": mag_name,
        "Volume": int(vol_match.group(1)) if vol_match else None,
        "Issue": int(num_match.group(1)) if num_match else None,
        "Editor": editor,
        "Publisher": publisher,
        "Year": int(year_match.group(1)) if year_match else None,
    }


NON_AUTHOR_WORDS = {
    "abstract", "index terms", "manuscript", "received", "revised", "accepted",
    "digital object", "identifier", "university", "institute", "department",
    "school", "college", "laboratory", "center", "centre", "research",
    "technology", "engineering", "science", "sciences", "computer", "computing",
    "china", "usa", "uk", "canada", "germany", "france", "italy", "spain",
    "japan", "korea", "india", "singapore", "australia", "netherlands",
    "beijing", "shanghai", "wuhan", "tianjin", "boston", "cambridge", "new york",
    "california", "michigan", "pennsylvania", "vanderbilt", "stanford", "harvard",
    "microsoft", "google", "amazon", "meta", "ibm", "intel", "arm", "nvidia",
    "qualcomm", "ieee", "acm", "member", "fellow", "senior", "student", "life",
    "corresponding", "author", "grant", "foundation", "supported", "work",
    "feature article", "cover feature", "guest editors", "special issue",
    "editorial", "introduction", "related work", "methodology", "conclusion",
    "references", "acknowledgment", "acknowledgments", "doi", "http", "https",
}


def is_valid_person_name(name: str) -> bool:
    name = name.strip(" ,.;:()[]{}*†‡0123456789")
    if len(name) < 4 or len(name) > 45:
        return False
    low = name.lower()
    if any(bad in low for bad in NON_AUTHOR_WORDS):
        return False
    if any(ch.isdigit() for ch in name) or "@" in name or "/" in name:
        return False
    tokens = name.split()
    if len(tokens) < 2 or len(tokens) > 4:
        return False
    for tok in tokens:
        if not re.match(r"^[A-ZÀ-ÖØ-Þ][a-zA-ZÀ-ÖØ-öø-ÿ\.\-']*$", tok):
            return False
    return True


def parse_author_line(raw_line: str) -> list:
    line = clean_inline(raw_line)
    line = re.sub(r'^BY\s+', '', line, flags=re.IGNORECASE)
    if line.isupper():
        line = smart_title_case(line)

    line = re.sub(
        r',?\s*\b(Senior\s+|Student\s+|Life\s+|Associate\s+)?(Member|Fellow)\s*,?\s*IEEE\b',
        '',
        line,
        flags=re.IGNORECASE,
    )
    aff_split = re.split(
        r',\s*(?:University|Universita|Università|Universidade|The\s+University|Department|School|College|Institute|The\s+Institute|Microsoft|Google|Arm|Oak\s+Ridge|Nanyang|Tianjin|Huazhong|East\s+China|Vanderbilt|Northeastern)',
        line,
        maxsplit=1,
    )
    line = next(iter(aff_split), line)

    line = re.sub(r"[^\x00-\x7FÀ-ÖØ-öø-ÿ\.\-'\s,&]", ' ', line)
    line = re.sub(r'\s+and\s+', ', ', line, flags=re.IGNORECASE)
    line = re.sub(r'\s*&\s*', ', ', line)

    candidates = [c.strip(" ,.;:()[]0123456789") for c in line.split(',')]
    authors = []
    for cand in candidates:
        cand = re.sub(r'\s+', ' ', cand).strip()
        if is_valid_person_name(cand) and cand not in authors:
            authors.append(cand)
    return authors[:10]


def extract_title_and_authors(page, layout_mode: str) -> tuple:
    blocks = page.get_text("dict").get("blocks", [])
    page_height = page.rect.height
    spans = []
    get_x0 = itemgetter(0)
    get_y0 = itemgetter(1)

    for b in blocks:
        if "lines" not in b:
            continue
        for l in b["lines"]:
            bbox = l["bbox"]
            x0 = round(get_x0(bbox), 1)
            y0 = round(get_y0(bbox), 1)
            if y0 < 35 or y0 > page_height - 35:
                continue
            line_text_parts = []
            max_line_size = 0.0
            for s in l["spans"]:
                t = normalize_text(s["text"])
                if t.strip():
                    line_text_parts.append(t)
                    if s["size"] > max_line_size:
                        max_line_size = round(s["size"], 1)
            joined_line = clean_inline(" ".join(line_text_parts))
            if joined_line:
                spans.append({
                    "text": joined_line,
                    "size": max_line_size,
                    "x0": x0,
                    "y0": y0,
                })

    if not spans:
        return "Untitled Article", []

    # Ignore 1-3 char drop-caps (e.g. "I", "P") so they are never mistaken for the title font size
    title_region = [
        s for s in spans
        if s["y0"] < page_height * 0.65
        and 12.5 <= s["size"] <= 34.0
        and len(s["text"].strip()) >= 4
        and not re.match(
            r'^(Opinion|Practice|News|Research|Feature|Review|Department|Column)\b',
            s["text"],
            re.IGNORECASE,
        )
    ]
    if not title_region:
        title_region = [
            s for s in spans
            if s["y0"] < page_height * 0.55
            and s["size"] <= 36.0
            and len(s["text"].strip()) >= 4
        ]
    if not title_region:
        return "Untitled Article", []

    max_title_size = max(s["size"] for s in title_region)
    title_lines = [s for s in title_region if s["size"] >= max_title_size - 0.8]
    first_line = next(iter(title_lines))
    first_ty = first_line["y0"]
    title_lines = [s for s in title_lines if abs(s["y0"] - first_ty) <= 120]
    title_lines.sort(key=lambda s: s["y0"])
    title = clean_inline(" ".join(s["text"] for s in title_lines))
    title = re.sub(r'\s+:', ':', title)
    if len(title) < 6:
        title = "Untitled Article"

    title_top_y = min(s["y0"] for s in title_lines)
    title_bottom_y = max(s["y0"] for s in title_lines)
    authors = []
    below_lines = [
        s for s in spans
        if title_bottom_y < s["y0"] <= title_bottom_y + 95
        and not re.match(r'^(Abstract|Index Terms)\s*[—–\-:]', s["text"], re.IGNORECASE)
    ]
    below_lines.sort(key=lambda s: s["y0"])
    for s in below_lines:
        if re.search(r'\bAbstract\s*[—–\-:]', s["text"], re.IGNORECASE):
            break
        if len(s["text"]) > 160 and "University" not in s["text"] and "BY " not in s["text"].upper():
            break
        parsed = parse_author_line(s["text"])
        if parsed:
            authors.extend([a for a in parsed if a not in authors])
            if len(authors) >= 1 and not s["text"].rstrip().endswith((",", "and")):
                break
    if not authors:
        above_lines = [
            s for s in spans
            if title_top_y - 65 <= s["y0"] < title_top_y
        ]
        above_lines.sort(key=lambda s: s["y0"])
        for s in above_lines:
            txt = s["text"]
            txt_no_doi = re.sub(r'^.*?DOI:\s*10\.\d{4,9}/[^\s]+\s*', '', txt, flags=re.IGNORECASE).strip()
            if txt_no_doi:
                parsed = parse_author_line(txt_no_doi)
                if parsed:
                    authors.extend([a for a in parsed if a not in authors])
    return title, authors[:10]


BIO_OR_FOOTER_RE = re.compile(
    r'(?:received\s+the\s+(?:B\.S\.|B\.E\.|B\.A\.|M\.S\.|M\.E\.|Ph\.D\.)|'
    r'is\s+currently\s+(?:a|an|working\s+toward)|'
    r'is\s+(?:a|an)\s+(?:associate\s+|assistant\s+|distinguished\s+)?(?:professor|researcher|lecturer|engineer|director|fellow)|'
    r'©\s*20\d{2}\s+(?:IEEE|ACM|Copyright|The\s+Authors)|'
    r'Authorized\s+licensed\s+use\s+limited)',
    re.IGNORECASE,
)


def clean_reference_section_text(raw_ref_text: str) -> str:
    lines = raw_ref_text.split('\n')
    kept = []
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if BIO_OR_FOOTER_RE.search(s):
            break
        if re.match(r'^[A-Z]{2,}(?:\s+[A-Z.-]{2,}){1,3}\s+(?:is\s+|received\s+|earned\s+)', s):
            break
        kept.append(s)
    return "\n".join(kept)


def split_referred_authors(authors_str: str) -> list:
    s = clean_inline(authors_str).strip(" ,.;:")
    if not s or len(s) < 3:
        return []
    s = re.sub(r'^[“”"\'\[\]0-9.\s]+', '', s)
    if re.match(r'^[A-ZÀ-ÖØ-Þ][a-zA-ZÀ-ÖØ-öø-ÿ-]+,\s*[A-Z]\.', s):
        s = re.sub(r'\s+and\s+', ' ', s)
        pairs = re.findall(
            r'[A-ZÀ-ÖØ-Þ][a-zA-ZÀ-ÖØ-öø-ÿ-\']+,\s*(?:[A-Z]\.\s*)+(?:\s*et\s+al\.?)?',
            s,
        )
        if pairs:
            return [p.strip(" ,.") for p in pairs][:8]
    s = re.sub(r'\s+and\s+', ', ', s)
    parts = [p.strip(" ,.;:") for p in s.split(',') if len(p.strip(" ,.;:")) >= 3]
    valid = []
    for p in parts:
        if re.match(r'^[A-ZÀ-ÖØ-Þ]', p) and not re.search(
            r'\b(Proc\.|Conf\.|Symp\.|Trans\.|IEEE|ACM|Vol\.|pp\.|http|arXiv)\b',
            p,
        ):
            valid.append(p)
    return valid[:8]


def parse_single_reference(ref_no: int, raw_content: str):
    content = clean_inline(raw_content)
    if len(content) < 18:
        return None
    page_match = re.search(r'(?:pp?\.\s*|,\s*)(\d{1,5})\s*[—–\-]\s*(\d{1,5})\b', content)
    p_from = int(page_match.group(1)) if page_match else None
    p_to = int(page_match.group(2)) if page_match else None
    content_no_pages = re.sub(r'pp?\.\s*\d+\s*[—–\-]\s*\d+', '', content)
    content_no_pages = re.sub(r'10\.\d{4,9}/[^\s,;]+', '', content_no_pages)
    content_no_pages = re.sub(r'arXiv:\d+\.\d+', '', content_no_pages)
    years = re.findall(r'\b(19[5-9]\d|20[0-2]\d)\b', content_no_pages)
    year = int(years[-1]) if years else None
    referred_authors = []
    title = ""
    quote_match = re.search(r'[“"]([^“”"]+)[”"]', content)
    if quote_match:
        title = quote_match.group(1).strip(" ,.;:")
        authors_part = content[:quote_match.start()].strip(" ,.;:")
        referred_authors = split_referred_authors(authors_part)
    else:
        acm_split = re.match(
            r'^((?:[A-ZÀ-ÖØ-Þ][a-zA-ZÀ-ÖØ-öø-ÿ-\']+,\s*(?:[A-Z]\.\s*)+,?\s*(?:and\s+)?)+(?:\s*et\s+al\.?)?)\s+([A-Z][^.]{6,})\.',
            content,
        )
        if acm_split:
            referred_authors = split_referred_authors(acm_split.group(1))
            title = acm_split.group(2).strip(" ,.;:")
        else:
            m_fallback = re.match(r'^([^“"]{5,90}?)\.\s+([A-Z][^.]{6,})\.', content)
            if m_fallback:
                referred_authors = split_referred_authors(m_fallback.group(1))
                title = m_fallback.group(2).strip(" ,.;:")
            else:
                parts = [p.strip() for p in content.split('.') if len(p.strip()) > 3]
                title = next(iter(parts), content[:80])
    title = clean_inline(title).strip(" ,.;:")
    if len(title) < 4:
        return None
    if not referred_authors and year is None:
        return None
    return {
        "ref_no": ref_no,
        "ReferredAuthors": referred_authors,
        "Title": title,
        "Year": year,
        "PFrom": p_from,
        "PTo": p_to,
    }


def parse_references_block(ref_text: str) -> list:
    cleaned_block = clean_reference_section_text(ref_text)
    if not cleaned_block:
        return []
    references = []
    if re.search(r'(?:^|\n)\s*\[\d+\]\s+', cleaned_block):
        raw_items = re.split(r'(?:^|\n)\s*\[(\d+)\]\s+', cleaned_block)
    else:
        raw_items = re.split(r'(?:^|\n)\s*(\d{1,3})\.\s+(?=[A-Z“"])', cleaned_block)
    it = iter(raw_items)
    next(it, None)
    for num_str, body_str in zip(it, it):
        try:
            ref_no = int(num_str)
        except ValueError:
            continue
        parsed = parse_single_reference(ref_no, body_str)
        if parsed:
            references.append(parsed)
    return references


FRONT_MATTER_KEYWORDS = (
    "editorial board",
    "associate editors",
    "table of contents",
    "information for authors",
    "board of governors",
    "cs publications board",
    "coming next month",
    "subscribe to ieee",
)


def parse_magazine_pdf(pdf_path: str) -> dict:
    doc = pymupdf.open(pdf_path)
    total_pages = len(doc)
    sample_parts = []
    for idx, page in enumerate(doc):
        if idx >= 25:
            break
        sample_parts.append(normalize_text(page.get_text("text")))
    sample_text = "\n".join(sample_parts)
    is_transaction = bool(re.search(r'\bAbstract\s*[—–\-:]', sample_text, re.IGNORECASE))
    layout_mode = "transaction" if is_transaction else "magazine"
    magazine_meta = extract_magazine_metadata(doc)
    articles = []
    current_article = None
    in_references_mode = False
    ref_buffer = []

    def finalize_current_article(end_page_1based: int):
        nonlocal current_article, in_references_mode, ref_buffer
        if not current_article:
            return
        if ref_buffer:
            combined_ref_text = "\n".join(ref_buffer)
            current_article["ArticleReferences"] = parse_references_block(combined_ref_text)
        current_article["PTo"] = max(current_article["PFrom"], end_page_1based)
        if len(current_article["Title"]) >= 6 and (
            current_article["Authors"]
            or current_article["ArticleReferences"]
            or (current_article["PTo"] - current_article["PFrom"] >= 1)
        ):
            articles.append(current_article)
        current_article = None
        in_references_mode = False
        ref_buffer = []

    for page_num, page in enumerate(doc):
        col_text = get_column_ordered_text(page)
        low_text = col_text.lower()
        if page_num < 6 and any(k in low_text for k in FRONT_MATTER_KEYWORDS):
            continue
        if is_transaction:
            is_new_start = bool(re.search(r'\bAbstract\s*[—–\-:]', col_text, re.IGNORECASE))
        else:
            has_doi = bool(
                re.search(
                    r'(?:Digital Object Identifier|DOI:|10\.1109/MIS)\s*(?:10\.\d{4,9}/)?',
                    col_text,
                    re.IGNORECASE,
                )
            )
            has_ref_heading = bool(re.search(r'^\s*References\s*$', col_text, re.IGNORECASE | re.MULTILINE))
            is_new_start = has_doi and not has_ref_heading and page_num >= 3
        if is_new_start:
            if current_article:
                finalize_current_article(page_num)
            title, authors = extract_title_and_authors(page, layout_mode)
            if len(title) >= 6 and "call for papers" not in title.lower():
                current_article = {
                    "Title": title,
                    "PFrom": page_num + 1,
                    "PTo": page_num + 1,
                    "Authors": authors,
                    "ArticleReferences": [],
                }
                in_references_mode = False
                ref_buffer = []
        ref_heading_match = re.search(r'(?:^|\n)\s*REFERENCES\s*(?:\n|$)', col_text, re.IGNORECASE)
        if ref_heading_match and current_article:
            in_references_mode = True
            after_heading = col_text[ref_heading_match.end():]
            ref_buffer.append(after_heading)
            current_article["PTo"] = page_num + 1
        elif in_references_mode and current_article:
            has_more_refs = bool(re.search(r'(?:^|\n)\s*(?:\[\d+\]|\d{1,3}\.)\s+', col_text))
            if has_more_refs:
                ref_buffer.append(col_text)
                current_article["PTo"] = page_num + 1
            else:
                if BIO_OR_FOOTER_RE.search(col_text) and len(col_text) < 2500:
                    current_article["PTo"] = page_num + 1
                in_references_mode = False
    if current_article:
        finalize_current_article(total_pages)
    doc.close()
    return {
        "Magazine": magazine_meta,
        "TotalArticlesExtracted": len(articles),
        "Articles": articles,
    }


def main():
    ap = argparse.ArgumentParser(description="Parse academic magazine/journal PDF.")
    ap.add_argument("pdf_path", nargs="?", default=None, help="Path to input PDF")
    ap.add_argument("pos_output", nargs="?", default=None, help="Optional positional output JSON path")
    ap.add_argument("--output", dest="opt_output", default=None, help="Output JSON file path")
    parsed_args = ap.parse_args()
    target_pdf = parsed_args.pdf_path
    output_json = parsed_args.opt_output or parsed_args.pos_output
    if not target_pdf:
        sample_dir = r"D:\FYP\Sorted_Same_Layout"
        if os.path.exists(sample_dir):
            pdfs = [f for f in os.listdir(sample_dir) if f.lower().endswith(".pdf")]
            if pdfs:
                target_pdf = os.path.join(sample_dir, next(iter(pdfs)))
    if not target_pdf or not os.path.exists(target_pdf):
        print(json.dumps({"error": f"PDF file not found: {target_pdf}"}))
        sys.exit(1)
    result = parse_magazine_pdf(target_pdf)
    if not output_json:
        output_json = os.path.join(os.path.dirname(os.path.abspath(__file__)), "parsed_output.json")
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print("=" * 50)
    print(f"Successfully Parsed : {os.path.basename(target_pdf)}")
    print(f"Magazine Name       : {result['Magazine']['Name']}")
    print(f"Year & Volume       : {result['Magazine']['Year']} | Vol: {result['Magazine']['Volume']} | Issue: {result['Magazine']['Issue']}")
    print(f"Articles Extracted  : {result['TotalArticlesExtracted']}")
    total_refs = sum(len(a["ArticleReferences"]) for a in result["Articles"])
    print(f"Total Refs Extracted: {total_refs}")
    print(f"JSON File Saved at  : {output_json}")
    print("=" * 50)


if __name__ == "__main__":
    main()