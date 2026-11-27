#!/usr/bin/env python3
"""Entry point: the four plain result figures.

    make hurdle-figures
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import run_figures  # noqa: E402


if __name__ == "__main__":
    raise SystemExit(run_figures.main())
