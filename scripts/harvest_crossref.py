#!/usr/bin/env python3
"""Harvest candidate references from Crossref, one query per block.

Writes a candidate table: every hit, with the query and block that produced it.
The harvest is deliberately over-inclusive. A human then picks one row per
claim; the ledger records which, and `check_bibliography.py` verifies the DOI.

    python scripts/harvest_crossref.py            # writes candidates
    python scripts/harvest_crossref.py --resume   # keeps existing rows
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.crossref.org/works"
FIELDS = "DOI,title,author,issued,container-title,volume,page,type"
UA = "wnv-programme/1.0 (mailto:noreply@example.org)"
OUT = Path(__file__).resolve().parents[1] / "papers" / "paper-1-data-panel" / "candidates.csv"

# Block -> queries. The block names match the ledger's `block` field.
QUERIES: dict[str, list[str]] = {
    "wnv-europe": [
        "West Nile virus Europe epidemiology review",
        "West Nile virus Europe emergence drivers",
        "West Nile virus European Union surveillance annual",
        "West Nile virus Italy epidemiology",
        "West Nile virus Greece outbreak",
        "West Nile virus Romania history",
        "West Nile virus Germany emergence",
        "West Nile virus Spain epidemiology",
        "West Nile virus Serbia Croatia Balkans",
        "West Nile virus human cases Europe trend",
        "West Nile virus neuroinvasive disease Europe",
        "West Nile virus lineage 2 Europe",
        "West Nile virus Europe 2018 record season",
        "West Nile virus Europe 2024 season",
        "West Nile virus Europe one health surveillance",
        "West Nile virus Europe blood safety screening",
        "West Nile virus Europe equine outbreak",
        "West Nile virus Europe birds surveillance",
        "West Nile virus Europe case fatality",
        "West Nile virus Europe age risk",
        "West Nile virus Europe economic burden",
        "West Nile virus Europe vector surveillance",
        "West Nile virus Europe NUTS region",
        "West Nile virus Europe mapping risk",
        "West Nile virus Europe first autochthonous",
        "West Nile virus Europe imported case",
    ],
    "climate-vector": [
        "West Nile virus spring temperature Europe",
        "climate change West Nile virus Europe projections",
        "West Nile virus temperature mosquito extrinsic incubation",
        "West Nile virus drought precipitation",
        "West Nile virus land surface phenology NDVI",
        "Culex pipiens ecology Europe temperature",
        "West Nile virus vector abundance climate",
        "West Nile virus seasonal transmission window",
    ],
    "land-water": [
        "West Nile virus land cover land use Europe",
        "West Nile virus wetland rice field irrigation",
        "West Nile virus urban land cover risk",
        "West Nile virus surface water remote sensing",
        "West Nile virus irrigation California",
        "West Nile virus habitat suitability mapping Europe",
    ],
    "surveillance": [
        "West Nile virus under-reporting surveillance under-ascertainment",
        "notifiable disease under-reporting Europe surveillance",
        "West Nile virus case definition surveillance sensitivity",
        "West Nile virus asymptomatic infection proportion",
        "surveillance data completeness Europe infectious disease",
        "reporting delay infectious disease surveillance",
    ],
    "transfer": [
        "transferability spatial model infectious disease",
        "domain shift machine learning epidemiology",
        "leave-one-country-out validation ecological model",
        "spatial cross-validation species distribution model",
        "model transportability prediction healthcare",
        "external validation prediction model epidemiology",
    ],
    "count-models": [
        "hurdle model count data zero inflation",
        "negative binomial regression overdispersion",
        "zero-inflated Poisson regression comparison",
        "Poisson deviance scoring rule",
        "count regression disease incidence",
    ],
    "ml-epi": [
        "machine learning infectious disease forecasting",
        "gradient boosting epidemiology prediction",
        "random forest West Nile virus",
        "machine learning mosquito borne disease Europe",
        "interpretable machine learning public health",
    ],
    "reproducibility": [
        "FAIR data principles",
        "data descriptor scientific data reuse",
        "reproducible research computational",
        "open data infectious disease surveillance Europe",
    ],
}


def query(text: str, rows: int = 5) -> list[dict]:
    params = urllib.parse.urlencode({
        "query.bibliographic": text, "rows": rows, "select": FIELDS,
    })
    request = urllib.request.Request(f"{API}?{params}", headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)["message"]["items"]


def row_for(block: str, text: str, item: dict) -> dict:
    authors = item.get("author") or []
    first = authors[0].get("family", "") if authors else ""
    given = authors[0].get("given", "") if authors else ""
    year = (item.get("issued", {}).get("date-parts") or [[None]])[0][0]
    return {
        "block": block,
        "query": text,
        "doi": item.get("DOI", ""),
        "year": year or "",
        "first_author": first,
        "given": given,
        "title": (item.get("title") or [""])[0],
        "journal": (item.get("container-title") or [""])[0],
        "volume": item.get("volume", ""),
        "pages": item.get("page", ""),
        "type": item.get("type", ""),
        "n_authors": len(authors),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", action="store_true", help="keep the existing rows")
    ap.add_argument("--sleep", type=float, default=1.6)
    args = ap.parse_args()

    seen: set[str] = set()
    rows: list[dict] = []
    if args.resume and OUT.exists():
        import csv
        with OUT.open() as fh:
            rows = list(csv.DictReader(fh))
        seen = {r["doi"] for r in rows}
        print(f"resuming with {len(rows)} rows")

    for block, queries in QUERIES.items():
        for text in queries:
            try:
                items = query(text)
            except Exception as exc:  # noqa: BLE001 - a failed query must not stop the run
                print(f"  {block}: {text[:40]!r} failed: {exc}", file=sys.stderr)
                time.sleep(args.sleep * 3)
                continue
            added = 0
            for item in items:
                row = row_for(block, text, item)
                if not row["doi"] or row["doi"] in seen:
                    continue
                seen.add(row["doi"])
                rows.append(row)
                added += 1
            print(f"  {block:<15} +{added:<2} {text[:56]}")
            time.sleep(args.sleep)

    import csv
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {OUT.relative_to(OUT.parents[2])} ({len(rows)} candidates)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
