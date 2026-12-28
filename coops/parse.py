"""Turn saved job description files into one clean record per posting."""
import csv
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

HEADER_KEYS = {
    "company", "title", "link", "feed link", "id", "location", "locations", "location shown",
    "location from the feed", "requisition", "job id", "job identification", "term", "pay",
    "salary", "saved", "team", "posted", "posted on the communitech board", "application deadline",
    "job requisition id", "program",
}
# Lines I wrote to myself while saving a posting. They are not part of the ad.
NOTE_LINE = re.compile(
    r"^(note|apply note|combined postings|best fits?[^:]*|updated|role folder|"
    r"common asks[^:]*|feed notes?|status[^:]*|to apply)\s*:", re.I)
POSTING_MARK = re.compile(r"^==== Posting \d+[^=\n]*====\s*$", re.M)

BOILERPLATE_HEADING = re.compile(
    r"^(about us|who we are|company overview|our (story|company|values|mission)|perks.*|"
    r"benefits.*|what we offer|what.s in it for you.*|why (join|work).*|compensation.*|"
    r"equal (opportunity|employment).*|(diversity|inclusion|accommodation|accessibility).*|"
    r"how to apply.*|additional job details|life at .*|"
    r"about (?!the |you|this )[\w. &-]{2,30})\s*[:?]?$", re.I)
BOILERPLATE_SENTENCE = re.compile(
    r"equal[- ]opportunity|without regard to|reasonable accommodation|accommodations? (is|are) available|"
    r"regardless of (race|gender|age)|protected veteran|sexual orientation|"
    r"only (those )?(candidates )?selected for an interview", re.I)

MUST_HEADING = re.compile(
    r"requirement|qualification|what (do )?you.{0,12}(need|bring)|must[- ]have|"
    r"what we.{0,6}(re )?look(ing)? for|what we need to see|who you are|about you|"
    r"non-negotiable|you (have|are)\b|your (skills|profile|background)|^skills|^(asks|basic|profile|needs|required)", re.I)
NICE_HEADING = re.compile(
    r"nice[- ]to[- ]have|bonus|preferred|^assets?\b|advantage|^plus\b|optional|stand out|^nice\b", re.I)
NICE_SENTENCE = re.compile(
    r"\b(is|are|as|considered)? ?(an? )?(strong |big |definite )?(plus|asset|bonus)\b|nice to have|preferred\b", re.I)
INLINE_LABEL = re.compile(
    r"^(asks?|requirements?|required|needs|basic|minimum|profile|skills|must[- ]have|qualifications|"
    r"assets?|preferred|nice[- ]to[- ]have|nice|bonus|plus|optional skills listed|"
    r"duties|responsibilities|summary|stack)\s*:|^(asks)\b", re.I)

PROVINCES = {
    "ON": ["Toronto", "Mississauga", "Markham", "Waterloo", "Kitchener", "Cambridge", "Ottawa",
           "Kanata", "London", "Hamilton", "Burlington", "Oakville", "Brampton", "Vaughan",
           "North York", "Guelph", "Kingston", "Windsor", "Pickering", "Oshawa", "Richmond Hill",
           "Tiverton", "Kincardine", "Lindsay", "Etobicoke", "Peterborough",
           "Penetanguishene"],
    "QC": ["Montreal", "Quebec City", "Laval", "Bromont", "Pointe-Claire", "Saint-Laurent",
           "Drummondville", "Sherbrooke", "Rouyn-Noranda", "Saint-Sauveur", "Gatineau", "Saint-Bruno-de-Montarville"],
    "BC": ["Vancouver", "Victoria", "Burnaby", "Richmond", "Surrey", "Kelowna"],
    "AB": ["Calgary", "Edmonton", "Nisku", "Red Deer"],
    "NS": ["Halifax", "Bedford", "Dartmouth", "Antigonish"],
    "MB": ["Winnipeg"], "SK": ["Regina", "Saskatoon"], "NB": ["Fredericton", "Moncton", "Saint John"],
    "NL": ["St. John's"], "PE": ["Charlottetown"],
}
CITY_PROVINCE = {city: prov for prov, cities in PROVINCES.items() for city in cities}
CITY_PATTERN = re.compile(
    r"\b(" + "|".join(sorted(map(re.escape, CITY_PROVINCE), key=len, reverse=True)) + r")\b", re.I)

MONTHS = {m: i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), start=1)}


def read_text(path):
    data = Path(path).read_bytes()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("cp1252", errors="replace")
    text = text.replace("\r\n", "\n").replace("\u00a0", " ")
    return text.replace("\u2019", "'").replace("\u2018", "'").replace("\u2013", "-")


def split_header(block):
    """Separate 'Key: value' lines at the top of a block from the text below them."""
    header, body = {}, []
    for line in block.splitlines():
        line = line.strip()
        if NOTE_LINE.match(line):
            continue
        key, sep, value = line.partition(":")
        key = key.strip().lower()
        if not body and sep and key in HEADER_KEYS:
            header.setdefault(key, value.strip())
        elif not body and "title" not in header and "link" not in header and line:
            header["title"] = line
        elif line or body:
            body.append(line)
    return header, "\n".join(body).strip()


def split_postings(text):
    """Return (header, body) for each posting in a file."""
    parts = POSTING_MARK.split(text)
    if len(parts) == 1:
        if re.search(r"^(Link|Company):", text, re.M):
            return [split_header(text)]
        return [({}, text.strip())]
    shared, _ = split_header(parts[0])
    postings = []
    for part in parts[1:]:
        header, body = split_header(part)
        # A title or location at file level only applies when it is the only posting.
        base = shared if len(parts) == 2 else {"company": shared.get("company", "")}
        fallback = {"shared location": shared.get("location", "")}
        postings.append(({**fallback, **base, **header}, body))
    return postings


def is_heading(line):
    return (len(line) < 60 and not line.startswith(("-", "*", "•"))
            and not re.search(r"[.;,]$", line) and len(line.split()) <= 9)


def split_sentences(line):
    line = line.lstrip("-*• ").strip()
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", line) if s]


def split_nice(sentence, section, labelled):
    """In 'Asks: Python, SQL, Rust a plus' only Rust is optional."""
    match = NICE_SENTENCE.search(sentence)
    if not match:
        return [(section, sentence)]
    at_end = not re.search(r"\w", sentence[match.end():])
    if at_end and not labelled:
        return [("nice", sentence)]
    start = max(sentence.rfind(mark, 0, match.start()) for mark in ",;(")
    if start < 0:
        return [("nice", sentence)]
    end = match.end()
    return [("nice", sentence[start:end]), (section, sentence[:start] + sentence[end:])]


def clean_body(body):
    """Drop boilerplate and return a list of (section, sentence).

    Section is 'must', 'nice' or 'other'.
    """
    sentences, section, skipping = [], "other", False
    for line in body.splitlines():
        line = re.sub(r"\s+", " ", line).strip()
        if not line:
            continue
        if is_heading(line):
            skipping = bool(BOILERPLATE_HEADING.match(line))
            if not skipping:
                if NICE_HEADING.search(line):
                    section = "nice"
                elif MUST_HEADING.search(line):
                    section = "must"
                elif line.endswith((":", "?")) or line.istitle():
                    section = "other"
                sentences.append((section, line))
            continue
        if skipping:
            continue
        inline = section
        for sentence in split_sentences(line):
            if BOILERPLATE_SENTENCE.search(sentence) or NOTE_LINE.match(sentence):
                continue
            label = INLINE_LABEL.match(sentence)
            if label:
                name = (label.group(1) or label.group(2)).lower()
                if name in ("duties", "responsibilities", "summary", "stack"):
                    inline = "other"
                else:
                    inline = "nice" if NICE_HEADING.search(name) else "must"
            sentences.extend(split_nice(sentence, inline, bool(label)))
    return sentences


def find_location(*texts):
    """Use the first text that names a known city."""
    for text in texts:
        text = text.replace("Montréal", "Montreal").replace("Québec", "Quebec")
        found = []
        for match in CITY_PATTERN.finditer(text):
            city = next(c for c in CITY_PROVINCE if c.lower() == match.group(1).lower())
            if city not in found:
                found.append(city)
        if len(found) == 1:
            return found[0], CITY_PROVINCE[found[0]]
        if found:
            provinces = {CITY_PROVINCE[c] for c in found}
            return "Multiple cities", provinces.pop() if len(provinces) == 1 else "Multiple"
    return "Not stated", "Not stated"


def find_work_mode(*texts):
    for text in texts:
        if re.search(r"\bhybrid\b|days (a|per) week in (the )?office|in office .{0,20}days|% in office", text, re.I):
            return "Hybrid"
        if re.search(r"\bon-?\s?site\b|\bin[- ]person\b|\bin[- ]office\b", text, re.I):
            return "On-site"
        if re.search(r"\bremote\b(?! (sens|desktop|support|monitor))", text, re.I):
            return "Remote"
    return "Not stated"


def find_term(text):
    """Return the shortest term length in months, or None."""
    text = re.sub(r"\d+ months of [\w ]*experience|posted [^.]*", "", text, flags=re.I)
    match = re.search(r"\b(\d{1,2})(?:\s*(?:-|to|or|,)\s*\d{1,2})*[- ]?\s*months?\b", text, re.I)
    if match and 3 <= int(match.group(1)) <= 16:
        return int(match.group(1))
    match = re.search(
        r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?(?: \d{1,2})?(?:,? 20\d\d)?"
        r"\s*(?:-|to)\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*", text, re.I)
    if match:
        start, end = (MONTHS[m.lower()] for m in match.groups())
        months = (end - start) % 12 + 1
        return months if months >= 3 else None
    match = re.search(r"\b(1[0-8])[- ]weeks?\b", text, re.I)
    return round(int(match.group(1)) / 4.33) if match else None


def find_pay(text):
    """Return (low, high, period) for the first believable pay figure."""
    amount = r"(\d{2,3}(?:,\d{3})+|\d{2,3}(?:\.\d{1,2})?k?)"
    for match in re.finditer(
            rf"(?:\$|CAD ?\$?|CA\$) ?{amount}(?: ?(?:-|to) ?(?:CAD ?)?\$? ?{amount})?", text):
        values = [float(v.replace(",", "").rstrip("k")) * (1000 if v.endswith("k") else 1)
                  for v in match.groups() if v]
        after = text[match.end():match.end() + 30]
        if re.match(r"\s?(million|billion|[MB]\b)", after):
            continue
        if all(15 <= v <= 100 for v in values) and re.search(r"hour|/ ?h|\bhr", text[match.start() - 40 if match.start() > 40 else 0:match.end() + 30], re.I):
            return values[0], values[-1], "hour"
        if all(25_000 <= v <= 250_000 for v in values):
            return values[0], values[-1], "year"
    return None, None, None


def tidy_company(name, aliases):
    """'RBC Wealth Management (Royal Bank of Canada)' and 'RBC' are one employer."""
    for employer, spellings in aliases.items():
        if any(name.lower().startswith(s.lower()) for s in spellings):
            return employer
    name = re.sub(r"\s*\(.*?\)", "", name)
    return re.sub(r"(?<! of)( -)? Canada$", "", name).strip()


def company_type(company, types):
    for kind, names in types.items():
        if any(company.lower().startswith(n.lower()) for n in names):
            return kind
    return "Everyone else"


def parse_folder(raw_dir, min_chars=60):
    """Parse every copied file. Returns the postings and a count of what was dropped."""
    raw_dir = Path(raw_dir)
    companies = yaml.safe_load((ROOT / "companies.yaml").read_text(encoding="utf-8"))
    with open(raw_dir / "manifest.csv", encoding="utf-8") as f:
        manifest = list(csv.DictReader(f))

    postings, dropped = {}, {"no description": 0, "duplicate": 0, "outside Canada": 0}
    for entry in manifest:
        text = read_text(raw_dir / f"{entry['file_id']}.txt")
        for header, body in split_postings(text):
            if len(body) < min_chars:
                dropped["no description"] += 1
                continue
            company, title = header.get("company", ""), header.get("title", "")
            if not company and " | " in title:
                company, title = title.split(" | ", 1)
            company = tidy_company(company or entry["company_folder"], companies["aliases"])
            place = " ".join(header.get(k, "") for k in (
                "location", "locations", "location shown", "location from the feed", "requisition", "term"))
            details = " ".join([title, place, header.get("job id", ""), header.get("job identification", ""),
                                header.get("pay", ""), header.get("salary", ""), body])
            city, province = find_location(place, title, body[:400], header.get("shared location", ""),
                                           header.get("link", ""), header.get("id", "").replace("-", " "))
            if city == "Not stated" and re.search(r"\bUS, [A-Z]{2}\b", place):
                dropped["outside Canada"] += 1
                continue
            low, high, period = find_pay(details)
            posting = {
                "posting_id": header.get("id") or entry["file_id"],
                "company": company,
                "title": title,
                "role_group": entry["role_group"],
                "link": header.get("link", "").split(" ")[0],
                "saved": header.get("saved", "")[:10],
                "city": city,
                "province": province,
                "work_mode": find_work_mode(place, title, body),
                "term_months": find_term(details),
                "pay_low": low, "pay_high": high, "pay_period": period,
                "body": body,
                "sentences": [("other", title)] * bool(title) + clean_body(body),
            }
            previous = postings.get(posting["posting_id"])
            if previous:
                dropped["duplicate"] += 1
                posting["company"] = company or previous["company"]
                if len(previous["body"]) >= len(body):
                    previous["company"] = previous["company"] or company
                    continue
            postings[posting["posting_id"]] = posting
    for posting in postings.values():
        posting["company_type"] = company_type(posting["company"], companies["types"])
    return list(postings.values()), dropped
