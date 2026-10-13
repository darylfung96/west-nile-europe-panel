#!/usr/bin/env python3
"""Download ERA5-Land daily statistics into ``data/raw/era5/`` (cached, resumable).

One file per (variable, daily statistic). Re-running skips files already on disk,
so a queue that takes an hour costs nothing on a second attempt. The aggregation
step is ``scripts/build_italy_climate.py``.

Usage:
    .venv/bin/python scripts/fetch_era5_land.py --year 2024                 # everything
    .venv/bin/python scripts/fetch_era5_land.py --variable 2m_temperature   # one variable
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv import climate  # noqa: E402

CACHE_DIR = ROOT / "data/raw/era5"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year", type=int, default=2024)
    parser.add_argument("--variable", help="limit to one ERA5-Land variable")
    parser.add_argument("--statistic", help="limit to one daily statistic")
    parser.add_argument("--area", help="north,west,south,east (default: Italy)")
    args = parser.parse_args()

    area = [float(v) for v in args.area.split(",")] if args.area else climate.ITALY_AREA
    pairs = [
        (variable, statistic)
        for variable, statistic in climate.WANTED
        if (args.variable is None or variable == args.variable)
        and (args.statistic is None or statistic == args.statistic)
    ]
    if not pairs:
        raise SystemExit("no matching variable/statistic pair")

    for variable, statistic in pairs:
        target = CACHE_DIR / f"{variable}_{statistic}_{args.year}.nc"
        started = time.time()
        climate.download_daily(variable, statistic, args.year, area, target)
        size = target.stat().st_size if target.exists() else 0
        print(f"done {target.name} in {time.time() - started:.0f}s ({size:,} bytes)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
