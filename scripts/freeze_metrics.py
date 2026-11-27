"""Refresh the frozen metrics fixture from a scored run.

`tests/fixtures/hurdle_metrics_frozen.csv` is the reference every number in the
paper is checked against: `tests/test_numbers.py` reads it to decide whether a
quoted value was computed somewhere, and `scripts/run_sensitivity.py` to decide
whether the variant harness reproduces the headline model.

It is therefore the wrong thing to overwrite casually. It is refreshed only when
a deliberate model change is made, and this script exists so that act is one
command with a visible diff rather than a hand copy:

    PYTHONPATH=src .venv/bin/python scripts/freeze_metrics.py --reason "..."

The reason is prepended to a changelog kept beside the fixture, so a reader of a
later diff can find out why the reference moved. `--check` reports whether the
fixture still matches the live metrics file.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
LIVE = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_metrics.csv"
FIXTURE = ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv"
CHANGELOG = ROOT / "tests" / "fixtures" / "hurdle_metrics_CHANGELOG.md"

KEEP = ["model", "variant", "metric", "view", "year", "value", "n",
        "data_hash", "code_hash"]


def digest(frame: pd.DataFrame) -> str:
    """Fingerprint of the table's content, at the precision the file stores.

    Hashing the CSV text would make the fingerprint depend on float formatting, so
    a re-read fixture would never match the live table. Values are rounded before
    hashing for the same reason.
    """
    frame = frame[KEEP].copy()
    frame["value"] = frame["value"].astype(float).round(6)
    payload = frame.to_csv(index=False).encode()
    return hashlib.sha256(payload).hexdigest()[:16]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="report whether the fixture matches the live metrics")
    ap.add_argument("--reason", help="why the reference is moving (required to write)")
    args = ap.parse_args()

    if not LIVE.exists():
        print(f"missing {LIVE.relative_to(ROOT)}; run the scoring stage first",
              file=sys.stderr)
        return 1
    live = pd.read_csv(LIVE)[KEEP]

    if args.check:
        if not FIXTURE.exists():
            print(f"{FIXTURE.relative_to(ROOT)} is missing", file=sys.stderr)
            return 1
        frozen = pd.read_csv(FIXTURE)[KEEP]
        if digest(live) != digest(frozen):
            # Fall through to the row-level report, which names what moved.
            merged = frozen.merge(live, on=["model", "variant", "metric", "view", "year"],
                                  how="outer", suffixes=("_old", "_new"), indicator=True)
            changed = int((merged["_merge"] != "both").sum())
            # The fixture is written at six decimals, so re-reading it cannot
            # reproduce the live float exactly. Compare at that precision, or
            # every check reports 264 phantom changes.
            both = merged["_merge"] == "both"
            moved = merged[both & ~np.isclose(merged["value_old"].astype(float),
                                              merged["value_new"].astype(float),
                                              rtol=1e-9, atol=1e-6)]
            print(f"fixture is stale: {changed} row(s) added or removed, "
                  f"{len(moved)} value(s) changed", file=sys.stderr)
            for row in moved.head(12).itertuples():
                print(f"  {row.model:14} {row.metric:26} {row.view:8} "
                      f"{row.value_old:.6f} -> {row.value_new:.6f}", file=sys.stderr)
            return 1
        print("fixture matches the live metrics")
        return 0

    if not args.reason:
        print("--reason is required when writing the fixture", file=sys.stderr)
        return 2

    before = pd.read_csv(FIXTURE)[KEEP] if FIXTURE.exists() else pd.DataFrame(columns=KEEP)
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    live.to_csv(FIXTURE, index=False, float_format="%.6f")

    merged = before.merge(live, on=["model", "variant", "metric", "view", "year"],
                          how="outer", suffixes=("_old", "_new"), indicator=True)
    both = merged["_merge"] == "both"
    moved = merged[both & ~np.isclose(merged["value_old"].astype(float),
                                      merged["value_new"].astype(float),
                                      rtol=1e-9, atol=1e-6)]
    added = int((merged["_merge"] == "right_only").sum())
    dropped = int((merged["_merge"] == "left_only").sum())

    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = [f"## {stamp} — {args.reason}", ""]
    entry.append(f"- rows: {len(before)} -> {len(live)} (+{added}, -{dropped})")
    entry.append(f"- values changed: {len(moved)}")
    entry.append(f"- digest: {digest(before) if len(before) else 'none'} -> {digest(live)}")
    entry.append(f"- data_hash: {live['data_hash'].iloc[0]}")
    entry.append(f"- code_hash: {live['code_hash'].iloc[0]}")
    if len(moved):
        entry.append("")
        entry.append("| Model | Metric | View | Was | Now |")
        entry.append("|---|---|---|---:|---:|")
        for row in moved.head(40).itertuples():
            entry.append(f"| {row.model} | {row.metric} | {row.view} | "
                         f"{row.value_old:.6f} | {row.value_new:.6f} |")
        if len(moved) > 40:
            entry.append(f"| … | {len(moved) - 40} further rows | | | |")
    entry.append("")

    header = ("# Frozen metrics changelog\n\n"
              "Newest first. Each entry records a deliberate model change and what it moved.\n"
              "Written by `scripts/freeze_metrics.py`.\n\n")
    existing = CHANGELOG.read_text() if CHANGELOG.exists() else header
    if existing.startswith(header):
        existing = existing[len(header):]
    CHANGELOG.write_text(header + "\n".join(entry) + "\n" + existing)

    print(f"wrote {FIXTURE.relative_to(ROOT)}: {len(live)} rows, "
          f"{len(moved)} value(s) changed, {added} added, {dropped} dropped")
    print(f"appended the change to {CHANGELOG.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
