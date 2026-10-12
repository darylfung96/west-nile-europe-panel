#!/usr/bin/env python3
"""Extract every archived ECDC weekly vintage into one long CSV.

Reads each ``*.html`` vintage in the input directory (ignoring ``*.plain.html``
renderings), parses the embedded dataset, and writes one row per
(vintage, region) so that revisions between vintages can be compared directly.

Example::

    python3 scripts/extract_vintages.py \
        --input data/raw/ecdc_weekly \
        --output data/interim/vintages_long.csv
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from wnv.vintages import parse_vintage_html  # noqa: E402

FIELDNAMES = [
    "vintage_date",
    "source_file",
    "country",
    "place_code",
    "region",
    "newly_affected",
    "probable_cases",
    "confirmed_cases",
    "total_cases",
]


def vintage_date(path: Path) -> str:
    """Derive the as-of date from a filename like ``vintage_2025-08-07.html``."""
    return path.stem.replace("vintage_", "")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=REPO_ROOT / "data/raw/ecdc_weekly")
    parser.add_argument("--output", type=Path, default=REPO_ROOT / "data/interim/vintages_long.csv")
    args = parser.parse_args()

    files = sorted(p for p in args.input.glob("*.html") if not p.name.endswith(".plain.html"))
    if not files:
        print(f"no vintage HTML files found in {args.input}", file=sys.stderr)
        return 1

    parsed = 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        for path in files:
            try:
                vintage = parse_vintage_html(path.read_text(encoding="utf-8", errors="replace"), source=path.name)
            except Exception as exc:  # noqa: BLE001 - fail loudly, keep going
                print(f"WARNING: could not parse {path.name}: {exc}", file=sys.stderr)
                continue
            date = vintage_date(path)
            for row in vintage.rows:
                writer.writerow({"vintage_date": date, "source_file": path.name, **row})
            parsed += 1
            print(f"{date}: {vintage.n_regions:>4} regions  columns={list(vintage.columns)}")

    print(f"parsed {parsed}/{len(files)} vintages -> {args.output}")
    return 0 if parsed else 1


if __name__ == "__main__":
    raise SystemExit(main())
