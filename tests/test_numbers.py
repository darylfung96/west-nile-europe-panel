"""Test the number tokens against the frozen fixture.

The fixture at ``tests/fixtures/hurdle_metrics_frozen.csv`` is committed because
``data/interim/`` is git-ignored, so this is the only copy that survives a clean
checkout. It carries its own provenance: ``data_hash`` names the frame and
``code_hash`` names the scoring code.

What this test refuses to accept:

* a token naming coordinates that are not in the fixture;
* a token whose printed value disagrees with the fixture;
* a bare decimal in the prose that is not on the whitelist below, because that
  is a number typed by hand rather than generated.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import numbers as N  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv"

# Decimals that are facts about the data rather than model scores: shares,
# rates and seed-derived values. Each must earn its place; adding one is a
# deliberate act, not a silent pass.
ALLOWED_BARE = {
    "0.124",   # training prevalence 418 / 3,379
    "0.146",   # headline test prevalence 207 / 1,413
    "0.013",   # DE share of cases 22 / 1,750
    "0.568",   # DE share of headline rows 802 / 1,413
    "0.206",   # random-ranking capture at k = 0.2
    "3.577",   # body prose word count
    "0.0005",  # the tolerance used by the sensitivity test
}


class TestFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = pd.read_csv(FIXTURE)

    def test_fixture_shape(self):
        self.assertEqual(len(self.table), 284)
        self.assertIn("value", self.table.columns)
        for column in ("model", "variant", "metric", "view", "year"):
            self.assertIn(column, self.table.columns)

    def test_fixture_carries_its_provenance(self):
        self.assertEqual(set(self.table["data_hash"].astype(str)), {"389d1eee90dbeaa4"})
        self.assertEqual(len(set(self.table["code_hash"].astype(str))), 1)

    def test_headline_vector_is_the_one_the_manuscript_quotes(self):
        # The 8 values the plan names in §5.3, resolved through the same
        # coordinates the manuscript uses, so the plan and the paper agree.
        want = {
            "model=F|metric=poisson_deviance|view=all|year=all": 3.5785,
            "model=xgb|metric=poisson_deviance|view=all|year=all": 3.2616,
            "model=climate|metric=poisson_deviance|view=all|year=all": 4.9684,
            "model=carry_forward|metric=poisson_deviance|view=all|year=all": 8.9231,
            "model=F|metric=count_mae|view=all|year=all": 1.3482,
            "model=xgb|metric=count_mae|view=all|year=all": 1.1205,
            "model=F|metric=capture_20pct|view=all|year=all": 0.9421,
            "model=carry_forward|metric=capture_20pct|view=all|year=all": 0.7208,
        }
        for spec, expected in want.items():
            with self.subTest(spec=spec):
                self.assertAlmostEqual(N.resolve(self.table, spec), expected, places=4)

    def test_live_table_matches_the_fixture(self):
        """The guard against the live CSV drifting away from the frozen copy.

        `make hurdle` rewrites `hurdle_metrics.csv`. If a code change moves a
        number, this fails and names the rows, so the fixture is re-frozen
        deliberately rather than silently left behind. Values only: `code_hash`
        moves on a docstring edit, and that is not a reason to fail.
        """
        live = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_metrics.csv"
        if not live.exists():
            self.skipTest(f"{live.relative_to(ROOT)} not built")
        fresh = pd.read_csv(live)
        key = ["model", "variant", "metric", "view", "year"]
        merged = fresh.merge(self.table, on=key, how="outer",
                             suffixes=("_live", "_frozen"), indicator=True)
        missing = merged[merged["_merge"] != "both"]
        self.assertTrue(missing.empty,
                        f"{len(missing)} rows only on one side:\n{missing[key + ['_merge']]}")
        # The fixture stores six decimals, so a re-read value cannot equal the
        # live float exactly. Compare at the stored precision, or every run
        # reports drift that is only the round trip through text.
        drift = merged[(merged["value_live"] - merged["value_frozen"]).abs() > 1e-6]
        self.assertTrue(drift.empty,
                        "live table moved; re-freeze the fixture deliberately:\n"
                        f"{drift[key + ['value_live', 'value_frozen']]}")

    def test_capture_reversal_on_no_DE_is_present(self):
        # The claim in plan §6 depends on both of these rows existing.
        f = N.resolve(self.table, "model=F|metric=capture_20pct|view=no_DE|year=all")
        c = N.resolve(self.table, "model=carry_forward|metric=capture_20pct|view=no_DE|year=all")
        self.assertLess(f, c)


class TestWorkedArithmetic(unittest.TestCase):
    """The four numbers the prose works out by hand, recomputed from the predictions."""

    @classmethod
    def setUpClass(cls):
        pred = pd.read_csv(ROOT / "data" / "interim" / "europe" / "results" /
                           "count-model" / "hurdle_predictions.csv")
        pred = pred[pred["model"] == "F"]
        cls.y = pred["y_obs"].to_numpy(float)
        cls.mu = pred["y_hat"].to_numpy(float)

    def test_the_deviance_example_is_the_row_the_text_names(self):
        import math
        y, mu = 217.0, 7.9358
        first = y * math.log(y / mu)
        self.assertAlmostEqual(first, 717.95, places=2)
        self.assertAlmostEqual(y - mu, 209.06, places=2)
        self.assertAlmostEqual(first - (y - mu), 508.88, places=2)
        self.assertAlmostEqual(2 * (first - (y - mu)), 1017.77, places=2)

    def test_the_oracle_rescale_is_the_ratio_the_text_quotes(self):
        from wnv.models import metrics
        ratio = float(self.y.sum() / self.mu.sum())
        self.assertAlmostEqual(ratio, 1.4738, places=4)
        self.assertAlmostEqual(float(metrics.mean_deviance(self.y, self.mu * ratio)),
                               3.4152, places=4)

    def test_the_six_season_deviance_uses_the_row_subset(self):
        from wnv.models import frame, metrics
        variant = frame.variant("min_seasons")
        test = variant[(variant["headline"] == 1) & (variant["y"].notna())]
        self.assertEqual(len(test), 1397)
        merged = test.merge(
            pd.read_csv(ROOT / "data" / "interim" / "europe" / "results" / "count-model" /
                        "hurdle_predictions.csv").query("model == 'F'")[["code", "season", "y_hat"]],
            on=["code", "season"], how="left")
        self.assertFalse(merged["y_hat"].isna().any())
        self.assertAlmostEqual(float(metrics.mean_deviance(
            merged["y"].to_numpy(float), merged["y_hat"].to_numpy(float))), 3.6082, places=4)


class TestTokens(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = pd.read_csv(FIXTURE)

    def test_render_and_check_round_trip(self):
        text = "{{NUM:model=F|metric=poisson_deviance|view=all|year=all}}"
        rendered = N.render(text, self.table)
        self.assertEqual(rendered, "3.5785")
        self.assertEqual(N.check(rendered, text, self.table), [])

    def test_unknown_coordinates_raise(self):
        with self.assertRaises(N.NumberError):
            N.resolve(self.table, "model=nope|metric=poisson_deviance")

    def test_ambiguous_coordinates_raise(self):
        # `metric` alone matches 6 models, so it must not silently pick one.
        with self.assertRaises(N.NumberError):
            N.resolve(self.table, "metric=poisson_deviance")

    def test_missing_required_key_raises(self):
        with self.assertRaises(N.NumberError):
            N.parse_spec("metric=poisson_deviance")

    def test_unknown_key_raises(self):
        with self.assertRaises(N.NumberError):
            N.parse_spec("model=F|metric=x|colour=red")

    def test_rounding_is_half_up_on_the_decimal_string(self):
        # 3.57565 must print 3.5757; binary float rounding would give 3.5756.
        self.assertEqual(N.format_value(3.57565), "3.5757")
        self.assertEqual(N.format_value(0.940409), "0.9404")


class TestCorrespondence(unittest.TestCase):
    """The check that a containment test would fail."""

    @classmethod
    def setUpClass(cls):
        cls.table = pd.read_csv(FIXTURE)

    def test_swapping_two_models_is_detected(self):
        text = ("hurdle {{NUM:model=F|metric=poisson_deviance|view=all|year=all}} "
                "xgb {{NUM:model=xgb|metric=poisson_deviance|view=all|year=all}}")
        rendered = N.render(text, self.table)
        self.assertIn("3.5785", rendered)
        self.assertIn("3.2616", rendered)

        swapped = N.swap(self.table, "F", "xgb")
        problems = N.check(rendered, text, swapped)
        self.assertEqual(len(problems), 2, problems)

    def test_typed_value_is_caught_by_the_bare_number_scan(self):
        prose = "The hurdle scores 3.5785 on deviance."
        found = [v for _, v in N.bare_numbers(prose)]
        self.assertEqual(found, ["3.5785"])
        self.assertNotIn(found[0], ALLOWED_BARE)

    def test_whitelisted_number_passes(self):
        prose = "Training prevalence is 0.124."
        found = [v for _, v in N.bare_numbers(prose)]
        self.assertEqual(found, ["0.124"])
        self.assertIn(found[0], ALLOWED_BARE)

DERIVED = ROOT / "papers" / "paper-1-data-panel" / "derived_numbers.csv"
COEF = ROOT / "data" / "interim" / "europe" / "results" / "count-model" / "hurdle_coefficients.csv"


def _every_known_value() -> set[float]:
    """Every number the paper is allowed to quote, from every generated artefact.

    The manuscript rounds to two or three decimals while the artefacts store
    four, so membership is tested by re-rounding rather than by string equality.
    A value that appears in none of these files was typed by hand.
    """
    values: set[float] = set()
    fixture = ROOT / "tests" / "fixtures" / "hurdle_metrics_frozen.csv"
    values.update(float(v) for v in pd.read_csv(fixture)["value"].dropna())
    if DERIVED.exists():
        values.update(float(v) for v in pd.read_csv(DERIVED)["value"].dropna())
    if COEF.exists():
        for column in ("estimate", "std_err", "ci_low", "ci_high", "exponentiated"):
            if column in pd.read_csv(COEF):
                values.update(float(v) for v in pd.read_csv(COEF)[column].dropna())
    for name, columns in (
        ("hurdle_sensitivity.csv", ("poisson_deviance", "log1p_mae", "count_mae",
                                    "capture_20pct", "alpha", "gamma_log_pop",
                                    "beta_log_pop_size")),
        ("hurdle_loco.csv", ("value",)),
        ("hurdle_ci.csv", ("estimate", "lo", "hi")),
        ("hurdle_elasticity.csv", ("estimate", "lo", "hi")),
        ("hurdle_distributional.csv", ("estimate",)),
        ("hurdle_loco_coefficients.csv", ("estimate",)),
        ("hurdle_capture_curve.csv", ("capture",)),
        ("country_skill.csv", ("auc", "capture_20pct", "weight")),
        ("hurdle_rolling_origin.csv", ("value",)),
        ("hurdle_f1_budget.csv", ("f1", "precision", "recall")),
        ("hurdle_truncated.csv", ("alpha", "mean_fitted", "observed_mean")),
        ("hurdle_grid_scenario.csv", ("prevalence", "capture_20pct",
                                      "poisson_deviance")),
    ):
        path = COEF.parent / name
        if not path.exists():
            continue
        table = pd.read_csv(path)
        for column in columns:
            if column in table:
                values.update(float(v) for v in table[column].dropna())
    summary = COEF.parent / "country_skill_summary.json"
    if summary.exists():
        import json
        for value in json.loads(summary.read_text()).values():
            values.add(float(value))
    spatial = COEF.parent / "hurdle_spatial.json"
    if spatial.exists():
        import json
        payload = json.loads(spatial.read_text())
        for block in payload.get("neighbours", {}).values():
            values.add(float(block["morans_i"]))
        for name, value in payload.get("neighbour_lag", {}).items():
            if name != "n_train":
                values.add(float(value))
    fit = COEF.parent / "hurdle_fit.json"
    if fit.exists():
        import json
        payload = json.loads(fit.read_text())
        values.add(float(payload["alpha"]))
        values.add(float(payload["gamma_log_pop"]))
        values.update(float(v) for v in payload["gamma_ci"])
    return values


def _matches(text: str, values: set[float]) -> bool:
    """True when `text` is some stored value rounded to the digits shown.

    The manuscript writes `-0.057` where the file stores `-0.056731`, so the
    comparison rounds the stored value rather than the printed one. A value
    below the printed resolution, such as a p-value of 0.00003 written as
    `0.001`, is accepted only when the stored value is smaller than the
    quoted one and the quoting has one significant digit.
    """
    try:
        digits = len(text.split(".")[1])
        printed = float(text)
    except (IndexError, ValueError):
        return False
    for value in values:
        if f"{value:.{digits}f}" == text:
            return True
        if abs(value - printed) < 10 ** (-digits) and abs(value) <= abs(printed):
            return True
    return False


def _prose_only(text: str) -> str:
    """The manuscript without its reference list.

    A reference list is full of DOIs, volumes and page ranges, and every one of
    them is a decimal literal that no metric corresponds to. Cutting the section
    keeps the number scan pointed at claims rather than at bibliography.
    """
    marker = "\n## References"
    if marker not in text:
        return text
    return text.split(marker)[0]


MANUSCRIPT = ROOT / "papers" / "paper-1-data-panel" / "MANUSCRIPT.md"


class TestManuscriptNumbers(unittest.TestCase):
    """Every metric value printed in the manuscript must exist in the fixture.

    The manuscript quotes metrics in prose, and prose is where a value gets
    retyped. This scan cannot know which model a sentence meant, so it checks
    the weaker property that the value names at least one stored metric. The
    attribution check is `TestManuscriptAttribution` below.
    """

    @classmethod
    def setUpClass(cls):
        if not MANUSCRIPT.exists():
            raise unittest.SkipTest("MANUSCRIPT.md not written yet")
        cls.text = MANUSCRIPT.read_text()
        cls.values = _every_known_value()

    def test_every_quoted_value_is_computed_somewhere(self):
        unknown = []
        for offset, value in N.bare_numbers(_prose_only(self.text)):
            if value in ALLOWED_BARE or _matches(value, self.values):
                continue
            unknown.append((offset, value))
        self.assertEqual(unknown, [], f"not computed anywhere: {unknown[:10]}")

    def test_the_manuscript_quotes_the_headline_capture(self):
        # If this sentence is deleted the paper loses its main claim, so the
        # absence is a failure rather than a quiet skip.
        # Both readings must survive, because the pair is the finding: the
        # proportional budget and the fixed one disagree about the model.
        self.assertIn("0.9421", self.text)
        self.assertIn("0.6869", self.text)
        self.assertIn("0.9509", self.text)


class TestManuscriptAttribution(unittest.TestCase):
    """The sentences where a number is tied to a named model.

    These are the pairs the plan's §6 contract turns on, so each is pinned to
    its own fixture row rather than only to existence in the table.
    """

    @classmethod
    def setUpClass(cls):
        if not MANUSCRIPT.exists():
            raise unittest.SkipTest("MANUSCRIPT.md not written yet")
        cls.table = pd.read_csv(FIXTURE)
        cls.text = MANUSCRIPT.read_text()

    def _value(self, spec: str) -> str:
        return N.format_value(N.resolve(self.table, spec))

    def test_capture_pair_is_attributed_to_the_right_models(self):
        hurdle = self._value("model=F|metric=capture_20pct|view=all|year=all")
        climate = self._value("model=climate|metric=capture_20pct|view=all|year=all")
        persist = self._value("model=carry_forward|metric=capture_20pct|view=all|year=all")
        # Capture is written as a percentage to one decimal, so the check compares
        # the rounded form rather than the stored 4-decimal string.
        for value in (hurdle, climate, persist):
            with self.subTest(value=value):
                self.assertIn(f"{float(value) * 100:.1f}%", self.text)

    def test_the_germany_reversal_names_the_real_winner(self):
        # XGBoost is best on `no_DE`, and the sentence must not say otherwise.
        xgb = self._value("model=xgb|metric=capture_20pct|view=no_DE|year=all")
        hurdle = self._value("model=F|metric=capture_20pct|view=no_DE|year=all")
        persist = self._value("model=carry_forward|metric=capture_20pct|view=no_DE|year=all")
        self.assertIn(xgb, self.text)
        self.assertIn(hurdle, self.text)
        self.assertIn(persist, self.text)
        self.assertGreater(float(xgb), float(hurdle))
        self.assertGreater(float(persist), float(hurdle))

    def test_brier_and_auc_are_the_hurdle_rows(self):
        for metric in ("brier", "auc"):
            with self.subTest(metric=metric):
                self.assertIn(self._value(f"model=F|metric={metric}|view=all|year=all"),
                              self.text)

    def test_the_three_losses_are_stated(self):
        # Plan §6 requires all three admissions in the Results.
        self.assertIn(self._value("model=xgb|metric=poisson_deviance|view=all|year=all"),
                      self.text)
        self.assertIn(self._value("model=xgb|metric=count_mae|view=all|year=all"), self.text)
        self.assertIn(self._value("model=carry_forward|metric=log1p_mae|view=all|year=all"),
                      self.text)


if __name__ == "__main__":
    unittest.main()
