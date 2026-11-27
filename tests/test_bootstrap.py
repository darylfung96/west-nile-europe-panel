"""Bootstrap and transfer tests.

Two properties matter and neither is visible in the headline numbers:

* the bootstrap resamples **regions**, not rows, because a region's two seasons
  are not independent;
* the differences are **paired**, because both models see the same resampled
  regions in a draw. An unpaired difference would widen every interval and could
  turn a real effect into a null.

The LOCO file is checked for shape and for the one thing that makes it a
transfer test: the held-out country is absent from the training rows.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as F  # noqa: E402

CI = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_ci.csv"
LOCO = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_loco.csv"
PREDS = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_predictions.csv"


class TestBootstrap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not CI.exists():
            raise unittest.SkipTest(f"{CI.relative_to(ROOT)} not built")
        cls.table = pd.read_csv(CI)

    def test_has_levels_and_differences(self):
        self.assertEqual(set(self.table["kind"]), {"level", "difference"})

    def test_unit_is_the_region(self):
        preds = pd.read_csv(PREDS)
        regions = preds["code"].nunique()
        self.assertEqual(regions, 724)
        self.assertTrue((self.table["n_regions"] == regions).all())

    def test_seed_and_resamples_are_recorded(self):
        self.assertEqual(set(self.table["resamples"]), {1000})
        self.assertEqual(set(self.table["seed"]), {20261110})

    def test_every_interval_brackets_its_estimate(self):
        level = self.table[self.table["kind"] == "level"]
        bad = level[~((level["lo"] <= level["estimate"]) & (level["estimate"] <= level["hi"]))]
        self.assertTrue(bad.empty, bad[["model", "metric", "estimate", "lo", "hi"]])

    def test_paired_differences_are_narrower_than_unpaired_arithmetic(self):
        # If the difference interval were built as estimate_a - upper_b, it would
        # be at least as wide as the sum of the two half-widths. Pairing must make
        # it strictly narrower for at least one contrast, or the pairing is not
        # being used.
        level = self.table[self.table["kind"] == "level"]
        width = {(r.model, r.metric): r.hi - r.lo for r in level.itertuples()}
        diffs = self.table[self.table["kind"] == "difference"]
        narrower = 0
        for row in diffs.itertuples():
            left, right = row.contrast.split(" - ")
            unpaired = (width.get((left, row.metric), 0.0)
                        + width.get((right, row.metric), 0.0))
            if (row.hi - row.lo) < unpaired:
                narrower += 1
        self.assertGreater(narrower, 0)

    def test_capture_advantage_over_persistence_excludes_zero(self):
        # The one capture claim the manuscript makes. If this interval ever spans
        # zero the Results sentence has to change, so the test names it.
        row = self.table[(self.table["kind"] == "difference")
                         & (self.table["contrast"] == "F - carry_forward")
                         & (self.table["metric"] == "capture_20pct")]
        self.assertEqual(len(row), 1)
        self.assertGreater(float(row["lo"].iloc[0]), 0.0)

    def test_log1p_loss_against_persistence_excludes_zero(self):
        # The loss the plan requires the paper to disclose, in the same file.
        row = self.table[(self.table["kind"] == "difference")
                         & (self.table["contrast"] == "F - carry_forward")
                         & (self.table["metric"] == "log1p_mae")]
        self.assertEqual(len(row), 1)
        self.assertGreater(float(row["lo"].iloc[0]), 0.0)


class TestLoco(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not LOCO.exists():
            raise unittest.SkipTest(f"{LOCO.relative_to(ROOT)} not built")
        cls.table = pd.read_csv(LOCO)

    def test_one_row_per_country_model_metric(self):
        self.assertEqual(len(self.table), 48)
        self.assertEqual(set(self.table["held_out_country"]), set(F.HEADLINE_COUNTRIES))
        self.assertEqual(set(self.table["model"]), {"F", "climate", "xgb"})
        self.assertEqual(set(self.table["metric"]), {"poisson_deviance", "capture_20pct"})

    def test_no_missing_values(self):
        self.assertFalse(self.table[["value", "n_rows", "n_cases", "n_train"]].isna().any().any())

    def test_rows_sum_to_the_headline_test_set(self):
        deviance = self.table[(self.table["model"] == "F")
                              & (self.table["metric"] == "poisson_deviance")]
        self.assertEqual(int(deviance["n_rows"].sum()), 1413)
        self.assertEqual(int(deviance["n_cases"].sum()), 1750)

    def test_every_country_has_cases_to_score(self):
        deviance = self.table[(self.table["model"] == "F")
                              & (self.table["metric"] == "poisson_deviance")]
        self.assertTrue((deviance["n_cases"] > 0).all())

    def test_training_set_shrinks_by_the_held_out_country(self):
        # A country with no training rows left would make this a season test
        # wearing a transfer label, which is exactly the `IT_EL` mistake.
        deviance = self.table[(self.table["model"] == "F")
                              & (self.table["metric"] == "poisson_deviance")]
        full = 3379
        self.assertTrue((deviance["n_train"] < full).all())
        self.assertEqual(deviance["n_train"].nunique(), len(F.HEADLINE_COUNTRIES))


if __name__ == "__main__":
    unittest.main()
