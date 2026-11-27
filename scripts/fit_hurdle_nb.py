#!/usr/bin/env python3
"""Entry point: fit the hurdle negative binomial (G2).

    make hurdle-fit

Fits Model F (headline), the climate-only baseline and the XGBoost challenger,
then writes the frozen artefact and the coefficient table. Score and importance
load this artefact; they never refit.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import run_fit  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(run_fit.main())
