"""Tests for the vintage parser, run against the archived vintages.

Standard library only, so it runs anywhere::

    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from wnv.vintages import VintageParseError, parse_vintage_html  # noqa: E402

VINTAGE_DIR = REPO_ROOT / "data/raw/ecdc_weekly"


def load(date: str):
    """Parse the archived vintage whose as-of date matches ``date``."""
    path = VINTAGE_DIR / f"vintage_{date}.html"
    return parse_vintage_html(path.read_text(encoding="utf-8", errors="replace"), source=path.name)


class TestVintageParser(unittest.TestCase):
    def test_august_2025_vintage(self):
        vintage = load("2025-08-07")
        self.assertEqual(vintage.n_regions, 26)
        self.assertEqual(int(vintage.by_code("ITF33")["confirmed_cases"]), 4)  # Napoli

    def test_september_2025_vintage(self):
        vintage = load("2025-09-27")
        self.assertEqual(vintage.n_regions, 128)
        self.assertEqual(int(vintage.by_code("ITF33")["confirmed_cases"]), 72)  # Napoli

    def test_revisions_are_visible_between_vintages(self):
        august = {row["place_code"]: row for row in load("2025-08-07").rows}
        september = {row["place_code"]: row for row in load("2025-09-27").rows}
        shared = set(august) & set(september)
        revised = [code for code in shared if int(september[code]["confirmed_cases"]) > int(august[code]["confirmed_cases"])]
        # Most regions that were already affected in August were revised upward.
        self.assertGreater(len(revised), len(shared) // 2)

    def test_non_app_html_is_rejected(self):
        with self.assertRaises(VintageParseError):
            parse_vintage_html("<html><body><p>not the report application</p></body></html>")

    def test_columns_are_named_consistently(self):
        for date in ("2025-08-07", "2025-09-27"):
            vintage = load(date)
            self.assertIn("place_code", vintage.columns)
            self.assertIn("confirmed_cases", vintage.columns)
            self.assertIn("country", vintage.columns)

    def test_older_layout_without_case_counts(self):
        # The 2024 vintages list affected areas only: country, region, code, flag.
        vintage = load("2024-07-25")
        self.assertGreater(vintage.n_regions, 0)
        self.assertIn("place_code", vintage.columns)
        self.assertIn("newly_affected", vintage.columns)
        self.assertNotIn("confirmed_cases", vintage.columns)
        self.assertEqual(vintage.by_code("EL612")["region"], "Larisa")

    def test_current_season_vintage(self):
        vintage = load("2026-10-12")
        self.assertGreater(vintage.n_regions, 100)
        self.assertIn("total_cases", vintage.columns)

    def test_early_season_vintage_with_no_cases(self):
        # 2 July 2025: the table exists but no region is affected yet — an empty
        # week is data, not a broken page, so it parses to zero rows with the
        # canonical schema taken from the page's own headers.
        vintage = load("2025-07-05")
        self.assertEqual(vintage.n_regions, 0)
        self.assertIn("place_code", vintage.columns)
        self.assertIn("confirmed_cases", vintage.columns)


if __name__ == "__main__":
    unittest.main()
