"""Build the conference lists on the Talks page.

Reads _data/past_conferences.json and _data/upcoming_conferences.json and
writes _past-conferences.md and _upcoming-conferences.md (included by talks.qmd).
Run from the project root: python3 _scripts/conferences.py
"""
import json
from datetime import date
from collections import OrderedDict
from html import escape as e


def item(r):
    short = (r.get("short") or "").strip()
    name = r["name"].strip()
    title = name if not short or short.lower() in name.lower() else f"{short}: {name}"
    t = f"<strong>{e(title)}</strong>"
    if r.get("url"):
        t = f'<a href="{e(r["url"])}" target="_blank" rel="noopener">{t}</a>'
    when = f"{r['date']}, {r['year']}" if r.get("date") else str(r["year"])
    meta = " · ".join(x for x in (when, r.get("place")) if x)
    end = f' data-end="{e(r["end"])}"' if r.get("end") else ""
    return f'<li{end}>{t}<br><span class="pc-meta">{e(meta)}</span></li>'


def past():
    rows = json.load(open("_data/past_conferences.json"))
    # Upcoming conferences move to the past list once they have ended.
    today = date.today().isoformat()
    rows += [r for r in json.load(open("_data/upcoming_conferences.json")) if r.get("end", "9999") < today]
    by = OrderedDict()
    for r in sorted(rows, key=lambda r: -r["year"]):
        by.setdefault(r["year"], []).append(r)
    first, last = min(by), max(by)
    out = [f"The {len(rows)} conferences where I have given invited, contributed or poster presentations, "
           f"from {first} to {last}. Choose a year to see its list.", "",
           "```{=html}", '<div class="past-confs">', '<div class="pc-years" role="tablist">']
    for i, (y, v) in enumerate(by.items()):
        act = " active" if i == 0 else ""
        out.append(f'<button type="button" class="pc-year{act}" data-year="{y}">{y} <span>({len(v)})</span></button>')
    out.append("</div>")
    for i, (y, v) in enumerate(by.items()):
        hid = "" if i == 0 else " hidden"
        out.append(f'<div class="pc-panel" data-year="{y}"{hid}><ul>' + "".join(item(r) for r in v) + "</ul></div>")
    out += ["</div>", "<script>",
            'document.querySelectorAll(".pc-year").forEach((b) => b.addEventListener("click", () => {',
            '  document.querySelectorAll(".pc-year").forEach((x) => x.classList.toggle("active", x === b));',
            '  document.querySelectorAll(".pc-panel").forEach((p) => { p.hidden = p.dataset.year !== b.dataset.year; });',
            "}));", "</script>", "```", ""]
    open("_past-conferences.md", "w").write("\n".join(out))
    return len(rows)


def upcoming():
    rows = json.load(open("_data/upcoming_conferences.json"))
    rows.sort(key=lambda r: r.get("end", ""))
    out = ["```{=html}", '<div class="past-confs">', '<ul id="upcoming">' + "".join(item(r) for r in rows) + "</ul>",
           '<p class="small-note" id="upcoming-none" hidden>New conferences will be listed here soon.</p>',
           "</div>", "<script>",
           'document.addEventListener("DOMContentLoaded", () => {',
           "  const today = new Date().toISOString().slice(0, 10);",
           "  let shown = 0;",
           '  document.querySelectorAll("#upcoming li").forEach((li) => {',
           "    li.hidden = (li.dataset.end || \"9999\") < today;",
           "    if (!li.hidden) shown++;",
           "  });",
           '  document.getElementById("upcoming-none").hidden = shown > 0;',
           "});", "</script>", "```", ""]
    open("_upcoming-conferences.md", "w").write("\n".join(out))
    return len(rows)


if __name__ == "__main__":
    print(past(), "past,", upcoming(), "upcoming")
