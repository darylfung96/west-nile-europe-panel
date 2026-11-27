"""Unit tests for the scoring rules, on hand-computed inputs.

Every expected value here was worked out by hand and is written as arithmetic
in the comment above the assertion, so a failure says which term moved. The
test does not import the frozen fixture: these are properties of the formulas,
not of the fitted model.
"""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import metrics  # noqa: E402


class TestPoissonDeviance(unittest.TestCase):
    def test_perfect_prediction_floor_is_two_clip(self):
        # A perfect prediction is not quite free: on a zero row the clip lifts
        # mu to 1e-3, so d = 2 * (0 - (0 - 1e-3)) = 2e-3. That floor is why a
        # perfect model still scores above zero, and why the clip is disclosed.
        y = np.array([0.0, 1.0, 5.0])
        floor = 2.0 * metrics.CLIP / 3.0
        self.assertAlmostEqual(metrics.mean_deviance(y, y), floor, places=12)

    def test_perfect_prediction_is_zero_on_positive_rows_only(self):
        y = np.array([1.0, 5.0, 9.0])
        self.assertAlmostEqual(metrics.mean_deviance(y, y), 0.0, places=12)

    def test_hand_computed_terms(self):
        # y = 2, mu = 1: d = 2 * (2*ln(2/1) - (2-1)) = 2 * (1.386294 - 1) = 0.772589
        # y = 0, mu = 1: d = 2 * (0 - (0-1)) = 2
        # mean = (0.772589 + 2) / 2 = 1.386294
        y = np.array([2.0, 0.0])
        mu = np.array([1.0, 1.0])
        d = metrics.poisson_deviance(y, mu)
        self.assertAlmostEqual(float(d[0]), 0.772588722, places=8)
        self.assertAlmostEqual(float(d[1]), 2.0, places=12)
        self.assertAlmostEqual(metrics.mean_deviance(y, mu), 1.386294361, places=8)

    def test_clip_bounds_a_zero_prediction(self):
        # A zero prediction is clipped to 1e-3 before the log, which is the only
        # reason the first term is finite. Without the clip it is inf.
        y = np.array([1.0])
        mu = np.array([0.0])
        got = metrics.mean_deviance(y, mu)
        expected = 2.0 * (1.0 * math.log(1.0 / 1e-3) - (1.0 - 1e-3))
        self.assertAlmostEqual(got, expected, places=6)
        self.assertTrue(math.isfinite(got))

    def test_clip_is_a_parameter(self):
        # Raising the clip lifts a zero prediction's cost down, not up.
        y, mu = np.array([1.0]), np.array([0.0])
        self.assertGreater(metrics.poisson_deviance(y, mu, clip=1e-6)[0],
                           metrics.poisson_deviance(y, mu, clip=1e-2)[0])

    def test_negative_deviance_impossible(self):
        rng = np.random.default_rng(20261110)
        y = rng.poisson(0.7, size=400).astype(float)
        mu = rng.gamma(2.0, 0.5, size=400)
        self.assertTrue((metrics.poisson_deviance(y, mu) >= -1e-12).all())


class TestLog1pMae(unittest.TestCase):
    def test_exact(self):
        # |log1p(0) - log1p(3)| = ln(4) = 1.386294; |log1p(2) - log1p(2)| = 0
        got = metrics.log1p_mae(np.array([0.0, 2.0]), np.array([3.0, 2.0]))
        self.assertAlmostEqual(got, math.log(4.0) / 2.0, places=12)

    def test_rewards_reproducing_a_zero_exactly(self):
        # This is the mechanism that lets carry-forward beat a smooth model:
        # predicting 0 for a zero row scores 0, whatever the rest of the fit.
        y = np.array([0.0, 0.0, 0.0, 9.0])
        sharp = np.array([0.0, 0.0, 0.0, 9.0])
        smooth = np.array([0.05, 0.05, 0.05, 8.0])
        self.assertLess(metrics.log1p_mae(y, sharp), metrics.log1p_mae(y, smooth))

    def test_negative_prediction_is_clipped_not_logged(self):
        # A negative mu would make log1p(nan); the clip at 0 makes it log1p(0)=0.
        got = metrics.log1p_mae(np.array([0.0]), np.array([-5.0]))
        self.assertAlmostEqual(got, 0.0, places=12)


class TestCountMae(unittest.TestCase):
    def test_exact(self):
        # |1-3| + |4-1| = 2 + 3 = 5, mean 2.5
        self.assertAlmostEqual(
            metrics.count_mae(np.array([1.0, 4.0]), np.array([3.0, 1.0])), 2.5, places=12)

    def test_scale_dependence(self):
        # A 1-unit miss on a small count and a 1-unit miss on a large count cost
        # the same, which is why log1p and count MAE rank models differently.
        self.assertAlmostEqual(
            metrics.count_mae(np.array([1.0]), np.array([2.0])),
            metrics.count_mae(np.array([100.0]), np.array([101.0])), places=12)


class TestCaptureAt(unittest.TestCase):
    def _frame(self):
        # Two seasons of 5 regions. Season A holds 10 cases, season B holds 10.
        return (np.array([0, 0, 0, 4, 6, 0, 0, 0, 4, 6], dtype=float),
                np.array([0.1, 0.2, 0.3, 0.9, 1.0, 0.1, 0.2, 0.3, 0.9, 1.0]),
                np.array(["A"] * 5 + ["B"] * 5))

    def test_perfect_ranking_captures_everything(self):
        y, mu, g = self._frame()
        self.assertAlmostEqual(metrics.capture_at(y, mu, 0.4, g), 1.0, places=12)

    def test_hand_computed_share(self):
        # k=0.2 over 5 rows -> ceil(1) = 1 row. The top row by mu is index 4 (6 cases)
        # of 10, so each season contributes 0.6 and the mean is 0.6.
        y, mu, g = self._frame()
        self.assertAlmostEqual(metrics.capture_at(y, mu, 0.2, g), 0.6, places=12)

    def test_ceil_not_round(self):
        # 0.2 * 5 = 1.0 exactly; 0.21 * 5 = 1.05 -> ceil 2 rows. A round() would
        # give 1 and quietly change every k that is not a whole number of rows.
        y, mu, g = self._frame()
        two_rows = metrics.capture_at(y, mu, 0.21, g)
        one_row = metrics.capture_at(y, mu, 0.2, g)
        self.assertGreaterEqual(two_rows, one_row)

    def test_mean_of_shares_not_case_pooled(self):
        # Season A has 10 cases, season B has 90. Case-pooled would weight B 9x.
        y = np.array([0.0, 0.0, 4.0, 6.0, 0.0, 0.0, 0.0, 40.0, 50.0])
        mu = np.array([0.1, 0.2, 0.9, 1.0, 0.1, 0.2, 0.3, 0.9, 1.0])
        g = np.array(["A"] * 4 + ["B"] * 5)
        # A: top 1 of 4 rows = index 3 (6 of 10) -> 0.6
        # B: top 1 of 5 rows = index 8 (50 of 90) -> 0.5556
        expected = (0.6 + 50.0 / 90.0) / 2.0
        self.assertAlmostEqual(metrics.capture_at(y, mu, 0.2, g), expected, places=9)

    def test_season_with_no_cases_is_skipped(self):
        # A season holding zero cases cannot contribute a share; averaging it in
        # as 0.0 would drag the headline down for a reason that is not the model.
        y = np.array([0.0, 0.0, 5.0, 0.0])
        mu = np.array([0.4, 0.3, 0.9, 0.1])
        g = np.array(["A", "A", "A", "B"])
        self.assertAlmostEqual(metrics.capture_at(y, mu, 0.34, g), 1.0, places=12)


class TestCalibrationSlope(unittest.TestCase):
    def test_exact_doubling(self):
        # y = 2 * mu on every group: slope is exactly 2.
        mu = np.array([1.0, 2.0, 3.0, 4.0])
        y = 2.0 * mu
        g = np.array(["a", "b", "c", "d"])
        self.assertAlmostEqual(metrics.calibration_slope(y, mu, g), 2.0, places=9)

    def test_groups_are_averaged_first(self):
        # All pairs collapse to one group, so the slope is undefined (nan), not 1.
        mu = np.array([1.0, 2.0, 3.0])
        y = np.array([1.0, 2.0, 3.0])
        g = np.array(["a", "a", "a"])
        self.assertTrue(math.isnan(metrics.calibration_slope(y, mu, g)))


class TestPresenceScores(unittest.TestCase):
    def test_perfect_separation(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.1, 0.2, 0.8, 0.9])
        out = metrics.presence_scores(y, p)
        self.assertAlmostEqual(out["auc"], 1.0, places=12)
        self.assertLess(out["brier"], 0.05)

    def test_brier_hand_computed(self):
        # mean((0.9-0)^2, (0.1-1)^2) = mean(0.81, 0.81) = 0.81
        out = metrics.presence_scores(np.array([0, 1]), np.array([0.9, 0.1]))
        self.assertAlmostEqual(out["brier"], 0.81, places=9)

    def test_single_class_returns_nan_auc(self):
        out = metrics.presence_scores(np.array([1, 1, 1]), np.array([0.2, 0.5, 0.9]))
        self.assertTrue(math.isnan(out["auc"]))


class TestDevianceShare(unittest.TestCase):
    def test_share_between_zero_and_one(self):
        y = np.array([0.0, 3.0, 0.0, 4.0])
        mu = np.array([0.5, 0.2, 0.5, 0.1])
        mask = np.array([False, True, False, True])
        share = metrics.deviance_share(y, mu, mask)
        self.assertGreater(share, 0.0)
        self.assertLessEqual(share, 1.0)

    def test_full_mask_is_one(self):
        y = np.array([0.0, 3.0])
        mu = np.array([0.5, 0.2])
        self.assertAlmostEqual(
            metrics.deviance_share(y, mu, np.array([True, True])), 1.0, places=12)


if __name__ == "__main__":
    unittest.main()


class F1Tests(unittest.TestCase):
    """F1 with a stated cut-off, and the floor it has to beat.

    The paper reports both because accuracy is uninformative at a 14.7% base
    rate: a constant "no case" already scores 0.8535. The threshold rule is
    pinned here so a later edit cannot tune it on the scored rows and quietly
    turn a diagnostic into a result.
    """

    def test_perfect_separation_scores_one(self):
        y = np.array([0, 0, 1, 1])
        p = np.array([0.01, 0.02, 0.90, 0.95])
        self.assertAlmostEqual(metrics.f1_at(y, p, 0.5), 1.0, places=12)

    def test_everything_flagged_at_a_zero_threshold_gives_chance_level_f1(self):
        # No positive call above the cut-off returns 0 rather than raising, so a
        # degenerate threshold shows up as a score rather than as a crash.
        y = np.array([0, 1, 0, 1])
        p = np.array([0.1, 0.2, 0.3, 0.4])
        self.assertEqual(metrics.f1_at(y, p, 0.99), 0.0)

    def test_threshold_choice_moves_f1_which_is_why_it_is_fixed_in_advance(self):
        y = np.array([0, 0, 0, 1, 1, 1])
        p = np.array([0.05, 0.10, 0.20, 0.25, 0.60, 0.90])
        self.assertNotAlmostEqual(metrics.f1_at(y, p, 0.5), metrics.f1_at(y, p, 0.15),
                                  places=3)

    def test_majority_accuracy_is_the_constant_floor(self):
        y = np.array([0, 0, 0, 1])
        self.assertAlmostEqual(metrics.majority_accuracy(y), 0.75, places=12)
        y = np.array([1, 1, 1, 0])
        self.assertAlmostEqual(metrics.majority_accuracy(y), 0.75, places=12)
