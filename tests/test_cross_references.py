"""Cross-references must point at the figure the reader is given.

The assembled manuscript numbers figures by the order they appear, not by the
key the caption table uses, so renumbering one figure silently moves every
later one. Five body sentences were one behind after an extra panel took the fifth
slot: the calibration, per-country and coefficient figures, and the screen. Each sentence is checked
here against the number the caption actually carries.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "paper-1-data-panel"
FULL = PAPER / "MANUSCRIPT-FULL.md"
MANUSCRIPT = PAPER / "MANUSCRIPT.md"
PANEL = ROOT / "data" / "interim" / "europe" / "panel_2016_2026.csv"

TOPICS = [
    ("completeness", "Completeness of the count record"),
    ("screen", "Feature screen"),
    ("map", "Seasons with a reporting status"),
    ("models", "Six models on the same"),
    ("calibration", "Calibration on the 1,413 headline rows"),
    ("paired", "Paired bootstrap differences"),
    ("transfer", "Refitting without each country"),
    ("coefficients", "Fitted coefficients for the pooled model"),
]


class CrossReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not FULL.exists() or not MANUSCRIPT.exists():
            raise unittest.SkipTest("manuscript not assembled")
        cls.text = " ".join(MANUSCRIPT.read_text().split())
        cls.full = FULL.read_text()
        cls.flat = " ".join(cls.full.split())
        cls.numbers = {}
        for key, caption in TOPICS:
            match = re.search(r"\*\*Figure (\d)\. " + re.escape(caption), cls.full)
            cls.numbers[key] = int(match.group(1)) if match else None

    def test_every_topics_number_is_found(self):
        for key, _ in TOPICS:
            with self.subTest(topic=key):
                self.assertIsNotNone(self.numbers[key])

    def test_printed_order_numbers_one_to_eight(self):
        self.assertEqual(sorted(self.numbers.values()), list(range(1, len(TOPICS) + 1)))

    def test_each_sentence_uses_the_number_the_caption_carries(self):
        sentences = {
            "completeness": "shows the completeness of the count record",
            "screen": "plots the outcome screen",
            "map": "maps the covered region-seasons",
            "models": "plots the same comparison",
            "calibration": "plots the calibration curves",
            "transfer": "shows the per-country result",
            "coefficients": "plots the fitted coefficients",
        }
        for key, phrase in sentences.items():
            with self.subTest(topic=key):
                number = self.numbers[key]
                self.assertIn(f"Figure {number} {phrase}", self.text)

    @unittest.skipUnless(PANEL.exists(), "panel not built")
    def test_the_panel_figures_count_the_regions_the_same_way(self):
        panel = pd.read_csv(PANEL, low_memory=False)
        never = panel.groupby("code")["count_status"].apply(lambda s: (s == "not_covered").all())
        any_number = panel[panel["count_status"].isin(
            ["total_and_confirmed", "total_only", "incomplete_season"])]["code"].nunique()
        complete = panel[panel["count_status"].isin(
            ["total_and_confirmed", "total_only"])]["code"].nunique()
        self.assertEqual(int(never.sum()), 403)
        self.assertEqual(any_number, 331)
        self.assertEqual(complete, 290)
        self.assertIn("403 of the 1,514 regions never enter the reporting system", self.flat)
        self.assertIn("only 331 regions carry a published number in any season, 290 of them", self.flat)

    def test_the_completeness_caption_does_not_claim_a_majority(self):
        self.assertIn("Germany supplies the largest share of the covered region-seasons", self.flat)
        self.assertNotIn("Germany supplies most of the covered region-seasons", self.flat)

    def test_the_appendix_lists_f1_with_its_equation(self):
        appendix = (PAPER / "APPENDICES.md").read_text()
        self.assertIn("| F1 | $F_1$, equation 12 | higher |", appendix)

    def test_the_models_caption_does_not_call_the_metric_bootstrap_a_country_one(self):
        self.assertIn("with its region-bootstrap 95% interval", self.flat)
        self.assertNotIn("with its country-bootstrap 95% interval", self.flat)

    def test_the_abstract_does_not_call_the_deviance_gap_a_match(self):
        self.assertIn("the gap to the boosted model is not distinguishable from zero", self.text)
        self.assertNotIn("matches the boosted model on deviance", self.text)

    def test_the_coefficient_table_lists_only_fitted_features(self):
        import json

        fitted = json.loads((ROOT / "data" / "interim" / "europe" / "results" / "count-model"
                             / "hurdle_fit.json").read_text())["features_F"]
        tables = (PAPER / "TABLES.md").read_text()
        block = tables[tables.index("## T7"):tables.index("## T8")]
        rows = [line for line in block.splitlines() if line.strip().startswith("|")]
        data = [line for line in rows[2:]]
        self.assertEqual(len(data), len(fitted))
        self.assertNotIn("not entered | - | not entered", block)

    def test_the_provenance_table_counts_the_fixture(self):
        rows = (ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv").read_text()
        count = len([line for line in rows.splitlines() if line.strip()]) - 1
        tables = (PAPER / "TABLES.md").read_text()
        self.assertIn(f"| Metrics fixture | `{count:,} rows` |", tables)

    def test_the_comparison_caption_counts_the_metric_directions(self):
        self.assertIn("4 are lower-is-better and the other 4", self.flat)
        self.assertNotIn("5 are lower-is-better", self.flat)

    def test_the_timing_groups_add_up_to_the_fitted_features(self):
        import json

        fitted = json.loads((ROOT / "data" / "interim" / "europe" / "results" / "count-model"
                             / "hurdle_fit.json").read_text())["features_F"]
        static = [f for f in fitted if f.startswith(("gsw_", "lc_", "elevation_"))]
        slow = [f for f in fitted if f in {"population_density", "elderly_fraction"}]
        spring = [f for f in fitted if f.startswith("spring_")]
        summer = [f for f in fitted if f.startswith("summer_")]
        lag = [f for f in fitted if f == "cases_lag1"]
        self.assertEqual(len(static), 10)
        self.assertEqual(len(slow), 2)
        self.assertEqual(len(spring), 5)
        self.assertEqual(len(summer), 3)
        self.assertEqual(len(lag), 1)
        self.assertEqual(len(static) + len(slow) + len(spring) + len(summer) + len(lag),
                         len(fitted))
        self.assertIn("Ten are static", self.text)
        self.assertIn("Eight are within-season", self.text)
        self.assertIn("twelve static and slow-moving", self.text)

    def test_the_sensitivity_caption_counts_the_variants_that_move_a_count(self):
        self.assertIn("because 5 variants change a count", self.flat)

    def test_the_abstract_stays_under_the_word_limit(self):
        start = self.text.index("## Abstract")
        end = self.text.index("## 1 Introduction")
        abstract = self.text[start:end].split("**Keywords:**")[0].replace("## Abstract", "")
        self.assertLessEqual(len(abstract.split()), 200)

    def test_the_2024_ranges_are_the_ones_the_panel_holds(self):
        panel = pd.read_parquet(ROOT / "data" / "interim" / "europe" / "panel_2016_2026.parquet")
        season = panel[panel["season"] == 2024]
        zeros = season[season["count_status"] == "observed_zero"].groupby("country").size()
        nocount = season[season["count_status"] == "no_counts"].groupby("country").size()
        self.assertEqual(int(season["count_status"].isin(["total_and_confirmed", "total_only"]).sum()), 0)
        self.assertEqual(int(zeros.sum()), 806)
        self.assertEqual(int(nocount.sum()), 184)
        self.assertEqual((int(zeros.min()), int(zeros.max())), (5, 382))
        self.assertEqual((int(nocount.min()), int(nocount.max())), (1, 38))
        self.assertIn("Zeros run from 5 to 382 per country", self.text)

    def test_the_bootstrap_counts_match_the_audit(self):
        import json

        audit = (ROOT / "data" / "interim" / "europe" / "results" / "count-model"
                 / "hurdle_bootstrap_audit.json")
        summary = json.loads(audit.read_text())
        self.assertEqual(summary["presence"]["converged"], 400)
        self.assertIn("converged in all 400 draws", self.flat)
        unusable = summary["size"]["failed"] + summary["size"]["nonfinite"]
        self.assertIn(f"singular or unbounded in {unusable} of 400 draws", self.flat)

    def test_the_coefficient_figure_is_not_promised_a_common_axis(self):
        self.assertIn("one panel per part", self.text)
        self.assertNotIn("both parts on a common axis", self.text)

    def test_the_models_figure_is_not_promised_one_panel_per_rule(self):
        self.assertIn("the four count-facing rules, one panel each", self.text)
        self.assertNotIn("one panel per rule", self.text)

    def test_the_collinearity_screen_is_the_fourth_section(self):
        self.assertIn("the screen is described in section 4.4", self.text)
        self.assertNotIn("the screen is described in section 4.3", self.text)


if __name__ == "__main__":
    unittest.main()
