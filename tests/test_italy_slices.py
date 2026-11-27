"""Checks on the generated Italy slices.

The slice CSVs are interim, regenerable files, so these tests skip on a fresh
checkout until `make slice` and `make slice-year YEAR=2022` have run.
"""

from __future__ import annotations

import csv
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
INTERIM = REPO_ROOT / "data/interim"
SLICE_2022 = INTERIM / "italy_2022_slice.csv"
SLICE_2024 = INTERIM / "italy_2024_slice.csv"

STATIC_FIELDS = [
    "longitude",
    "latitude",
    "area_km2",
    "gsw_occurrence",
    "gsw_seasonality",
    "gsw_recurrence",
    "summer_wet_fraction",
    "summer_wet_months",
    "summer_water_std",
    "summer_water_km2",
    "lc_agriculture_fraction",
    "lc_irrigated_fraction",
    "lc_rice_fraction",
    "lc_wetland_fraction",
    "lc_water_fraction",
    "lc_urban_fraction",
    "lc_forest_fraction",
    "elevation_mean_m",
    "elevation_min_m",
]


def read(path: Path):
    with path.open() as handle:
        return list(csv.DictReader(handle))


@unittest.skipUnless(SLICE_2022.exists() and SLICE_2024.exists(), "slices not built")
class TestItalySlices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows_2022 = read(SLICE_2022)
        cls.rows_2024 = read(SLICE_2024)
        cls.by_code_2022 = {row["code"]: row for row in cls.rows_2022}
        cls.by_code_2024 = {row["code"]: row for row in cls.rows_2024}

    def test_same_region_universe_and_columns(self):
        self.assertEqual(len(self.rows_2022), 107)
        self.assertEqual(len(self.rows_2024), 107)
        self.assertEqual(set(self.by_code_2022), set(self.by_code_2024))
        self.assertEqual(list(self.rows_2022[0]), list(self.rows_2024[0]))
        self.assertEqual(len(self.rows_2022[0]), 38)

    def test_static_columns_are_reused(self):
        for field in STATIC_FIELDS:
            for code in self.by_code_2022:
                self.assertEqual(
                    self.by_code_2022[code][field],
                    self.by_code_2024[code][field],
                    f"{field} changed for {code}",
                )

    def test_2022_population_and_labels(self):
        self.assertEqual(sum(int(row["affected"]) for row in self.rows_2022), 41)
        self.assertEqual(sum(int(row["population"]) for row in self.rows_2022), 59_030_133)
        self.assertTrue(all(row["first_reported"] for row in self.rows_2022 if row["affected"] == "1"))
        self.assertFalse(any(row["first_reported"] for row in self.rows_2022 if row["affected"] == "0"))

    def test_2022_has_no_missing_dynamic_values(self):
        for field in ("population", "spring_t2m_mean", "jjas_t2m_mean", "spring_ndvi_mean", "jjas_ndvi_mean"):
            self.assertTrue(all(row[field] for row in self.rows_2022), field)


if __name__ == "__main__":
    unittest.main()
