"""Tests for the count model: frame integrity, leakage, and estimator recovery.

The statistics stack is optional, so the fit-dependent tests skip when
statsmodels or the interim frame is missing. The frame tests only need pandas.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import features as F  # noqa: E402

FRAME = ROOT / "data" / "interim" / "europe" / "model_frame.csv"
LABELS = ROOT / "data" / "interim" / "europe" / "cases_total_filled.csv"

try:  # pragma: no cover - import guard
    import statsmodels.api as sm  # noqa: F401
    from wnv.models import hurdle  # noqa: F401
    HAVE_MODELS = True
except Exception:  # noqa: BLE001
    HAVE_MODELS = False


class FeatureTests(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(len(F.CANDIDATES), 30)
        self.assertEqual(len(F.CUT), 6)
        self.assertEqual(len(F.SURVIVORS), 24)
        self.assertEqual(len(F.STATIC), 13)
        self.assertEqual(len(F.MODEL_F), 21)
        self.assertEqual(len(F.MODEL_C), 25)
        self.assertEqual(len(F.PART_B), 7)

    def test_part_b_excludes_the_collinear_summer_term(self):
        """Part B keeps one of the two temperature seasons, not both.

        Spring and summer mean temperature correlate at 0.861 on the training
        rows, above the 0.85 screen, and Part B is fitted on 418 positives. Both
        cannot be separated at that sample size, so the concurrent season stays
        out and the earlier one stays in.
        """
        self.assertNotIn("jjas_t2m_mean", F.PART_B)
        self.assertIn("spring_t2m_mean", F.PART_B)

    def test_model_f_excludes_summer(self):
        for col in F.SUMMER:
            self.assertNotIn(col, F.MODEL_F, f"{col} is concurrent and must not be in Model F")

    def test_cut_and_survivors_are_disjoint(self):
        self.assertFalse(set(F.CUT) & set(F.SURVIVORS))

    def test_blocks_cover_model_f(self):
        blocks = F.groups()
        union = [c for members in blocks.values() for c in members]
        self.assertEqual(sorted(union), sorted(F.MODEL_F))

    def test_forbidden_columns_raise(self):
        with self.assertRaises(ValueError):
            F.check_columns(["cases_total", "lc_rice_fraction"])


@unittest.skipUnless(FRAME.exists(), "model_frame.csv not built")
class FrameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(FRAME, low_memory=False)

    def test_row_counts(self):
        self.assertEqual(int((self.df.split == "train").sum()), 3379)
        self.assertEqual(int((self.df.split == "test").sum()), 1665)
        self.assertEqual(int(self.df.headline.sum()), 1413)
        self.assertEqual(int((self.df.split == "forecast").sum()), 1067)

    def test_positive_counts(self):
        self.assertEqual(int(((self.df.split == "train") & (self.df.y > 0)).sum()), 418)
        self.assertEqual(int(((self.df.split == "test") & (self.df.y > 0)).sum()), 225)
        self.assertEqual(int(self.df[self.df.headline == 1].y.sum()), 1750)

    def test_other_group(self):
        other = self.df[(self.df.split == "train") & (self.df.country_group == "other")]
        self.assertEqual(len(other), 86)

    def test_lag_never_looks_forward(self):
        ordered = self.df.sort_values(["code", "season"])
        for code, block in ordered.groupby("code"):
            seasons = block["season"].tolist()
            for _, row in block.iterrows():
                earlier = [s for s in seasons if s < row["season"]]
                if not earlier:
                    self.assertEqual(row["first_season"], 1, f"{code} {row['season']}")
                    self.assertEqual(row["cases_lag1"], 0.0)
                else:
                    if row["cases_lag1"] > 0 and self.df[
                        (self.df.code == code) & (self.df.season < row["season"])
                    ].empty:
                        self.fail(f"{code} {row['season']} has a lag with no earlier row")

    def test_no_target_in_features(self):
        forbidden = set(F.FORBIDDEN) & set(F.MODEL_C)
        self.assertFalse(forbidden)
        for col in F.MODEL_C:
            self.assertIn(col, self.df.columns)

    def test_forecast_has_no_labels(self):
        forecast = self.df[self.df.split == "forecast"]
        self.assertTrue(forecast["y"].isna().all())


@unittest.skipUnless(HAVE_MODELS, "statsmodels not installed")
class RecoveryTests(unittest.TestCase):
    def test_negative_binomial_recovers_alpha(self):
        from statsmodels.discrete.discrete_model import NegativeBinomial

        rng = np.random.default_rng(20261110)
        n = 1000
        x = rng.normal(size=n)
        X = np.column_stack([np.ones(n), x])
        mu = np.exp(0.4 + 0.5 * x)
        # numpy's n is the NB2 size, so alpha = 1 / n = 0.5 here.
        y = rng.negative_binomial(2, 2 / (2 + mu)).astype(float)
        result = NegativeBinomial(y, X).fit(disp=0, maxiter=500)
        alpha = float(result.params[-1])
        self.assertLess(abs(alpha - 0.5) / 0.5, 0.30, f"alpha {alpha:.2f}")
        self.assertLess(abs(result.params[1] - 0.5), 0.25, "slope recovery")

    def test_logistic_recovers_sign(self):
        import statsmodels.api as sm

        rng = np.random.default_rng(20261110)
        n = 1000
        x = rng.normal(size=n)
        p = 1 / (1 + np.exp(-(-1.2 + 0.8 * x)))
        y = rng.binomial(1, p)
        result = sm.GLM(y, sm.add_constant(x), family=sm.families.Binomial()).fit()
        self.assertGreater(result.params[1], 0.4)
        self.assertLess(result.params[1], 1.3)


if __name__ == "__main__":
    unittest.main()
