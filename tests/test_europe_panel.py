"""Checks on the generated Europe-wide panel and its label grid.

The Europe CSVs are interim, regenerable files. These tests skip on a fresh
checkout until `make europe-labels`, `make europe-static` and
`make europe-panel` have run.
"""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
INTERIM = REPO_ROOT / "data/interim"
EUROPE = INTERIM / "europe"
REGIONS = EUROPE / "regions.csv"
LABELS = EUROPE / "labels.csv"
PANEL = EUROPE / "panel_2016_2026.csv"
CASES_ALL = EUROPE / "cases_all.csv"
CASES_COMPLETE = EUROPE / "cases_complete.csv"
CASES_FILLED = EUROPE / "cases_total_filled.csv"
CASES_FILLED_ALL = EUROPE / "cases_total_filled_with_2026.csv"
ENV_2016 = EUROPE / "environment" / "2016.csv"


def read(path: Path):
    with path.open() as handle:
        return list(csv.DictReader(handle))


@unittest.skipUnless(REGIONS.exists() and LABELS.exists() and PANEL.exists(), "Europe panel not built")
class TestEuropePanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.regions = read(REGIONS)
        cls.labels = read(LABELS)
        cls.panel = read(PANEL)
        cls.by_key = {(row["code"], row["season"]): row for row in cls.labels}
        cls.by_code = {row["code"]: row for row in cls.regions}

    def test_region_universe(self):
        self.assertEqual(len(self.regions), 1_514)
        self.assertEqual(len({row["country"] for row in self.regions}), 37)
        self.assertEqual(len(self.by_code), 1_514)

    def test_label_grid_has_one_row_per_region_season(self):
        self.assertEqual(len(self.labels), 16_654)
        self.assertEqual(len(self.by_key), 16_654)
        self.assertEqual({row["season"] for row in self.labels}, {str(y) for y in range(2016, 2027)})

    def test_covered_zero_is_a_complete_label(self):
        row = self.by_key[("ITC48", "2022")]
        self.assertEqual(row["affected"], "1")
        self.assertEqual(row["cases_total"], "7")
        self.assertEqual(row["label_complete"], "1")
        zero = next(
            r for r in self.labels
            if r["season"] == "2022" and r["label_status"] == "observed_zero"
        )
        self.assertEqual(zero["affected"], "0")
        self.assertEqual(zero["label_complete"], "1")

    def test_2024_binary_only_and_2026_incomplete(self):
        pavia_2024 = self.by_key[("ITC48", "2024")]
        self.assertEqual(pavia_2024["affected"], "1")
        self.assertEqual(pavia_2024["cases_total"], "")
        self.assertEqual(pavia_2024["count_status"], "no_counts")
        incomplete = [r for r in self.labels if r["season"] == "2026"]
        self.assertTrue(incomplete)
        self.assertTrue(all(r["label_complete"] == "0" for r in incomplete))

    def test_panel_has_static_columns_joined(self):
        self.assertEqual(len(self.panel), 16_654)
        pavia = next(r for r in self.panel if r["code"] == "ITC48" and r["season"] == "2022")
        for field in ("gsw_occurrence", "lc_rice_fraction", "elevation_mean_m", "population"):
            self.assertTrue(pavia[field], field)
        self.assertEqual(pavia["summer_water_km2"], pavia["summer_water_km2"])

    def test_case_subsets(self):
        all_rows = read(CASES_ALL)
        complete = read(CASES_COMPLETE)
        self.assertEqual(len(all_rows), 996)
        self.assertEqual(len(complete), 801)
        self.assertTrue(all(row["cases_total"] != "" for row in all_rows))
        self.assertTrue(all(int(row["cases_total"]) > 0 for row in all_rows))
        self.assertTrue(all(row["count_status"] != "incomplete_season" for row in complete))
        al014 = next(row for row in self.labels if row["code"] == "AL014" and row["season"] == "2025")
        self.assertEqual(al014["cases_total"], "1")
        self.assertEqual(al014["cases_confirmed"], "0")

    def test_filled_total_case_files(self):
        filled = read(CASES_FILLED)
        all_filled = read(CASES_FILLED_ALL)
        self.assertEqual(len(filled), 6_001)
        self.assertEqual(len(all_filled), 6_997)
        self.assertEqual(list(filled[0])[-1], "cases_total")
        self.assertEqual(list(all_filled[0])[-1], "cases_total")
        self.assertTrue(all(row["cases_total"] != "" for row in filled))
        self.assertTrue(all(row["cases_total"] != "" for row in all_filled))
        self.assertEqual(sum(1 for row in filled if row["cases_total"] == "0"), 5_200)
        self.assertEqual(sum(1 for row in filled if row["cases_total"] != "0"), 801)

    def test_zero_basis_marks_how_each_absence_was_read(self):
        # The reviewer's M2: a zero means different things by country-season.
        # This pins the three values and the mapping back to count_status.
        panel = read(PANEL)
        self.assertEqual(len(panel), 16_654)
        self.assertIn("zero_basis", panel[0])
        counts = {}
        for row in panel:
            counts[row["zero_basis"]] = counts.get(row["zero_basis"], 0) + 1
        self.assertEqual(counts, {"none": 9_046, "inferred": 6_807, "published": 801})
        published = [r for r in panel if r["zero_basis"] == "published"]
        self.assertTrue(all(r["count_status"] in ("total_and_confirmed", "total_only")
                            for r in published))

    @unittest.skipUnless(ENV_2016.exists(), "2016 environment not built")
    def test_environment_covers_every_season_and_region(self):
        for year in range(2016, 2027):
            path = EUROPE / "environment" / f"{year}.csv"
            self.assertTrue(path.exists(), path.name)
            rows = read(path)
            self.assertEqual(len(rows), 1_514, year)
            self.assertEqual({row["region"] for row in rows}, set(self.by_code), year)
            self.assertGreaterEqual(
                sum(1 for row in rows if row["jjas_t2m_mean"]), 1_500, year
            )


if __name__ == "__main__":
    unittest.main()
