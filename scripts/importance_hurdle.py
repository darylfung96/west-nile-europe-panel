#!/usr/bin/env python3
"""Entry point: permutation and block importance (G6).

    make hurdle-importance

Loads the frozen fit and writes `hurdle_importance.csv`.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import run_importance  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(run_importance.main())
