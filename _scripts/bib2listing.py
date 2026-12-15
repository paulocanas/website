"""Build publications/publications.yml from publications/publications.bib.

Runs automatically before every `quarto render` (see `pre-render` in _quarto.yml).
No third-party packages needed: the small BibTeX reader below handles the
usual `field = {value}` and `field = "value"` forms, including nested braces.

To add a paper, add a BibTeX entry to publications/publications.bib
(for example exported from Google Scholar, ORCID or Zotero) and render.
"""

from pathlib import Path
import json
import re

import unicodedata

ROOT = Path(__file__).resolve().parent.parent
BIB = ROOT / "publications" / "publications.bib"
OUT = ROOT / "publications" / "publications.yml"
STATS = ROOT / "publications" / "pubstats.json"


def person_key(name):
    """'Iftikhar, H.' -> 'iftikhar,h' so that name variants count once."""
    n = unicodedata.normalize("NFKD", clean(name)).encode("ascii", "ignore").decode().lower()
    n = re.sub(r"[^a-z, ]", "", n)
    last, _, first = n.partition(",")
    return f"{last.strip()},{first.strip()[:1]}"

ME = re.compile(r"Rodrigues,\s*P\.\s*C\.|P\.\s*C\.\s*Rodrigues|Canas Rodrigues", re.I)

TYPE_LABELS = {
    "article": "Journal article",
    "book": "Book",
    "incollection": "Book chapter",
    "inbook": "Book chapter",
    "inproceedings": "Proceedings",
    "conference": "Proceedings",
    "phdthesis": "Thesis",
    "mastersthesis": "Thesis",
    "misc": "Magazine & other",
}

# Topic tags, assigned from words in the title. Edit freely.
TOPICS = {
    "Singular spectrum analysis": r"singular spectrum|\bSSA\b|\bMSSA\b",
    "Forecasting & time series": r"forecast|time series|ARIMA|autoregress|INAR|seasonal|exponential smoothing",
    "Genotype × environment": r"genotype|\bG\s?[x×]\s?E\b|\bQTL|AMMI|\bGGE\b|cultivar|wheat|crop|breeding|yield|plant",
    "Machine & deep learning": r"neural|machine learning|deep|LSTM|transformer|artificial intelligence|\bAI\b|learning|random forest|classif",
    "Robust statistics": r"robust|outlier",
    "Health & medicine": r"cancer|kidney|disease|COVID|clinical|patient|muscle|diabet|epilep|HTLV|obesity|health|malaria|tumou?r",
    "Environment & energy": r"PM\s?10|PM\s?2\.5|air quality|pollut|wildfire|fire|electric|energy|climat|ozone|drought|rain|temperature|water|load",
    "Sampling & estimation": r"estimator|sampling|survey|population (variance|mean|distribution)",
    "Multivariate & high-dimensional": r"principal component|multivariate|high-dimensional|low-rank|singular value|dimension",
}


def read_value(text, i):
    """Read a braced, quoted or bare value starting at text[i]."""
    if text[i] == "{":
        depth, j = 0, i
        while j < len(text):
            if text[j] == "{":
                depth += 1
            elif text[j] == "}":
                depth -= 1
                if depth == 0:
                    return text[i + 1 : j], j + 1
            j += 1
        raise ValueError("unbalanced braces")
    if text[i] == '"':
        j = i + 1
        while text[j] != '"' or text[j - 1] == "\\":
            j += 1
        return text[i + 1 : j], j + 1
    m = re.match(r"[^,}\s]+", text[i:])
    return m.group(0), i + m.end()


def parse_bib(text):
    entries = []
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        etype, key = m.group(1).lower(), m.group(2)
        if etype in ("comment", "string", "preamble"):
            continue
        fields, i = {}, m.end()
        while True:
            fm = re.compile(r"\s*(\w[\w-]*)\s*=\s*").match(text, i)
            if not fm:
                break
            val, i = read_value(text, fm.end())
            fields[fm.group(1).lower()] = re.sub(r"\s+", " ", val).strip()
            cm = re.compile(r"\s*,?").match(text, i)
            i = cm.end()
            if text[i : i + 1].strip() == "}" or re.match(r"\s*\}", text[i:]):
                break
        entries.append({"type": etype, "key": key, **fields})
    return entries


def clean(s):
    s = s.replace("--", "–").replace(r"\&", "&").replace(r"\%", "%")
    return re.sub(r"[{}]", "", s)


def authors(a):
    names = [clean(n.strip()) for n in re.split(r"\s+and\s+", a) if n.strip()]
    if len(names) == 2:
        return " and ".join(names)
    if len(names) > 2:
        return ", ".join(names[:-1]) + ", and " + names[-1]
    return names[0] if names else ""


def venue(e):
    """Return (italic part, plain part) of the venue."""
    t = e["type"]
    if t == "article":
        rest = ""
        if e.get("volume"):
            rest += f", {e['volume']}"
            if e.get("number"):
                rest += f"({e['number']})"
        if e.get("pages"):
            rest += f", {clean(e['pages'])}"
        return clean(e.get("journal", "")), rest
    if t in ("incollection", "inbook", "inproceedings", "conference"):
        return clean(e.get("booktitle", "")), ""
    if t == "book":
        return "", clean(e.get("publisher", ""))
    if t in ("phdthesis", "mastersthesis"):
        return "", clean(", ".join(x for x in (e.get("note", ""), e.get("school", "")) if x))
    return clean(e.get("howpublished", "")), ""


def main():
    entries = parse_bib(BIB.read_text(encoding="utf-8"))
    items = []
    for e in entries:
        title = clean(e.get("title", ""))
        ptype = TYPE_LABELS.get(e["type"], "Magazine & other")
        topics = [name for name, rx in TOPICS.items() if re.search(rx, title, re.I)]
        cats = [ptype] + topics
        doi = e.get("doi", "")
        url = f"https://doi.org/{doi}" if doi else e.get("url", "")
        status = clean(e.get("note", "")) if e["type"] not in ("phdthesis", "mastersthesis") else ""
        if e["type"] == "misc" and status == "Accepted":
            status = "Accepted"
        items.append(
            {
                "title": title,
                "author": authors(e.get("author", "")),
                "venue": venue(e)[0],
                "venuerest": venue(e)[1],
                "incollection": e["type"] in ("incollection", "inbook", "inproceedings", "conference"),
                "type": ptype,
                "topics": "|".join(topics),
                "year": e.get("year", ""),
                "date": f"{e.get('year', '1900')}-01-01",
                "categories": cats,
                "doi": doi,
                "url": url,
                "status": status,
                "key": e["key"],
            }
        )
    items.sort(key=lambda x: (x["year"], x["key"]), reverse=True)
    # JSON is valid YAML, and avoids quoting surprises.
    OUT.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    counts = {}
    for it in items:
        counts[it["categories"][0]] = counts.get(it["categories"][0], 0) + 1
    coauthors = {
        person_key(n)
        for e in entries
        for n in re.split(r"\s+and\s+", e.get("author", ""))
        if n.strip() and not ME.search(n)
    }
    STATS.write_text(json.dumps({"coauthors": len(coauthors), "publications": len(items)}), encoding="utf-8")
    print(f"bib2listing: {len(items)} publications -> {OUT.name} {counts}")


if __name__ == "__main__":
    main()
