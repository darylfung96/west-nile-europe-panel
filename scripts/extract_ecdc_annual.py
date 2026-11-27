#!/usr/bin/env python3
"""Normalise ECDC's annual regional tables for 2021-2023.

The raw files in ``data/raw/ecdc_annual/`` are ECDC's season tables as
published: two xlsx workbooks (2021, 2023) and one CSV (2022). They carry the
region code (NUTS3, or GAUL1 for Serbia, or a country code where ECDC published
no regional detail), the first reported case date, total human cases and
confirmed human cases. This script turns them into one long table so the
season-level panel can use a single schema.

Usage:
    .venv/bin/python scripts/extract_ecdc_annual.py
    .venv/bin/python scripts/extract_ecdc_annual.py --input data/raw/ecdc_annual \
        --output data/interim/ecdc_annual_long.csv
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from wnv.annual import parse_annual_dir, write_csv  # noqa: E402

RAW_DIR = REPO_ROOT / "data/raw/ecdc_annual"
OUT_PATH = REPO_ROOT / "data/interim/ecdc_annual_long.csv"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=RAW_DIR)
    parser.add_argument("--output", type=Path, default=OUT_PATH)
    args = parser.parse_args()

    rows = parse_annual_dir(args.input)
    write_csv(rows, args.output)

    by_season: dict[str, list[dict]] = {}
    for row in rows:
        by_season.setdefault(str(row["season"]), []).append(row)
    print(f"wrote {len(rows)} rows to {args.output}")
    for season, season_rows in sorted(by_season.items()):
        levels = Counter(str(row["level"]) for row in season_rows)
        cases = sum(
            int(row["cases_total"])
            for row in season_rows
            if isinstance(row["cases_total"], int)
        )
        print(
            f"  {season}: {len(season_rows)} regions, {cases} cases; "
            + ", ".join(f"{level}={count}" for level, count in sorted(levels.items()))
        )


if __name__ == "__main__":
    main()
