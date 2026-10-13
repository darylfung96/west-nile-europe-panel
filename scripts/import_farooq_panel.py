#!/usr/bin/env python3
"""Import the Farooq & Semenza spatial-diffusion panel into tidy interim tables.

The published file is a **time-to-first-invasion survival dataset**, not a case
panel: a region contributes one row per year *until its first invasion*, so its
annual case series stops the year cases start. Reading it as a case panel
produces nonsense (18 years of Europe summing to 1,238 cases) — the codebook is
explicit that `wnf_sum` is the region's cases *in that year* and that rows end
at the event.

Two tables come out:

    data/interim/farooq_invasions.csv       323 first invasions, with the count
                                            reported in the invasion year
    data/interim/farooq_region_history.csv  one row per region: first-invasion
                                            year (2006-2024), the count then, and
                                            the climate means over its years at
                                            risk

Usage:
    .venv/bin/python scripts/import_farooq_panel.py
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "farooq_semenza" / "WNV_SurvivalDataset_withBalkans.csv"
INTERIM = ROOT / "data" / "interim"

#: Rows in the file as published, for a loud sanity check on the source.
EXPECTED_ROWS = 16_998
EXPECTED_REGIONS = 1_084
EXPECTED_EVENTS = 323


def number(value: str):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def load(path: Path) -> list[dict]:
    rows = list(csv.DictReader(path.open()))
    if len(rows) != EXPECTED_ROWS:
        raise SystemExit(f"expected {EXPECTED_ROWS} rows, found {len(rows):,} — source changed?")
    events = sum(1 for r in rows if r["event"] == "1")
    if events != EXPECTED_EVENTS:
        raise SystemExit(f"expected {EXPECTED_EVENTS} first invasions, found {events}")
    regions = {r["NUTS_ID"] for r in rows}
    if len(regions) != EXPECTED_REGIONS:
        raise SystemExit(f"expected {EXPECTED_REGIONS} regions, found {len(regions)}")
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=RAW)
    args = parser.parse_args()

    rows = load(args.input)
    print(f"{len(rows):,} region-years, {len({r['NUTS_ID'] for r in rows}):,} regions, "
          f"{sum(1 for r in rows if r['event'] == '1')} first invasions")

    invasions = [
        {
            "region": r["NUTS_ID"],
            "country": r["CNTR_CODE"],
            "region_name": r["NUTS_NAME"],
            "first_invasion_year": int(r["year"]),
            "cases_invasion_year": int(float(r["wnf_sum"])),
        }
        for r in rows
        if r["event"] == "1"
    ]
    invasions.sort(key=lambda r: (r["first_invasion_year"], r["region"]))
    invasion_path = INTERIM / "farooq_invasions.csv"
    with invasion_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(invasions[0]))
        writer.writeheader()
        writer.writerows(invasions)
    print(f"  wrote {invasion_path.name} ({len(invasions)} rows)")

    # Region history: one row per region, with the years at risk summarised.
    history: dict[str, dict] = {}
    for r in rows:
        code = r["NUTS_ID"]
        entry = history.setdefault(
            code,
            {
                "region": code,
                "country": r["CNTR_CODE"],
                "region_name": r["NUTS_NAME"],
                "first_invasion_year": "",
                "cases_invasion_year": "",
                "years_at_risk": 0,
                "last_year_at_risk": 0,
                "urban_type": r["URBN_TYPE"],
                "_tas": [],
                "_hurs": [],
                "_pr": [],
            },
        )
        entry["years_at_risk"] += 1
        entry["last_year_at_risk"] = max(entry["last_year_at_risk"], int(r["year"]))
        for source, key in (("tas", "_tas"), ("hurs", "_hurs"), ("pr", "_pr")):
            value = number(r[source])
            if value is not None:
                entry[key].append(value)
        if r["event"] == "1":
            entry["first_invasion_year"] = int(r["year"])
            entry["cases_invasion_year"] = int(float(r["wnf_sum"]))

    for entry in history.values():
        for key, column in (("_tas", "tas_mean"), ("_hurs", "hurs_mean"), ("_pr", "pr_mean")):
            values = entry.pop(key)
            entry[column] = round(statistics.fmean(values), 4) if values else ""

    history_path = INTERIM / "farooq_region_history.csv"
    fields = ["region", "country", "region_name", "first_invasion_year", "cases_invasion_year",
              "years_at_risk", "last_year_at_risk", "urban_type", "tas_mean", "hurs_mean", "pr_mean"]
    with history_path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for code in sorted(history):
            writer.writerow(history[code])
    invaded = sum(1 for entry in history.values() if entry["first_invasion_year"] != "")
    print(f"  wrote {history_path.name} ({len(history)} rows, {invaded} ever invaded by 2024)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
