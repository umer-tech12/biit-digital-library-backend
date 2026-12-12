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


def get_sorted_page_blocks(page, transaction=False) -> list:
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
        if transaction:
            return 0 if blk["x0"] < page_width * 0.45 else 1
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

    if not transaction and re.search(r'(?m)^References\s*$', "\n".join(b["text"] for b in text_blocks), re.I):
        narrow = [b for b in columns if 60 < b["width"] < page_width * .23]
        anchors = []
        for x in sorted(b["x0"] for b in narrow):
            if not anchors or x - anchors[-1] > 25:
                anchors.append(x)
        if len(anchors) == 4 and all(90 < b-a < 160 for a,b in zip(anchors, anchors[1:])):
            columns.sort(key=lambda b: (min(range(4), key=lambda i: abs(b["x0"]-anchors[i])), b["y0"]))
            return top_banners + columns
    columns.sort(key=lambda b: (col_bucket(b), round(b["y0"], 1)))
    return top_banners + columns


def get_column_ordered_text(page, transaction=False) -> str:
    blocks = get_sorted_page_blocks(page, transaction)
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

    circulation = re.search(r"Circulation:\s*([^\n(]+?)\s*\(ISSN\s+[\dXx-]+\)\s+is published monthly by the IEEE Computer\s+Society", front_text, re.I)
    if circulation:
        name = circulation.group(1).strip()
        mag_name = "IEEE Computer" if name.casefold() == "computer" else name
        publisher = "IEEE Computer Society"

    if not mag_name:
        notice_text = " ".join(normalize_text(doc[i].get_text("text")) for i in range(min(8, len(doc))))
        notice_text = re.sub(r"\s+", " ", notice_text)
        notice = re.search(r"Circulation:\s*Computer Graphics and Applications\s*\(ISSN\s+0272-\s*1716\)\s+is published bimonthly by the IEEE Computer Society", notice_text, re.I)
        spectrum = re.search(r"IEEE SPECTRUM\s*\(ISSN\s+0018-9235\)\s*is published monthly by The Institute of Electrical and Electronics Engineers", notice_text, re.I)
        if notice:
            mag_name, publisher = "IEEE Computer Graphics and Applications", "IEEE Computer Society"
        elif spectrum:
            mag_name, publisher = "IEEE Spectrum", "IEEE"

    for key, canonical, pub in KNOWN_PUBLICATIONS:
        if mag_name:
            break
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

    if mag_name == "IEEE Security & Privacy":
        for i in range(min(8, len(doc))):
            raw = doc[i].get_text("text")

            match = re.search(
                r"(?im)^EDITOR[ \t]+IN[ \t]+CHIEF"
                r"[ \t]*\n[ \t]*([^|\n]+)\|",
                raw
            )

            if match:
                editor = clean_inline(match.group(1))
                break

    if mag_name == "IEEE Spectrum":
        for i in range(min(8, len(doc))):
            match = re.search(r"(?m)^EDITOR IN CHIEF[ \t]+([^,\n]+),[ \t]*[^\s]+@ieee\.org", doc[i].get_text("text"))
            if match:
                editor = match.group(1).strip()
                break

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


def extract_structured_byline(page, layout_mode, title_top_y, title_bottom_y):
    """Use typography and geometry before falling back to legacy heuristics."""
    rows = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                rows.append(span)
    def names(raw):
        raw = re.sub(r"\b(?:Senior |Student |Life )?(?:Member|Fellow),?\s*IEEE\b", "", raw, flags=re.I)
        raw = re.sub(r"\b(?:by|and)\b|&", ",", raw, flags=re.I)
        out = []
        for part in raw.split(","):
            part = " ".join(part.split()).strip(" ,;")
            if part.isupper():
                part = part.title()
            words = part.split()
            if 2 <= len(words) <= 6 and all(w.strip("().-'’").replace("-", "").replace("'", "").replace("’", "").replace(".", "").isalpha() for w in words) and all(w[0].isupper() or w[0] == '(' or w in ('de','van','von','da') for w in words):
                if part not in out: out.append(part)
        return out
    if layout_mode != "magazine":
        region = [s for s in rows if title_bottom_y < s['bbox'][1] < title_bottom_y + 100 and 'Times-Roman' in s['font'] and 10.5 <= s['size'] <= 12]
        region.sort(key=lambda s:(round(s['bbox'][1]/3),s['bbox'][0]))
        return names(' '.join(s['text'] for s in region))
    by = [s for s in rows if re.match(r'^BY\s+', s['text'], re.I) and 'Bold' in s['font'] and title_top_y-100 < s['bbox'][1] < title_bottom_y+120]
    if by:
        first = by[0]
        region = [s for s in rows if s['font']==first['font'] and abs(s['size']-first['size'])<0.2 and first['bbox'][1]<=s['bbox'][1]<=first['bbox'][1]+30 and abs(s['bbox'][0]-first['bbox'][0])<5]
        region.sort(key=lambda s:s['bbox'][1])
        return names(' '.join(s['text'] for s in region))
    region = [s for s in rows if 'ProximaNova-Bold' in s['font'] and title_bottom_y < s['bbox'][1] < title_bottom_y+145 and 8<=s['size']<=13]
    region.sort(key=lambda s:(round(s['bbox'][1]/3),s['bbox'][0]))
    if region:
        groups = {}
        for s in region: groups.setdefault(round(s['bbox'][1]/3),[]).append(s['text'])
        return names(', '.join(' '.join(g) for g in groups.values()))
    return []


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
        if s["y0"] < page_height * (0.85 if layout_mode == "magazine" else 0.65)
        and 12.5 <= s["size"] <= (100.0 if layout_mode == "magazine" else 34.0)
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
    title_lines = [s for s in title_lines if abs(s["y0"] - first_ty) <= (page_height * 0.75 if layout_mode == "magazine" else 120)]
    title_lines.sort(key=lambda s: s["y0"])
    title = clean_inline(" ".join(s["text"] for s in title_lines))
    title = re.sub(r'\s+:', ':', title)
    if layout_mode == "magazine":
        title = re.sub(r"-\s+(?=[A-Z])", "-", title)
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
    return title, extract_structured_byline(page, layout_mode, title_top_y, title_bottom_y) or authors[:10]


BIO_OR_FOOTER_RE = re.compile(
    r'(?:received\s+the\s+(?:B\.S\.|B\.E\.|B\.A\.|M\.S\.|M\.E\.|Ph\.D\.)|'
    r'is\s+currently\s+(?:a|an|working\s+toward)|'
    r'is\s+(?:a|an)\s+(?:associate\s+|assistant\s+|distinguished\s+)?(?:professor|researcher|lecturer|engineer|director|fellow)|'
    r'©\s*20\d{2}\s+(?:IEEE|ACM|Copyright|The\s+Authors)|'
    r'Authorized\s+licensed\s+use\s+limited)',
    re.IGNORECASE,
)


def clean_reference_section_text(raw_ref_text: str, transaction=False) -> str:
    lines = raw_ref_text.split('\n')
    kept = []
    for line in lines:
        s = line.strip()
        if not s:
            continue
        if BIO_OR_FOOTER_RE.search(s):
            # Preserve biography boundary for the transaction reference parser.
            if transaction and re.match(r"^[A-Z][\w’.-]+(?:\s+[A-Z][\w’.-]+){1,5}\s+received\s+the\b", s):
                kept.append(s)
            continue
        if re.match(r'^[A-Z]{2,}(?:\s+[A-Z.-]{2,}){1,3}\s+(?:is\s+|received\s+|earned\s+)', s):
            continue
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


def parse_single_reference(ref_no: int, raw_content: str, transaction=False):
    if transaction:
        # Stop at author biographies; remove running journal headers.
        # A completed citation followed by biography prose is a boundary.
        raw_content = re.split(r"(?m)(?<=\.)[ \t]*\n(?=\s*(?:[A-Z][^\n]{0,100}(?:received\s*(?:the\s*)?(?:BS|MS|PhD|B\.S\.|M\.S\.)|receivedthePhDdegree|research interests include)|China\.\s+(?:His|Her) research interests))", raw_content, maxsplit=1)[0]

        raw_content = re.split(r"(?m)^\s*[A-Z][\w’'-]+(?:\s+[A-Z][\w’'.-]+){1,5}(?:\s+\([^\n)]*IEEE[^\n)]*\))?\s+received\s+the\b", raw_content, maxsplit=1)[0]
        raw_content = re.sub(r"(?im)^\s*IEEE TRANSACTIONS ON [^\n]*\bVOL\.\s*\d+[^\n]*$", "", raw_content)
    content = clean_inline(raw_content)
    if len(content) < 18:
        return None
    page_match = re.search(r'(?:pp?\.\s*|,\s*)(\d{1,5})\s*[—–\-]\s*(\d{1,5})\b', content)
    p_from = int(page_match.group(1)) if page_match else None
    p_to = int(page_match.group(2)) if page_match else None
    content_no_pages = re.sub(r'pp?\.\s*\d+\s*[—–\-]\s*\d+', '', content)
    content_no_pages = re.sub(r'10\.\d{4,9}/[^\s,;]+', '', content_no_pages)
    content_no_pages = re.sub(r'arXiv:\d+\.\d+', '', content_no_pages)
    if transaction:
        # Access dates are not publication dates. Preserve explicit trailing dates.
        content_no_pages = re.sub(r'(?i)\bAccessed\s*:\s*(?:[A-Za-z]+\.?\s+)?\d{1,2},?\s+(?:19|20)\d{2}\.?', '', content_no_pages)
        content_no_pages = re.sub(r'(?i)https?\s*:\s*//\S+', '', content_no_pages)
        # Do not infer publication year from a quoted title.
        content_no_pages = re.sub(r'[“"]([^“”"]+)[”"]', '', content_no_pages)
    years = re.findall(r'\b(19[5-9]\d|20[0-2]\d)\b', content_no_pages)
    year = int(years[-1]) if years else None
    referred_authors = []
    title = ""
    # Corporate-author web/technical report entries: title precedes dated URL.
    corporate = re.match(r'^([^.]{2,90})\.\s+(.+?),\s*\(?(?:19[5-9]\d|20[0-2]\d)\)?\s*;\s*https?\s*:', content)
    if corporate and not re.search(r',\s*[A-Z]$', corporate.group(1)):
        return {"ref_no": ref_no, "ReferredAuthors": [corporate.group(1)],
                "Title": corporate.group(2), "Year": year, "PFrom": p_from, "PTo": p_to}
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
    if len(title) < 4 and not (transaction and quote_match and title and year):
        return None
    return {
        "ref_no": ref_no,
        "ReferredAuthors": referred_authors,
        "Title": title,
        "Year": year,
        "PFrom": p_from,
        "PTo": p_to,
    }


def parse_references_block(ref_text: str, transaction=False) -> list:
    cleaned_block = clean_reference_section_text(ref_text, transaction)
    if not cleaned_block:
        return []
    references = []
    if re.search(r'(?:^|\n)\s*\[\d+\]\s+', cleaned_block):
        raw_items = re.split(r'(?:^|\n)\s*\[(\d+)\]\s+', cleaned_block)
    else:
        raw_items = re.split(r'(?:^|\n)\s*(\d{1,3})\.(?:[ \t]+|[ \t]*\n[ \t]*)(?=\S|\n)', cleaned_block)
    it = iter(raw_items)
    next(it, None)
    for num_str, body_str in zip(it, it):
        try:
            ref_no = int(num_str)
        except ValueError:
            continue
        parsed = parse_single_reference(ref_no, body_str, transaction)
        if parsed:
            references.append(parsed)
    return sorted(references, key=lambda ref: ref["ref_no"])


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


def extract_adv_magazine_start(page, publication):
    """Detect a front-page DOI/date marker, then extract typography-based title/byline.

    Only used for MCG/MIS layouts; no per-article title or author overrides.
    """
    doi_prefix = {"IEEE Computer Graphics and Applications": "MCG", "IEEE Intelligent Systems": "MIS"}[publication]
    raw = normalize_text(page.get_text("text"))
    if not re.search(r"(?im)^Digital Object Identifier[ \t]+10\.1109/" + doi_prefix + r"\.[^\n]+\nDate of (?:publication|current version)", raw):
        return None
    lines = [line for block in page.get_text("dict")["blocks"] for line in block.get("lines", [])]
    title_lines = [line for line in lines if line["bbox"][1] < page.rect.height * .55 and any(re.match(r"Adv(?:TT|OT)6028dd5b", span["font"]) for span in line["spans"]) ]
    if not title_lines:
        return None
    title_lines.sort(key=lambda line: (line["bbox"][1], line["bbox"][0]))
    # Only the initial contiguous title block; later same-font section headings are not titles.
    title_group = [title_lines[0]]
    for line in title_lines[1:]:
        prev = title_group[-1]["bbox"]
        if line["bbox"][1] - prev[3] > 12:
            break
        title_group.append(line)
    title_lines = title_group
    title = clean_inline("\n".join("".join(span["text"] for span in line["spans"]) for line in title_lines))
    bottom = max(line["bbox"][3] for line in title_lines)
    author_spans = [span for line in lines for span in line["spans"] if bottom-1 <= span["bbox"][1] <= bottom+240 and 8.5 <= span["size"] <= 9.5 and re.match(r"Adv(?:TTd53ef0f8|OT0beba55a)",span["font"])]
    author_spans.sort(key=lambda span: (round(span["bbox"][1]/4), span["bbox"][0]))
    groups = []
    for span in author_spans:
        y = span["bbox"][1]
        if not groups or abs(y-groups[-1][0])>4:
            groups.append((y, []))
        groups[-1][1].append(span["text"])
    authors = []
    for _, texts in groups:
        line = " ".join(texts)
        line = re.sub(r"\s+and\s+", ",", line, flags=re.I)
        for part in line.split(","):
            name = clean_inline(part).strip(" ,;")
            # Accept Unicode letters, initials and punctuation; exclude malformed glyphs.
            if 2 <= len(name.split()) <= 6 and all(c.isalpha() or c in " .-'’" for c in name) and name not in authors:
                authors.append(name)
    return (title, authors) if title else None



def extract_security_privacy_start(page):
    """Detect Security & Privacy article starts using DOI and typography."""

    raw = normalize_text(page.get_text("text"))

    if not re.search(
        r"(?im)^Digital Object Identifier[ \t]+"
        r"10\.1109/MSEC\.[^\n]+\n"
        r"\s*Date of (?:publication|current version)",
        raw
    ):
        return None

    spans = [
        s
        for block in page.get_text("dict")["blocks"]
        for line in block.get("lines", [])
        for s in line["spans"]
        if s["text"].strip()
    ]

    spans.sort(
        key=lambda s: (
            round(s["bbox"][1], 1),
            s["bbox"][0]
        )
    )

    # Main title and subtitle typography.
    title_spans = [
        s for s in spans
        if s["bbox"][1] < page.rect.height * 0.60
        and (
            (
                s["font"] == "CronosPro-Bold"
                and 25 <= s["size"] <= 31
            )
            or (
                s["font"] == "CronosPro-Regular"
                and 22 <= s["size"] <= 26
            )
        )
    ]

    if not title_spans:
        return None

    selected = [title_spans[0]]

    for s in title_spans[1:]:
        previous = selected[-1]

        if s["bbox"][1] - previous["bbox"][3] > 20:
            break

        selected.append(s)

    title_parts = []

    for s in selected:
        part = s["text"].strip()

        if (
            title_parts
            and s["font"] == "CronosPro-Regular"
            and title_parts[-1][1] == "CronosPro-Bold"
        ):
            old_text, old_font = title_parts[-1]

            if not old_text.endswith(":"):
                title_parts[-1] = (
                    old_text + ":", old_font
                )

        title_parts.append((part, s["font"]))

    title = clean_inline(
        " ".join(text for text, _ in title_parts)
    )

    if not 6 <= len(title) <= 350:
        return None

    bottom = max(s["bbox"][3] for s in selected)
    title_left = min(s["bbox"][0] for s in selected)

    def split_names(text):
        result = []

        text = text.replace("\u2009", " ")

        for part in re.split(
            r"\s*(?:,|;|\band\b)\s*",
            text,
            flags=re.I
        ):
            name = clean_inline(part).strip(" ,;|")

            if (
                2 <= len(name.split()) <= 6
                and all(
                    c.isalpha() or c in " .-'\u2019"
                    for c in name
                )
                and name not in result
            ):
                result.append(name)

        return result

    # Standard byline: bold author names,
    # followed by a pipe and regular-font affiliation.
    byline_spans = [
        s for s in spans
        if s["font"] == "CronosPro-Bold"
        and 9.5 <= s["size"] <= 10.5
        and bottom - 1 <= s["bbox"][1] <= bottom + 250
    ]

    rows = []

    for s in byline_spans:
        y = s["bbox"][1]

        if not rows or abs(y - rows[-1][0]) > 2:
            rows.append((y, []))

        rows[-1][1].append(s)

    groups = []

    for y, row in rows:
        text = " ".join(
            s["text"].strip()
            for s in sorted(
                row, key=lambda s: s["bbox"][0]
            )
        )

        if not groups or y - groups[-1][-1][0] > 16:
            groups.append([])

        groups[-1].append((y, text))

    authors = []

    for group in groups:

        if not any("|" in text for _, text in group):
            continue

        pending = ""
        candidate_authors = []

        for _, text in group:

            if "|" in text:
                text = text.split("|", 1)[0]

                pending += " " + text

                candidate_authors.extend(
                    split_names(pending)
                )

                pending = ""

            else:
                pending += " " + text

        if candidate_authors:
            authors = list(dict.fromkeys(candidate_authors))
            break

    # Editorial and Last Word layouts:
    # the author is displayed in a separate sidebar.
    if not authors:

        sidebar = [
            s for s in spans
            if s["font"] == "CronosPro-Bold"
            and 11.5 <= s["size"] <= 12.5
            and s["bbox"][0] < title_left - 30
            and s["bbox"][1] > 70
        ]

        for s in sidebar:
            names = split_names(s["text"])

            if names:
                authors = names
                break

    if not authors:
        return None

    return title, authors


def extract_spectrum_start(doc, index):
    """Identify Spectrum display titles with a typographic byline, including spreads.
    Returns only supported starts; page ranges still require review.
    """
    page = doc[index]
    def spans(p):
        return [s for b in p.get_text('dict')['blocks'] for l in b.get('lines', []) for s in l['spans'] if s['text'].strip()]
    ss = spans(page)
    def ordered(items):
        return sorted(items, key=lambda s: (round(s['bbox'][1]/4), s['bbox'][0]))
    def joined(items):
        return ' '.join(s['text'].strip() for s in ordered(items))
    def authors(text):
        text = re.sub(r'^\s*By\s+', '', text, flags=re.I)
        out = []
        for item in re.split(r'\s*(?:,|&|\band\b)\s*', text, flags=re.I):
            item = clean_inline(item)
            if item.isupper(): item = item.title()
            if 2 <= len(item.split()) <= 6 and all(c.isalpha() or c in " .-'’" for c in item): out.append(item)
            else: return []
        return out
    spread = [s for s in ss if s['font']=='IvarDisplay-SemiBold' and s['size']>=40]
    if spread and index+1<len(doc):
        next_ss = spans(doc[index+1])
        continuation = [s for s in next_ss if s['font']=='IvarDisplay-SemiBold' and abs(s['size']-spread[0]['size'])<1 and abs(s['bbox'][1]-spread[0]['bbox'][1])<5]
        markers = [s for s in next_ss if s['text'].strip().casefold()=='by' and s['font']=='ABCFavoritPro-Book']
        for m in markers:
            names = [s for s in next_ss if s['font']=='ABCFavoritPro-Bold' and abs(s['size']-m['size'])<1 and abs(s['bbox'][1]-m['bbox'][1])<3 and s['bbox'][0]>m['bbox'][0]]
            aa = [s['text'].strip() for s in ordered(names)]
            if continuation and aa:
                return clean_inline(joined(spread)+' '+joined(continuation)), aa
    marker = next((s for s in ss if s['font'] in ('ABCFavoritMono-Regular','ABCFavoritMono-Book','ABCFavoritPro-Bold') and s['size']<14 and re.match(r'^By\s+', s['text'].strip(), re.I)), None)
    if not marker: return None
    # Large sans-serif feature titles; otherwise serif headlines/department titles.
    large = [s for s in ss if s['font']=='ABCFavoritPro-Bold' and s['size']>=45]
    headlines = [s for s in ss if s['font']=='IvarHeadline-Bold' and s['size']>=18]
    fallback = [s for s in ss if s['font']=='ABCFavoritPro-Bold' and 14<=s['size']<=26 and 0<=marker['bbox'][1]-s['bbox'][3]<=150]
    selected = large or headlines or fallback
    if not selected: return None
    if selected is headlines:
        group = []
        for sp in ordered(headlines):
            if group and sp['bbox'][1] - max(x['bbox'][3] for x in group) > 15:
                break
            group.append(sp)
        selected = group
    title = clean_inline(joined(selected))
    if large: title = smart_title_case(title)
    follow = [s for s in ss if s is not marker and s['font']==marker['font'] and abs(s['size']-marker['size'])<.3 and 0<s['bbox'][1]-marker['bbox'][1]<13 and abs(s['bbox'][0]-marker['bbox'][0])<3]
    aa = authors(marker['text']+' '+joined(follow))
    return (title, aa) if len(title)>=6 and aa else None



def refine_article_end(doc, article):
    """Conservatively trim promotional pages after author biographies."""

    start = article["PFrom"]
    end = article["PTo"]
    authors = article.get("Authors", [])

    if not authors or not article.get("ArticleReferences"):
        return end

    def canonical(text):
        text = unicodedata.normalize("NFKC", text)
        text = re.sub(r"[^\w]+", " ", text.casefold())
        return text.strip()

    author_names = [
        canonical(name) for name in authors if name.strip()
    ]

    def has_author_biography(text):
        normalized = canonical(text)

        for name in author_names:
            pattern = (
                r"\b" + re.escape(name) +
                r"\s+(?:is|was|received|has|earned|works|holds)\b"
            )

            if re.search(pattern, normalized):
                return True

        return False

    def is_possible_trailing_material(page):
        text = page.get_text("text").strip()
        normalized = canonical(text)

        if not text:
            return bool(page.get_images())

        if len(text) > 2500:
            return False

        promotional_markers = (
            "call for nominations",
            "call for papers",
            "submit a paper today",
            "subscribe for free",
            "career center",
            "upload your resume",
            "member benefits",
            "advertisement",
        )

        return any(
            marker in normalized
            for marker in promotional_markers
        )

    candidate = end

    while candidate > start:
        if not is_possible_trailing_material(doc[candidate - 1]):
            break

        candidate -= 1

    if candidate == end:
        return end

    terminal_text = doc[candidate - 1].get_text("text")

    if has_author_biography(terminal_text):
        return candidate

    return end



def extract_security_reference_lines(page):
    """Preserve native reference reading order using typography."""

    result = []

    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):

            spans = line["spans"]

            text = "".join(
                s["text"] for s in spans
            ).strip()

            if not text:
                continue

            heading = (
                re.fullmatch(
                    r"References?|Appendix:\s*Related Articles",
                    text,
                    re.I
                )
                and any(
                    s["font"] == "CronosPro-Bold"
                    for s in spans
                )
            )

            ref_style = any(
                s["font"].startswith("ArnoPro")
                and 8.5 <= s["size"] <= 9.5
                for s in spans
            )

            if heading or ref_style:
                result.append(text)

    return result



def extract_security_reference_year(raw_content):
    """Extract publication year without DOI or access-date contamination."""

    text = clean_inline(raw_content)

    # Remove DOI values, including wrapped DOI identifiers.
    text = re.sub(
        r"(?i)\bdoi\s*:\s*10\.\d{4,9}/\s*[^\s,;]+",
        "",
        text
    )

    text = re.sub(
        r"10\.\d{4,9}/\s*[^\s,;]+",
        "",
        text
    )

    # Remove access dates, supporting both common date orders.
    text = re.sub(
        r"(?i)\bAccessed\s*:\s*"
        r"(?:[A-Za-z]+\.?\s+\d{1,2},?\s+"
        r"|\d{1,2}\s+[A-Za-z]+\.?\s+)"
        r"(?:19|20)\d{2}\.?",
        "",
        text
    )

    # Remove URL content and quoted titles.
    text = re.sub(
        r"(?i)https?\s*:\s*//.*$",
        "",
        text
    )

    text = re.sub(
        r'[\u201c"]([^\u201c\u201d"]+)[\u201d"]',
        "",
        text
    )

    # Remove cited page ranges.
    text = re.sub(
        r"pp?\.\s*\d+\s*[\u2014\u2013-]\s*\d+",
        "",
        text
    )

    years = re.findall(
        r"\b(18\d{2}|19\d{2}|20[0-2]\d)\b",
        text
    )

    return int(years[-1]) if years else None



def refine_security_reference_metadata(raw_content, parsed):
    """Improve reference titles and author boundaries."""

    if parsed is None:
        return None

    text = clean_inline(raw_content)

    # Unicode-aware initial-based author pattern.
    initial = r"(?:[A-Z]\.(?:\s*-\s*[A-Z]\.)?\s*)+"

    surname = r"[^\W\d_]+(?:[-'\u2019][^\W\d_]+)*"

    person = initial + surname

    author_pattern = (
        r"^(?P<authors>" + person +
        r"(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+)"
        + person + r")*"
        r"(?:\s+et\s+al\.?)?)"
        r"\s*[,\.]\s*"
    )

    author_match = re.match(
        author_pattern,
        text
    )

    remainder = text

    if author_match:

        names = re.split(
            r"\s*,\s*(?:and\s+)?|\s+and\s+",
            author_match.group("authors")
        )

        parsed["ReferredAuthors"] = [
            name.strip()
            for name in names
            if name.strip()
        ]

        remainder = text[author_match.end():].strip()

    # Quoted titles, including nested quotation marks.
    if remainder.startswith("\u201c"):

        depth = 0

        for index, char in enumerate(remainder):

            if char == "\u201c":
                depth += 1

            elif char == "\u201d":
                depth -= 1

                if depth == 0:

                    title = remainder[1:index].strip(" ,.;:")

                    if title:
                        parsed["Title"] = title

                    return parsed

    # Ordinary straight quotation marks.
    if remainder.startswith('"'):

        closing = remainder.find('"', 1)

        if closing > 1:
            parsed["Title"] = remainder[1:closing].strip(" ,.;:")
            return parsed

    # Unquoted book and report titles after author names.
    if author_match:

        boundary = re.search(
            r"\.\s+(?=[A-Z])",
            remainder
        )

        if boundary:

            title = remainder[:boundary.start()].strip(" ,.;:")

            if len(title) >= 6:

                parsed["Title"] = title

                return parsed

    # Full-name author followed by a numbered media title.
    media = re.match(
        r"^([A-Z][^\W\d_]+(?:\s+[A-Z][^\W\d_]+){1,4})"
        r"\.\s+(#\d+:.+?)"
        r"(?:\.\s*\(|\.\s*\[)",
        text
    )

    if media:

        parsed["ReferredAuthors"] = [
            media.group(1)
        ]

        parsed["Title"] = media.group(2).strip(" ,.;:")

        return parsed

    # Institutional report without a personal author.
    if not author_match:

        report = re.match(
            r"^([^,]{6,180}),\s*"
            r"(Department of [^,]+),",
            text
        )

        if report:

            parsed["Title"] = report.group(1).strip()

            parsed["ReferredAuthors"] = [
                report.group(2).strip()
            ]

    return parsed


def extract_security_reference_records(doc, pages):
    """Extract numbered references from ordered physical pages."""

    records = []
    current = None
    section = None

    def flush():
        nonlocal current

        if current is not None:

            body = "\n".join(current["lines"])

            body = re.sub(
                r"\u00ad[ \t]*\n[ \t]*",
                "",
                body
            )

            body = body.replace("\u00ad", "")

            parsed = parse_single_reference(
                current["number"],
                body,
                False
            )

            if parsed is not None:
                parsed["Year"] = extract_security_reference_year(body)
                parsed = refine_security_reference_metadata(body, parsed)

            records.append({
                "label": current["label"],
                "section": current["section"],
                "parsed": parsed,
                "raw": body
            })

        current = None

    for number in pages:

        lines = extract_security_reference_lines(
            doc[number - 1]
        )

        for line in lines:

            if re.fullmatch(
                r"Appendix:\s*Related Articles",
                line,
                re.I
            ):
                flush()
                section = "appendix"
                continue

            if re.fullmatch(
                r"References?",
                line,
                re.I
            ):
                flush()
                section = "references"
                continue

            if section is None:
                continue

            match = re.match(
                r"^(A?\d{1,3})\.\s+(.+)$",
                line
            )

            if match:

                label = match.group(1)

                if section == "appendix" and not label.startswith("A"):
                    continue

                if section == "references" and label.startswith("A"):
                    continue

                flush()

                current = {
                    "label": label,
                    "number": int(label.lstrip("A")),
                    "section": section,
                    "lines": [match.group(2)]
                }

            elif current is not None:
                current["lines"].append(line)

    flush()

    return records



def parse_security_privacy_document(doc, magazine_meta):
    """Two-pass parsing for the observed Security & Privacy layout."""

    total = len(doc)

    raw_pages = {
        i + 1: doc[i].get_text("text")
        for i in range(total)
    }

    starts = []

    # Pass 1: discover genuine article starts.
    for i in range(3, total):

        result = extract_security_privacy_start(doc[i])

        if result is None:
            continue

        title, authors = result

        starts.append({
            "Title": title,
            "PFrom": i + 1,
            "PTo": i + 1,
            "Authors": authors,
            "ArticleReferences": []
        })

    if not starts:
        return []

    # Identify printed page numbers from page headers.
    printed_to_physical = {}

    for number, raw in raw_pages.items():

        if number < starts[0]["PFrom"]:
            continue

        lines = [
            line.strip()
            for line in raw.splitlines()
            if line.strip()
        ]

        for line in lines[:5]:

            if re.fullmatch(r"\d{1,4}", line):

                printed = int(line)

                printed_to_physical.setdefault(
                    printed, []
                ).append(number)

                break

    continuation_pages = {}
    claimed_pages = set()

    start_numbers = {
        article["PFrom"] for article in starts
    }

    # Resolve explicit reciprocal continuation markers.
    for article in starts:

        start = article["PFrom"]

        match = re.search(
            r"(?i)\bcontinued\s+on\s+p(?:age)?\.?\s*(\d+)",
            raw_pages[start]
        )

        if not match:
            continue

        printed_target = int(match.group(1))

        candidates = printed_to_physical.get(
            printed_target, []
        )

        if len(candidates) != 1:
            continue

        target = candidates[0]

        if target in start_numbers or target in claimed_pages:
            continue

        reverse = re.search(
            r"(?i)\bcontinued\s+from\s+p(?:age)?\.?\s*(\d+)",
            raw_pages[target]
        )

        if not reverse:
            continue

        original_printed = int(reverse.group(1))

        original_candidates = [
            number
            for number in printed_to_physical.get(original_printed, [])
            if number in start_numbers
        ]

        if original_candidates != [start]:
            continue

        owned = [target]

        # Extend only through consecutive reference-number evidence.
        def numeric_labels(number):

            labels = []

            for line in extract_security_reference_lines(
                doc[number - 1]
            ):

                found = re.match(
                    r"^(\d{1,3})\.\s+",
                    line
                )

                if found:
                    labels.append(int(found.group(1)))

            return labels

        last_labels = numeric_labels(target)

        candidate = target + 1

        while (
            candidate <= total
            and candidate not in start_numbers
            and candidate not in claimed_pages
            and last_labels
        ):

            labels = numeric_labels(candidate)

            if not labels:
                break

            if labels[0] != last_labels[-1] + 1:
                break

            owned.append(candidate)

            last_labels = labels

            candidate += 1

        continuation_pages[start] = owned
        claimed_pages.update(owned)

    def canonical(text):

        text = unicodedata.normalize("NFKC", text)

        return re.sub(
            r"[^\w]+", " ", text.casefold()
        ).strip()

    def has_biography(number, authors):

        text = canonical(raw_pages[number])

        return any(
            re.search(
                r"\b" + re.escape(canonical(name))
                + r"\s+(?:is|was|received|has|earned|works|holds)\b",
                text
            )
            for name in authors
            if name.strip()
        )

    def unrelated_page(number):

        raw = raw_pages[number]

        text = canonical(raw)

        if not raw.strip():
            return bool(doc[number - 1].get_images())

        # Require strong evidence of standalone promotional
        # or organizational pages rather than text length alone.
        if (
            "editors in chief" in text
            and "application deadline" in text
            and "seeks applicants" in text
        ):
            return True

        if (
            "board of governors" in text
            and "membership publication orders" in text
            and "ombudsman" in text
        ):
            return True

        if (
            "career center" in text
            and "upload your resume" in text
        ):
            return True

        if (
            "computingedge" in text
            and "subscribe for free" in text
            and "one stop resource" in text
        ):
            return True

        return False

    # Pass 2: assign article pages and references.
    for index, article in enumerate(starts):

        start = article["PFrom"]

        end = (
            starts[index + 1]["PFrom"] - 1
            if index + 1 < len(starts)
            else total
        )

        while end > start and end in claimed_pages:
            end -= 1

        candidate = end

        while candidate > start and unrelated_page(candidate):
            candidate -= 1

        if candidate < end:

            if (
                has_biography(candidate, article["Authors"])
                or start in continuation_pages
            ):
                end = candidate

        primary_pages = [
            number
            for number in range(start, end + 1)
            if number not in claimed_pages
        ]

        extra_pages = continuation_pages.get(start, [])

        # Preserve actual reading order:
        # main article first, then explicit continuation pages.
        reading_pages = primary_pages + extra_pages

        records = extract_security_reference_records(
            doc, reading_pages
        )

        references = []
        used_numbers = set()

        # Keep ordinary reference numbers first.
        ordinary = [
            record for record in records
            if record["section"] == "references"
        ]

        appendix = [
            record for record in records
            if record["section"] == "appendix"
        ]

        for record in ordinary:

            parsed = record["parsed"]

            if parsed is None:
                continue

            parsed = dict(parsed)

            number = parsed["ref_no"]

            if number in used_numbers:
                continue

            used_numbers.add(number)

            references.append(parsed)

        # Preserve integer reference-number compatibility.
        # Appendix labels receive non-conflicting internal numbers.
        next_number = max(used_numbers, default=0) + 1

        for record in appendix:

            parsed = record["parsed"]

            if parsed is None:
                continue

            parsed = dict(parsed)

            parsed["ref_no"] = next_number

            next_number += 1

            references.append(parsed)

        article["PTo"] = end

        article["ArticleReferences"] = sorted(
            references,
            key=lambda ref: ref["ref_no"]
        )

    return starts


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

    if magazine_meta["Name"] == "IEEE Security & Privacy" and not is_transaction:

        try:
            security_articles = parse_security_privacy_document(
                doc, magazine_meta
            )

            return {
                "Magazine": magazine_meta,
                "TotalArticlesExtracted": len(security_articles),
                "Articles": security_articles
            }

        finally:
            doc.close()

    articles = []
    current_article = None
    in_references_mode = False
    ref_buffer = []
    section_end = None

    def finalize_current_article(end_page_1based: int):
        nonlocal current_article, in_references_mode, ref_buffer, section_end
        if not current_article:
            return
        if ref_buffer:
            combined_ref_text = "\n".join(ref_buffer)
            current_article["ArticleReferences"] = parse_references_block(combined_ref_text, is_transaction)
        current_article["PTo"] = max(current_article["PFrom"], min(end_page_1based, section_end) if section_end is not None else end_page_1based)
        # Spectrum feature/editorial body uses IvarText. Trim trailing pages lacking
        # that body font only if the start page or intervening pages have it.
        if magazine_meta["Name"] == "IEEE Spectrum":
            start = current_article["PFrom"]
            end = current_article["PTo"]
            body_pages = []
            for pnum in range(start, end+1):
                body = sum(len(sp['text'].strip()) for b in doc[pnum-1].get_text('dict')['blocks'] for l in b.get('lines',[]) for sp in l['spans'] if sp['font'].startswith('IvarText-'))
                if body >= 300: body_pages.append(pnum)
            if body_pages:
                current_article["PTo"] = max(body_pages)
        # V15: Conservative article boundary refinement.
        if not is_transaction:
            current_article["PTo"] = refine_article_end(
                doc, current_article
            )

        if len(current_article["Title"]) >= 6 and (
            current_article["Authors"]
            or current_article["ArticleReferences"]
            or (current_article["PTo"] - current_article["PFrom"] >= 1)
        ):
            articles.append(current_article)
        current_article = None
        section_end = None
        in_references_mode = False
        ref_buffer = []

    for page_num, page in enumerate(doc):
        col_text = get_column_ordered_text(page, is_transaction)
        low_text = col_text.lower()
        if current_article and ref_buffer and not is_transaction and section_end is None:
            raw = page.get_text("text")
            if re.search(r'(?m)^ACM Local Chapters\s*$|^last byte\s*$', raw, re.I):
                section_end = page_num
                in_references_mode = False
        if (
            page_num < 6
            and magazine_meta["Name"] != "IEEE Security & Privacy"
            and any(k in low_text for k in FRONT_MATTER_KEYWORDS)
        ):
            continue
        if is_transaction:
            is_new_start = bool(re.search(r'^\s*Abstract[ \t]*(?:[—–]|[-:][ \t]+)[ \t]*(?=[A-Za-z])', normalize_text(page.get_text('text')), re.IGNORECASE | re.MULTILINE))
        else:
            has_doi = bool(
                re.search(
                    r'(?:Digital Object Identifier|DOI:|10\.1109/MIS)\s*(?:10\.\d{4,9}/)?',
                    col_text,
                    re.IGNORECASE,
                )
            )
            has_ref_heading = bool(re.search(r'^\s*References\s*$', col_text, re.IGNORECASE | re.MULTILINE))
            continuation = in_references_mode and bool(re.search(r"(?m)^\s*(?:\[\d+\]|\d{1,3}\.)[ \t]+", col_text))
            is_new_start = has_doi and not has_ref_heading and not continuation and page_num >= 3
        adv_start = None
        adv_mode = not is_transaction and magazine_meta["Name"] in ("IEEE Computer Graphics and Applications", "IEEE Intelligent Systems")
        if adv_mode:
            adv_start = extract_adv_magazine_start(page, magazine_meta["Name"]) if page_num >= 3 else None
            is_new_start = adv_start is not None
        if not is_transaction and magazine_meta["Name"] == "IEEE Computer":
            raw = page.get_text("text")
            marker = re.search(r"(?im)^Digital Object Identifier[ \t]+10\.1109/MC\.[^\n]+\nDate of current version:", raw)
            is_new_start = False
            if marker and page_num >= 3:
                title, authors = extract_title_and_authors(page, layout_mode)
                if not authors:
                    # A cover introduction may place its byline far below the title.
                    for block in page.get_text("dict")["blocks"]:
                        for line in block.get("lines", []):
                            spans = line["spans"]
                            if not any("ProximaNova-Regular" in x["font"] for x in spans) and not any(x["text"].strip() == "," for x in spans):
                                continue
                            for span in spans:
                                if "ProximaNova-Bold" in span["font"] and 8 <= span["size"] <= 13:
                                    name = clean_inline(span["text"]).strip(" ,")
                                    if is_valid_person_name(name) and name not in authors:
                                        authors.append(name)
                if not authors:
                    # A byline name and its affiliation may be separate PDF lines.
                    rows = [span for block in page.get_text("dict")["blocks"]
                            for line in block.get("lines", []) for span in line["spans"]]
                    for span in rows:
                        name = clean_inline(span["text"]).strip(" ,")
                        if not ("ProximaNova-Bold" in span["font"] and 8 <= span["size"] <= 13
                                and is_valid_person_name(name)):
                            continue
                        if any("ProximaNova-Regular" in other["font"]
                               and abs(other["bbox"][1] - span["bbox"][1]) < 2
                               and 0 <= other["bbox"][0] - span["bbox"][2] < 30
                               and re.search(r"\b(?:University|Institute|College)\b", other["text"])
                               for other in rows):
                            if name not in authors:
                                authors.append(name)
                is_new_start = bool(authors and 6 <= len(title) <= 300 and title != "Untitled Article")
                computer_start = (title, authors)
        spectrum_mode = not is_transaction and magazine_meta["Name"] == "IEEE Spectrum"
        if spectrum_mode:
            spectrum_start = extract_spectrum_start(doc, page_num) if page_num >= 3 else None
            is_new_start = spectrum_start is not None
        security_mode = (
            not is_transaction
            and magazine_meta["Name"] == "IEEE Security & Privacy"
        )

        security_start = None

        if security_mode:
            security_start = (
                extract_security_privacy_start(page)
                if page_num >= 3 else None
            )

            is_new_start = security_start is not None

        if is_new_start:
            if current_article:
                finalize_current_article(page_num)
            title, authors = spectrum_start if spectrum_mode else (adv_start if adv_mode else (computer_start if not is_transaction and magazine_meta["Name"] == "IEEE Computer" else extract_title_and_authors(page, layout_mode)))
            if security_mode:
                title, authors = security_start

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