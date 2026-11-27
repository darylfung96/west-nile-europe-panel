#!/usr/bin/env python3
"""Entry point: build the count-model frame (G1).

    make hurdle-frame

Writes data/interim/europe/model_frame.csv and prints the counts the gate
checks against. Logic lives in src/wnv/models/frame.py.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import frame  # noqa: E402


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """The 7 flags from PLAN-COUNT-MODEL.md §8, mirroring `frame.build`."""
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--exclude-season", type=int, default=None,
                   help="drop one season, e.g. 2020")
    p.add_argument("--exclude-country", default=None,
                   help="drop one ISO country code, e.g. DE")
    p.add_argument("--min-seasons", type=int, default=None,
                   help="keep regions observed in at least this many seasons")
    p.add_argument("--free-pop-offset", action="store_true",
                   help="fit Part B's population coefficient instead of offsetting it")
    p.add_argument("--water", choices=["summer", "lc"], default="summer",
                   help="water feature: summer wet fraction, or mapped land-cover water")
    p.add_argument("--drop-coastal", action="store_true",
                   help="drop Bremerhaven, Ceuta and Melilla")
    p.add_argument("--cut", choices=["pearson", "spearman"], default="pearson",
                   help="collinearity rule for the feature cut")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    # Only the flags actually passed reach `build`; a default of None or False
    # must not be forwarded, because it would override the unrestricted default.
    kwargs = {k: v for k, v in vars(args).items() if v not in (None, False)}
    return frame.main(**kwargs)


if __name__ == "__main__":
    raise SystemExit(main())
