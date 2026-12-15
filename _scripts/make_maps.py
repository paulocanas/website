"""Build the static SVG world maps used on the Publications and Talks pages.

Run from the project root:  python3 _scripts/make_maps.py

Inputs (all in _data/):
  countries-50m.json     Natural Earth 1:50m countries, TopoJSON (npm package world-atlas@2)
  coauthor_places.csv    one row per co-author institution: city, country, institution, lat, lon, coauthors
  talk_countries.json    invited talks, seminars and courses per country, counted from the CV

Outputs (raw HTML snippets, included by the pages):
  publications/_map-coauthor-places.md
  publications/_map-coauthor-countries.md
  _map-talk-countries.md
"""
import csv
import json
import math
from collections import defaultdict
from html import escape

W = 960  # SVG width in px; height follows from the projection

# Country names used in the site data -> Natural Earth names
NE_NAME = {
    "USA": "United States of America",
    "The Netherlands": "Netherlands",
}


# --- Equal Earth projection ---------------------------------------------------
A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
M = math.sqrt(3) / 2


def equal_earth(lon, lat):
    p = math.asin(M * math.sin(math.radians(lat)))
    p2 = p * p
    p6 = p2 * p2 * p2
    x = math.radians(lon) * math.cos(p) / (M * (A1 + 3 * A2 * p2 + p6 * (7 * A3 + 9 * A4 * p2)))
    y = p * (A1 + A2 * p2 + p6 * (A3 + A4 * p2))
    return x, y


XMAX = equal_earth(180, 0)[0]
YTOP = equal_earth(0, 84)[1]
YBOT = equal_earth(0, -57)[1]  # crop below the southern tip of South America
SCALE = W / (2 * XMAX)
H = round((YTOP - YBOT) * SCALE)


def project(lon, lat):
    x, y = equal_earth(lon, lat)
    return (x + XMAX) * SCALE, (YTOP - y) * SCALE


# --- TopoJSON decoding -------------------------------------------------------
def load_countries(path):
    topo = json.load(open(path))
    sx, sy = topo["transform"]["scale"]
    tx, ty = topo["transform"]["translate"]
    arcs = []
    for arc in topo["arcs"]:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(idxs):
        out = []
        for i in idxs:
            pts = arcs[i] if i >= 0 else arcs[~i][::-1]
            out.extend(pts if not out else pts[1:])
        return out

    countries = {}
    for g in topo["objects"]["countries"]["geometries"]:
        name = g["properties"]["name"]
        if name == "Antarctica" or g["type"] is None:
            continue
        polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
        countries[name] = [[ring(r) for r in poly] for poly in polys]
    return countries


def path_d(polys):
    parts = []
    for poly in polys:
        for r in poly:
            lons = [lon for lon, _ in r]
            if max(lons) > 170 and min(lons) < -170:
                # ring crosses the antimeridian (Russia, Fiji): pin it to the side most of it lies on
                east = sum(l > 0 for l in lons) >= len(lons) / 2
                r = [((180 if east else -180) if (l < 0) == east else l, la) for l, la in r]
            pts, last = [], None
            for lon, lat in r:
                x, y = project(lon, max(min(lat, 84), -60))
                p = (round(x), round(y))
                if last is None or abs(p[0] - last[0]) + abs(p[1] - last[1]) >= 1.5:
                    pts.append(p)
                    last = p
            if len(pts) < 4:
                continue  # drops specks of islands; tiny countries get a ring instead
            rel = [f"{b[0] - a[0]} {b[1] - a[1]}" for a, b in zip(pts, pts[1:])]
            parts.append(f"M{pts[0][0]} {pts[0][1]}l" + " ".join(rel) + "z")
    return "".join(parts)


# --- SVG assembly ------------------------------------------------------------
def svg_open(label):
    return (f'<figure class="worldmap"><svg viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="{escape(label)}" xmlns="http://www.w3.org/2000/svg">')


def base_layer(countries, values=None, tip=None, bins=None):
    out = []
    for name, polys in countries.items():
        d = path_d(polys)
        if not d:
            continue
        v = (values or {}).get(name)
        if v:
            level = sum(v >= b for b in bins)
            t = f"<title>{escape(tip(name, v))}</title>"
            out.append(f'<path class="c on l{level}" d="{d}">{t}</path>')
            # Very small countries (e.g. Singapore, Mauritius) get a ring so they can be seen
            xs, ys = zip(*(project(lon, lat) for poly in polys for r in poly for lon, lat in r))
            if max(xs) - min(xs) < 5 and max(ys) - min(ys) < 5:
                cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
                out.append(f'<circle class="c on l{level} tiny" cx="{cx:.1f}" cy="{cy:.1f}" r="4">{t}</circle>')
        else:
            out.append(f'<path class="c" d="{d}"/>')
    return "".join(out)


def legend(bins, unit):
    labels = []
    for i, lo in enumerate(bins):
        hi = bins[i + 1] - 1 if i + 1 < len(bins) else None
        txt = f"{lo}" if hi == lo else (f"{lo}–{hi}" if hi else f"{lo}+")
        labels.append(f'<span><i class="l{i + 1}"></i>{txt}</span>')
    return f'<figcaption class="map-legend">{"".join(labels)} <em>{unit}</em></figcaption>'


def write(path, html):
    with open(path, "w") as f:
        f.write("```{=html}\n" + html + "\n```\n")
    print(f"wrote {path} ({len(html) // 1024} KB)")


def main():
    countries = load_countries("_data/countries-50m.json")
    ne = lambda c: NE_NAME.get(c, c)

    # Co-author places
    places = list(csv.DictReader(open("_data/coauthor_places.csv")))
    by_city = defaultdict(list)
    per_country = defaultdict(int)
    for r in places:
        by_city[(r["city"], r["country"], float(r["lat"]), float(r["lon"]))].append(r)
        per_country[ne(r["country"])] += int(r["coauthors"])
    base = base_layer(countries)
    dots = []
    for (city, country, lat, lon), rs in sorted(by_city.items(), key=lambda kv: -sum(int(r["coauthors"]) for r in kv[1])):
        k = sum(int(r["coauthors"]) for r in rs)
        x, y = project(lon, lat)
        rad = 3 + 1.6 * math.sqrt(k - 1)
        insts = "; ".join(f'{r["institution"]} ({r["coauthors"]})' for r in rs)
        tip = f"{city}, {country}: {k} co-author{'s' if k > 1 else ''}. {insts}"
        dots.append(f'<circle class="dot" cx="{x:.1f}" cy="{y:.1f}" r="{rad:.1f}"><title>{escape(tip)}</title></circle>')
    html = (svg_open("World map with one dot for each city where my co-authors' institutions are based")
            + base + "".join(dots) + "</svg>"
            + '<figcaption class="map-legend">Dot size grows with the number of co-authors in that city. Hover or tap a dot for the institutions.</figcaption></figure>')
    write("publications/_map-coauthor-places.md", html)

    bins = [1, 3, 6, 11, 21]
    html = (svg_open("World map shading the countries where my co-authors are based")
            + base_layer(countries, per_country, lambda n, v: f"{n}: {v} co-author{'s' if v > 1 else ''}", bins)
            + "</svg>" + legend(bins, "co-authors") + "</figure>")
    write("publications/_map-coauthor-countries.md", html)

    # Talks, seminars and courses
    talks = json.load(open("_data/talk_countries.json"))
    kinds = [("invited", "invited talk"), ("seminars", "seminar"), ("courses", "course")]
    detail = defaultdict(dict)
    for key, _ in kinds:
        for c, v in talks[key][1].items():
            detail[ne(c)][key] = v
    totals = {c: sum(v.values()) for c, v in detail.items()}

    def tip(name, v):
        bits = [f"{detail[name][k]} {lab}{'s' if detail[name][k] > 1 else ''}" for k, lab in kinds if detail[name].get(k)]
        return f"{name}: " + ", ".join(bits)

    bins = [1, 2, 4, 8, 20]
    html = (svg_open("World map shading the countries where I have given invited talks, seminars and courses")
            + base_layer(countries, totals, tip, bins)
            + "</svg>" + legend(bins, "invited talks, seminars and courses") + "</figure>")
    write("_map-talk-countries.md", html)


if __name__ == "__main__":
    main()
