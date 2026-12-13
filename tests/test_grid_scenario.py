"""The grid scenario of section 5.8 must agree with its stored table.

The paragraph refills the regional grid and reads absent rows as zeros. The
numbers are easy to retype and the direction of the capture change is easy to
get backwards, so each one is pinned to `hurdle_grid_scenario.csv` here.
"""

from __future__ import annotations

import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
GRID = RESULTS / "hurdle_grid_scenario.csv"
MANUSCRIPT = ROOT / "papers" / "paper-1-data-panel" / "MANUSCRIPT.md"


class GridScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not GRID.exists() or not MANUSCRIPT.exists():
            raise unittest.SkipTest("run scripts/run_grid_scenario.py first")
        cls.table = pd.read_csv(GRID).set_index("roster")
        cls.text = MANUSCRIPT.read_text()

    def test_eight_country_grid_is_the_stored_one(self):
        row = self.table.loc["8 countries"]
        self.assertEqual(int(row["rows"]), 1448)
        self.assertEqual(int(row["positives"]), 207)
        self.assertAlmostEqual(row["prevalence"], 0.1430, places=4)
        self.assertAlmostEqual(row["capture_20pct"], 0.9436, places=4)
        self.assertAlmostEqual(row["poisson_deviance"], 3.4940, places=4)

    def test_sixteen_country_grid_is_the_stored_one(self):
        row = self.table.loc["16 countries"]
        self.assertEqual(int(row["rows"]), 2018)
        self.assertEqual(int(row["positives"]), 217)
        self.assertAlmostEqual(row["prevalence"], 0.1075, places=4)

    def test_the_manuscript_quotes_the_stored_values(self):
        for token in ("1,448", "0.1430", "0.9436", "3.4940", "2,018", "0.1075",
                      "2.7923", "0.9499"):
            with self.subTest(token=token):
                self.assertIn(token, self.text)

    def test_the_retired_values_are_gone(self):
        for token in ("1,694", "0.9297", "3.2055", "1,974 rows", "0.1099", "2.8448"):
            with self.subTest(token=token):
                self.assertNotIn(token, self.text)


if __name__ == "__main__":
    unittest.main()
