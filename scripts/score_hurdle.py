#!/usr/bin/env python3
"""Entry point: score the frozen fit (G3, G4).

    make hurdle-score

Loads `hurdle_fit.pkl`, refuses a changed `data_hash`, and writes the metric and
prediction tables.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import run_score  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(run_score.main())
