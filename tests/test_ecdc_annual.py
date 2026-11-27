"""Tests for the ECDC annual regional table parser.

The fixtures are the three raw files in ``data/raw/ecdc_annual/``. Their totals
are the published table totals (2021 is the 2021-W52 snapshot with 157 cases,
two fewer than the final 159; 2022 and 2023 include EU-neighbouring countries).
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from wnv.annual import classify_code, parse_annual_dir  # noqa: E402

RAW_DIR = REPO_ROOT / "data/raw/ecdc_annual"


class TestAnnualParser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = parse_annual_dir(RAW_DIR)
        cls.by_season = {}
        for row in cls.rows:
            cls.by_season.setdefault(row["season"], []).append(row)

    def test_seasons_present(self):
        self.assertEqual(sorted(self.by_season), ["2021", "2022", "2023"])

    def test_2021_rows_and_cases(self):
        rows = self.by_season["2021"]
        self.assertEqual(len(rows), 46)
        self.assertEqual(sum(int(row["cases_total"]) for row in rows), 157)
        self.assertEqual(sum(1 for row in rows if row["level"] == "nuts3"), 40)
        self.assertEqual(sum(1 for row in rows if row["level"] == "gaul1"), 6)

    def test_2022_rows_and_cases(self):
        rows = self.by_season["2022"]
        self.assertEqual(len(rows), 115)
        self.assertEqual(sum(int(row["cases_total"]) for row in rows), 1335)
        self.assertEqual(sum(1 for row in rows if row["level"] == "nuts3"), 99)

    def test_2023_rows_and_cases(self):
        rows = self.by_season["2023"]
        self.assertEqual(len(rows), 141)
        self.assertEqual(sum(int(row["cases_total"]) for row in rows), 801)
        self.assertEqual(sum(1 for row in rows if row["level"] == "country"), 1)

    def test_no_duplicate_region_season(self):
        keys = [(row["season"], row["region_code"]) for row in self.rows]
        self.assertEqual(len(keys), len(set(keys)))

    def test_2022_windows_encoding_is_decoded(self):
        names = {row["region_name"] for row in self.by_season["2022"]}
        self.assertIn("Wiener Umland/Südteil", names)

    def test_levels(self):
        self.assertEqual(classify_code("ITF33"), "nuts3")
        self.assertEqual(classify_code("RSG125373"), "gaul1")
        self.assertEqual(classify_code("CY000"), "country")
        self.assertEqual(classify_code(""), "other")


if __name__ == "__main__":
    unittest.main()
