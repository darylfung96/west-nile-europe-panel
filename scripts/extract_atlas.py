#!/usr/bin/env python3
"""Extract ECDC's own weekly WNV snapshots from the Atlas REST API.

What the API actually holds (verified 2026-10-13, correcting an earlier note that
said "one dataset per week for 2015-2020"):

* ``<year>-W<week>.WNF.WEEKLY`` — 117 datasets, **2016-W41 to 2020-W49** plus
  ``CURRENT.WNF.WEEKLY``. Each dated one is the picture *as of that week* and
  carries the season's series back to its first reported week, so consecutive
  snapshots measure the revision process. This is the official counterpart of
  the weekly-report vintages in ``data/raw/ecdc_weekly/``.
* The **schema changes with the era**: the 2016-2017 snapshots publish
  ``ALL.AFFECTEDAREAS...`` under the ``All seasons`` population, while the later
  ones publish case counts under ``Current season``. So measures and populations
  are read per dataset rather than assumed.
* The 2015-2016 era datasets (``<year>-W<week>.WNF``, 42 of them) and the single
  yearly dataset are **empty shells** — no measures, header-only export.
* No 2011-2014 datasets exist; the official snapshot record starts in 2016.

Raw exports and the per-dataset measure catalogue land in ``data/raw/ecdc_atlas/``
(resumable: existing files are skipped), the tidy table in
``data/interim/atlas_long.csv``.

Usage:
    .venv/bin/python scripts/extract_atlas.py                # everything (long)
    .venv/bin/python scripts/extract_atlas.py --limit 4      # smoke test
    .venv/bin/python scripts/extract_atlas.py --parse-only   # rebuild the table
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data/raw/ecdc_atlas"
TABLE_PATH = ROOT / "data/interim/atlas_long.csv"
CATALOGUE_PATH = RAW_DIR / "measures.json"

BASE = "https://atlas.ecdc.europa.eu/public/AtlasService/rest"
USER_AGENT = "Mozilla/5.0 (compatible; wnv-europe research extractor; +local)"
HEALTH_TOPIC_ID = 60
GEO_LEVEL = 1  # subnational unit (NUTS3/GAUL)
TIME_UNIT = "W"

REQUEST_DELAY = 1.0
RETRIES = 4


def _get(path: str, params: dict | None = None, timeout: int = 300) -> bytes:
    url = f"{BASE}/{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    last_error: Exception | None = None
    for attempt in range(RETRIES):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            last_error = exc
            wait = 2**attempt
            print(f"    retry {attempt + 1}/{RETRIES} after {wait}s ({str(exc)[:60]})", flush=True)
            time.sleep(wait)
    raise SystemExit(f"giving up on {url}: {last_error}")


# ------------------------------------------------------------------ discovery


def list_datasets() -> tuple[list[dict], list[dict]]:
    """(usable weekly datasets, catalogue-only empty datasets)."""
    payload = json.loads(_get("GetDatasets"))
    wnf = [d for d in payload["Datasets"] if "WNF" in str(d.get("Code", ""))]
    usable = sorted((d for d in wnf if str(d["Code"]).endswith(".WEEKLY")), key=lambda d: d["Code"])
    empty = [d for d in wnf if not str(d["Code"]).endswith(".WEEKLY")]
    return usable, empty


def populations(dataset: dict) -> list[str]:
    params = {"healthtopicId": HEALTH_TOPIC_ID, "datasetId": dataset["Id"]}
    payload = json.loads(_get("GetPopulationsForHealthTopicAndDataset", params))
    items = payload.get("Populations") or payload.get("PopulationsList") or []
    names = [p.get("Mnemonic") or p.get("Label") for p in items]
    return [n for n in names if n]


def measures(dataset: dict, population: str) -> list[dict]:
    params = {
        "healthtopicId": HEALTH_TOPIC_ID,
        "datasetId": dataset["Id"],
        "measurePopulation": population,
    }
    payload = json.loads(_get("GetIndicatorMeasuresForHealthTopicDatasetAndPopulation", params))
    items = payload.get("IndicatorMeasures") or payload.get("Measures") or []
    return [
        {"id": m.get("Id"), "code": m.get("Code"), "label": m.get("Label"), "unit": m.get("Unit")}
        for m in items
        if m.get("Id")
    ]


# ------------------------------------------------------------------- download


def _slug(text: str) -> str:
    return text.lower().replace(" ", "-")


def export_snapshot(dataset: dict, population: str, measure_ids: list[int]) -> Path | None:
    if not measure_ids:
        return None
    target = RAW_DIR / f"atlas_{dataset['Code']}__{_slug(population)}.csv"
    if target.exists() and target.stat().st_size > 0:
        return target
    params = {
        "healthTopicId": HEALTH_TOPIC_ID,
        "datasetId": dataset["Id"],
        "measurePopulation": population,
        "measureIds": ",".join(str(i) for i in measure_ids),
        "measureTypes": "I,Q",
        "timeCodes": "",
        "geoCodes": "",
        "geoLevel": GEO_LEVEL,
        "timeUnit": TIME_UNIT,
        "downloadTokenId": "westnile",
    }
    payload = _get("GetMeasuresResultsExportFile", params)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    return target


def harvest(limit: int | None = None) -> None:
    usable, empty = list_datasets()
    print(f"WNF datasets: {len(usable)} weekly, {len(empty)} empty shells")
    catalogue: dict[str, dict] = {}
    if CATALOGUE_PATH.exists():
        catalogue = json.loads(CATALOGUE_PATH.read_text())

    done = 0
    for index, dataset in enumerate(usable, start=1):
        if limit and done >= limit:
            break
        code = dataset["Code"]
        entry = catalogue.setdefault(code, {"id": dataset["Id"], "populations": {}})
        for population in populations(dataset):
            if population not in entry["populations"]:
                entry["populations"][population] = measures(dataset, population)
                time.sleep(REQUEST_DELAY)
            found = entry["populations"][population]
            before = set(RAW_DIR.glob(f"atlas_{code}__*.csv"))
            target = export_snapshot(dataset, population, [m["id"] for m in found])
            if target and target not in before:
                time.sleep(REQUEST_DELAY)
            rows = 0
            if target:
                rows = max(0, len(target.read_text(encoding="utf-8-sig", errors="replace").splitlines()) - 1)
            print(
                f"  [{index}/{len(usable)}] {code:24s} {population:15s} "
                f"measures={len(found):2d} rows={rows}",
                flush=True,
            )
        done += 1
        CATALOGUE_PATH.write_text(json.dumps(catalogue, indent=2, sort_keys=True))

    write_manifest(usable, empty, catalogue)


# ---------------------------------------------------------------------- parse


def parse_all(paths: list[Path]) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(paths):
        name = path.stem.replace("atlas_", "")
        code, _, population_slug = name.partition("__")
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        reader = csv.reader(io.StringIO(text))
        try:
            header = next(reader)
        except StopIteration:
            continue
        if header[:3] != ["HealthTopic", "Population", "Indicator"]:
            print(f"  unexpected header in {path.name}: {header[:3]}", file=sys.stderr)
            continue
        for row in reader:
            if len(row) < 9:
                continue
            rows.append(
                {
                    "snapshot": code,
                    "snapshot_week": code.split(".")[0],
                    "population": row[1],
                    "indicator": row[2],
                    "unit": row[3],
                    "time": row[4],
                    "region_code": row[5],
                    "region_name": row[6],
                    "num_value": row[7],
                    "txt_value": row[8],
                }
            )
    return rows


def write_table(rows: list[dict]) -> None:
    fields = ["snapshot", "snapshot_week", "population", "indicator", "unit", "time",
              "region_code", "region_name", "num_value", "txt_value"]
    TABLE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with TABLE_PATH.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"  wrote {TABLE_PATH.relative_to(ROOT)} ({len(rows):,} rows)")


def write_manifest(usable: list[dict], empty: list[dict], catalogue: dict) -> None:
    weeks = [d["Code"] for d in usable]
    indicators: dict[str, int] = {}
    for entry in catalogue.values():
        for found in entry.get("populations", {}).values():
            for measure in found:
                indicators[measure["code"]] = indicators.get(measure["code"], 0) + 1
    lines = "\n".join(f"| `{code}` | {count} |" for code, count in sorted(indicators.items()))
    manifest = f"""# ECDC Atlas — retrieval provenance

Written by [`../../scripts/extract_atlas.py`](../../scripts/extract_atlas.py)
on {time.strftime('%Y-%m-%d')}.

- Source: `{BASE}/GetMeasuresResultsExportFile`, health topic {HEALTH_TOPIC_ID}
  (West Nile virus infection), `geoLevel={GEO_LEVEL}` (NUTS3/GAUL), `timeUnit={TIME_UNIT}`.
  Measures and populations are read per dataset because the schema changed over time;
  the per-dataset catalogue is in `measures.json`.
- Weekly snapshots: **{len(usable)}** ({weeks[0]} → {weeks[-1]}), each the picture
  as of that week, carrying the season's series back to its first reported week.
- **Empty in the catalogue** ({len(empty)} datasets, no measures, header-only
  export): the 2015–2016 era `*.WNF` family and the yearly dataset.
- No 2011–2014 datasets exist.

## Indicators seen across the snapshots

| Indicator | Snapshots |
|---|---|
{lines}
"""
    (RAW_DIR / "MANIFEST.md").write_text(manifest)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=int, help="stop after this many snapshots (smoke test)")
    parser.add_argument("--parse-only", action="store_true", help="rebuild the tidy table from local files")
    args = parser.parse_args()

    if not args.parse_only:
        harvest(limit=args.limit)

    files = sorted(RAW_DIR.glob("atlas_*.csv"))
    rows = parse_all(files)
    write_table(rows)
    usable, empty = list_datasets()
    catalogue = json.loads(CATALOGUE_PATH.read_text()) if CATALOGUE_PATH.exists() else {}
    write_manifest(usable, empty, catalogue)
    print(f"  files: {len(files)} | rows: {len(rows):,} | snapshots with rows: "
          f"{len({r['snapshot'] for r in rows})}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
