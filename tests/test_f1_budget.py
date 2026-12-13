"""The budgeted F1 must flag exactly the number of regions it was given."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "run_f1_budget", ROOT / "scripts" / "run_f1_budget.py")
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules["run_f1_budget"] = MODULE
SPEC.loader.exec_module(MODULE)


class BudgetedF1Tests(unittest.TestCase):
    def test_flags_exactly_the_budget(self):
        y = np.array([0, 1, 1, 0, 1, 0], dtype=float)
        score = np.array([0.1, 0.9, 0.8, 0.2, 0.7, 0.3])
        result = MODULE.f1_at_budget(y, score, 3)
        self.assertEqual(result["flagged"], 3)

    def test_perfect_ranking_reaches_one(self):
        y = np.array([1, 1, 0, 0], dtype=float)
        score = np.array([0.9, 0.8, 0.1, 0.0])
        result = MODULE.f1_at_budget(y, score, 2)
        self.assertEqual(result["f1"], 1.0)

    def test_no_positive_flagged_scores_zero(self):
        y = np.array([1, 1, 0, 0], dtype=float)
        score = np.array([0.0, 0.1, 0.8, 0.9])
        result = MODULE.f1_at_budget(y, score, 2)
        self.assertEqual(result["f1"], 0.0)

    def test_budget_larger_than_rows_flags_everything(self):
        y = np.array([1, 0, 0], dtype=float)
        score = np.array([0.9, 0.5, 0.1])
        result = MODULE.f1_at_budget(y, score, 10)
        self.assertEqual(result["flagged"], 3)


if __name__ == "__main__":
    unittest.main()
