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
            columns = load(date).columns
            self.assertIn("place_code", columns)
            self.assertIn("confirmed_cases", columns)


if __name__ == "__main__":
    unittest.main()
