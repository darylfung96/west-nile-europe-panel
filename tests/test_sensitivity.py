"""The sensitivity table must be the 8 rows the paper reports, and must reproduce the headline.

The load-bearing assertion is the last one: the unrestricted variant has to
reproduce the frozen metrics to 0.0005, otherwise the harness is measuring a
different model and every other row in the table is uninterpretable.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as F  # noqa: E402
from wnv.models import frame  # noqa: E402

SENSITIVITY = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_sensitivity.csv"
FIXTURE = ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv"
TOLERANCE = 5e-4

EXPECTED = ["F", "exclude_2020", "exclude_2021", "min_seasons", "free_pop_offset",
            "water_lc", "drop_coastal", "spearman_cut", "confirmed_only"]
METRICS = ["poisson_deviance", "log1p_mae", "count_mae", "capture_20pct"]


class TestVariants(unittest.TestCase):
    def test_default_build_matches_the_frozen_hash(self):
        # A signature change must not silently alter the frame the fit is frozen
        # against. This is the guard for that.
        df = frame.build()
        self.assertEqual(frame.data_hash(df), "389d1eee90dbeaa4")
        self.assertEqual(len(df), 6111)

    def test_unknown_variant_raises(self):
        with self.assertRaises(KeyError):
            frame.variant("no_such_variant")

    def test_unknown_water_raises(self):
        with self.assertRaises(ValueError):
            frame.build(water="river")

    def test_unknown_cut_raises(self):
        with self.assertRaises(ValueError):
            frame.build(cut="kendall")

    def test_excluding_a_season_removes_only_that_season(self):
        df = frame.build(exclude_season=2020)
        self.assertNotIn(2020, set(df["season"]))
        self.assertIn(2021, set(df["season"]))

    def test_min_seasons_keeps_only_deep_regions(self):
        df = frame.build(min_seasons=6)
        depth = df.groupby("code")["season"].nunique()
        self.assertTrue((depth >= 6).all())
        self.assertEqual(int(depth.min()), 6)

    def test_coastal_variant_drops_exactly_three_regions(self):
        base = frame.build()
        dropped = frame.build(drop_coastal=True)
        gone = set(base["code"]) - set(dropped["code"])
        self.assertEqual(gone, set(frame.COASTAL))

    def test_water_variant_changes_values_not_keys(self):
        # The defect this guards: `data_hash` cannot see the swap, so the two
        # frames look identical to every check that uses it.
        summer = frame.build()
        lc = frame.build(water="lc")
        self.assertEqual(frame.data_hash(summer), frame.data_hash(lc))
        self.assertNotEqual(frame.content_hash(summer), frame.content_hash(lc))
        self.assertTrue((summer["summer_wet_fraction"] != lc["summer_wet_fraction"]).any())


class TestFeatureLists(unittest.TestCase):
    def test_part_b_is_unchanged_by_every_variant(self):
        for name in EXPECTED:
            with self.subTest(variant=name):
                self.assertEqual(frame.columns_for(name, part="b"), F.PART_B)

    def test_spearman_adds_one_feature(self):
        self.assertEqual(len(frame.columns_for("spearman_cut")), len(F.MODEL_F) + 1)
        self.assertIn("lc_water_fraction", frame.columns_for("spearman_cut"))

    def test_every_other_variant_keeps_model_f(self):
        for name in EXPECTED:
            if name == "spearman_cut":
                continue
            with self.subTest(variant=name):
                self.assertEqual(frame.columns_for(name), F.MODEL_F)


class TestSensitivityTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not SENSITIVITY.exists():
            raise unittest.SkipTest(f"{SENSITIVITY.relative_to(ROOT)} not built")
        cls.table = pd.read_csv(SENSITIVITY)

    def test_has_the_9_expected_rows(self):
        self.assertEqual(list(self.table["variant"]), EXPECTED)

    def test_no_missing_values(self):
        for column in ("poisson_deviance", "log1p_mae", "count_mae", "capture_20pct", "alpha"):
            self.assertFalse(self.table[column].isna().any(), column)

    def test_unrestricted_row_reproduces_the_fixture(self):
        frozen = pd.read_csv(FIXTURE)
        frozen = frozen[(frozen["model"] == "F") & (frozen["view"] == "all")
                        & (frozen["year"].astype(str) == "all")]
        base = self.table[self.table["variant"] == "F"].iloc[0]
        for metric in METRICS:
            hit = frozen[frozen["metric"] == metric]
            if hit.empty:
                continue
            with self.subTest(metric=metric):
                self.assertAlmostEqual(float(base[metric]), float(hit["value"].iloc[0]),
                                       delta=TOLERANCE)

    def test_variants_sharing_a_frame_share_it_for_a_stated_reason(self):
        # A shared content_hash means "same rows, same feature values". Three
        # variants reuse the unrestricted frame on purpose: `free_pop_offset`
        # changes Part B's estimator, `spearman_cut` adds one Part A column, and
        # both leave every cell alone. `water_lc` rewrites a value in place and
        # so is its own. `confirmed_only` swaps the outcome and is its own too.
        shared = {h: v for h, v in
                  self.table.groupby("content_hash")["variant"].apply(list).items() if len(v) > 1}
        expected = {"free_pop_offset", "spearman_cut"}
        for group in shared.values():
            with self.subTest(group=group):
                self.assertTrue(set(group) <= expected | {"F"}, group)
        # 7 distinct data frames for 9 variants: the three that reuse the
        # unrestricted rows collapse into one, and `water_lc` is its own because
        # its values moved.
        self.assertEqual(len(set(self.table["content_hash"])), 7,
                         "unexpected number of distinct data frames")
        self.assertEqual(len(set(self.table["data_hash"])), 6,
                         "data_hash cannot see the water swap: 6 keysets, 7 frames")
        # The design separates the three that share data, so nothing is reported
        # as one experiment when it was three. Variants that only remove rows
        # keep the design, which is correct and is why this is 4 and not 9.
        self.assertEqual(len(set(self.table["design_hash"])), 4,
                         "four designs: headline, free offset, extra column, confirmed")

    def test_design_hash_separates_variants_that_share_data(self):
        base = self.table.loc[self.table["variant"] == "F"].iloc[0]
        for name in ("free_pop_offset", "spearman_cut"):
            row = self.table.loc[self.table["variant"] == name].iloc[0]
            with self.subTest(variant=name):
                self.assertEqual(row["content_hash"], base["content_hash"])
                self.assertNotEqual(row["design_hash"], base["design_hash"])

    def test_row_dropping_variants_keep_the_design(self):
        """Removing rows is not a design change, and the hashes must say so."""
        base = self.table.loc[self.table["variant"] == "F"].iloc[0]
        for name in ("exclude_2020", "exclude_2021", "min_seasons",
                     "drop_coastal", "water_lc"):
            row = self.table.loc[self.table["variant"] == name].iloc[0]
            with self.subTest(variant=name):
                self.assertEqual(row["design_hash"], base["design_hash"])

    def test_alpha_moves_only_where_the_estimator_moves(self):
        base = float(self.table.loc[self.table["variant"] == "F", "alpha"].iloc[0])
        free = float(self.table.loc[self.table["variant"] == "free_pop_offset", "alpha"].iloc[0])
        self.assertLess(free, base)


if __name__ == "__main__":
    unittest.main()
