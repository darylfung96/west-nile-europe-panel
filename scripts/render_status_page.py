#!/usr/bin/env python3
"""Refresh the meeting page's data-driven parts from the project's own files.

`papers/paper-1-data-panel/status.html` keeps its prose and numbers in a hand-edited
DATA block; two sections are generated instead, because they must agree with the
data rather than with memory:

  <!-- MAP:START/END -->      a map of Italy's NUTS3 regions, shaded by outcome
  <!-- SAMPLE:START/END -->   twelve real rows from the slice, formatted for reading

Both come from the files the programme actually produced:

  data/interim/italy_2024_slice.csv                    the joined panel
  data/raw/gisco/NUTS_RG_01M_2021_4326_LEVL_3.geojson  boundaries

Run after any rebuild of the slice:

    .venv/bin/python scripts/render_status_page.py
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SLICE = ROOT / "data/interim/italy_2024_slice.csv"
NUTS = ROOT / "data/raw/gisco/NUTS_RG_01M_2021_4326_LEVL_3.geojson"
PAGE = ROOT / "papers/paper-1-data-panel/status.html"

WIDTH, HEIGHT = 620, 760
PAD = 10
AFFECTED = "#2f7d4f"
UNAFFECTED = "#e4e7e4"
BORDER = "#ffffff"


def load_rows() -> list[dict]:
    with SLICE.open() as handle:
        return list(csv.DictReader(handle))


def project(lon: float, lat: float, bounds: tuple[float, float, float, float]) -> tuple[float, float]:
    """Equirectangular with a longitude squeeze, which is plenty at Italy's size."""
    lon0, lat0, span_x, span_y = bounds
    x = (lon - lon0) * math.cos(math.radians(42.0)) / span_x * (WIDTH - 2 * PAD) + PAD
    y = (1 - (lat - lat0) / span_y) * (HEIGHT - 2 * PAD) + PAD
    return x, y


def ring_to_path(ring: list[list[float]], bounds) -> str:
    points = [project(lon, lat, bounds) for lon, lat in ring]
    if len(points) < 3:
        return ""
    head = f"M{points[0][0]:.1f},{points[0][1]:.1f}"
    body = "".join(f"L{x:.1f},{y:.1f}" for x, y in points[1:])
    return head + body + "Z"


def build_map(rows: list[dict]) -> str:
    features = []
    with NUTS.open() as handle:
        for feature in json.load(handle)["features"]:
            props = feature["properties"]
            if props.get("LEVL_CODE") == 3 and str(props.get("NUTS_ID", "")).startswith("IT"):
                features.append(feature)

    lons, lats = [], []
    for feature in features:
        geometry = feature["geometry"]
        parts = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for polygon in parts:
            for ring in polygon:
                lons.extend(p[0] for p in ring)
                lats.extend(p[1] for p in ring)
    bounds = (min(lons), min(lats), max(lons) - min(lons), max(lats) - min(lats))

    try:  # proper simplification when shapely is available (panel extras)
        from shapely.geometry import shape

        tolerance = 0.006
    except Exception:  # pragma: no cover - fallback keeps the page renderable
        tolerance = 0.0

    outcome = {r["code"]: r for r in rows}
    paths = []
    for feature in sorted(features, key=lambda f: f["properties"].get("NUTS_ID", "")):
        code = feature["properties"]["NUTS_ID"]
        name = outcome.get(code, {}).get("name") or feature["properties"].get("NAME_LATN", code)
        affected = outcome.get(code, {}).get("affected") == "1"
        polygons = []
        if tolerance:
            geometry = shape(feature["geometry"]).simplify(tolerance, preserve_topology=True)
            polygons = list(geometry.geoms) if geometry.geom_type == "MultiPolygon" else [geometry]
            parts = [list(polygon.exterior.coords) for polygon in polygons]
        else:
            raw = feature["geometry"]["coordinates"]
            parts = [ring for polygon in raw for ring in polygon]

        d = " ".join(ring_to_path([list(p) for p in part], bounds) for part in parts)
        fill = AFFECTED if affected else UNAFFECTED
        state = "reported at least one case in 2024" if affected else "no case reported in 2024"
        when = f", first reported {outcome[code]['first_reported']}" if affected and outcome.get(code, {}).get("first_reported") else ""
        paths.append(f'<path d="{d}" fill="{fill}" stroke="{BORDER}" stroke-width="0.6">'
                     f"<title>{name} ({code}): {state}{when}</title></path>")

    return (f'<svg viewBox="0 0 {WIDTH} {HEIGHT}" role="img" '
            f'aria-label="Italian regions, those that reported a case in 2024 shaded" '
            f'style="width:100%;max-width:420px;height:auto;display:block;margin:0 auto">'
            + "".join(paths) + "</svg>")


def build_data_block(rows: list[dict]) -> str:
    """Every row and every column, embedded as JSON so the page can show it all.

    The file is about a hundred rows wide and forty columns deep, so shipping it
    whole is cheap and makes the page a real mirror of the dataset rather than a
    sample of it.
    """
    return "<script>\nconst ROWS = " + json.dumps(rows, ensure_ascii=False) + ";\n</script>"


def build_sample(rows: list[dict]) -> str:
    affected = sorted([r for r in rows if r["affected"] == "1"],
                      key=lambda r: r["first_reported"])[:7]
    lake = sorted([r for r in rows if r["code"] in ("ITC47", "ITC42", "ITH51")], key=lambda r: r["code"])
    quiet = sorted([r for r in rows if r["affected"] == "0"],
                   key=lambda r: float(r["elderly_fraction"]), reverse=True)[:3]
    chosen = affected + lake + quiet

    def pct(value: str) -> str:
        return f"{float(value) * 100:.0f}%"

    def num(value: str) -> str:
        return f"{int(float(value)):,}"

    def mm(value: str) -> str:
        return f"{float(value):.0f}"

    def small_pct(value: str) -> str:
        # one decimal: a region with almost no standing water would otherwise read as "0%"
        return f"{float(value) * 100:.1f}%"

    body = []
    for row in chosen:
        outcome = ("yes" if row["affected"] == "1" else "no")
        body.append(
            "<tr>"
            f'<td><code>{row["code"]}</code></td><td>{row["name"]}</td>'
            f'<td class="n">{num(row["population"])}</td>'
            f'<td class="n">{pct(row["elderly_fraction"])}</td>'
            f'<td class="n">{pct(row["lc_agriculture_fraction"])}</td>'
            f'<td class="n">{mm(row["spring_precip_sum"])} mm</td>'
            f'<td class="n">{small_pct(row["summer_wet_fraction"])}</td>'
            f'<td>{"<b>yes</b>" if outcome == "yes" else "no"}</td>'
            f'<td class="n">{row["first_reported"] or "—"}</td>'
            "</tr>")
    return (
        '<table><tr><th>Code</th><th>Region</th><th>People</th><th>Aged 65+</th>'
        '<th>Farmed</th><th>Spring rain</th><th>Summer water</th><th>Cases?</th>'
        '<th>First reported</th></tr>' + "".join(body) + "</table>")


def inject(text: str, marker: str, payload: str) -> str:
    start = text.index(f"<!-- {marker}:START -->") + len(f"<!-- {marker}:START -->")
    end = text.index(f"<!-- {marker}:END -->")
    return text[:start] + "\n" + payload + "\n" + text[end:]


def main() -> int:
    rows = load_rows()
    affected = sum(1 for r in rows if r["affected"] == "1")
    page = PAGE.read_text()
    page = inject(page, "MAP", build_map(rows))
    page = inject(page, "DATA", build_data_block(rows))
    page = page.replace("{{REGIONS}}", str(len(rows))).replace("{{COLUMNS}}", "38") \
               .replace("{{AFFECTED}}", str(affected)) \
               .replace("{{AFFECTED_PCT}}", f"{100 * affected / len(rows):.0f}")
    PAGE.write_text(page)
    print(f"status.html refreshed from {len(rows)} regions, {affected} affected")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
