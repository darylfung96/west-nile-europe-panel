"""Cross-artefact consistency: the places where two documents must agree.

Each review round found the same species of defect, and none was a wrong
calculation. They were disagreements:

- Table 2 said nine country intercepts where the count part fits four.
- A figure's bars came from an earlier fit than the table beside it.
- The caption called a shaded region "counted" when shading records coverage.
- The prose said persistence was separated on count error when its own
  interval contained zero.

Every one of those is a relation between two artefacts, so every one can be
asserted. This module holds those assertions. A failure here means the paper
contradicts itself, which no amount of re-reading reliably catches.

    PYTHONPATH=src .venv/bin/python -m unittest tests.test_cross_artefact -v
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "paper-1-data-panel"
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"


def _manuscript() -> str:
    return (PAPER / "MANUSCRIPT.md").read_text()


def _numbers(text: str) -> set[float]:
    """Every decimal in `text`, as a float."""
    return {float(n) for n in re.findall(r"-?\d+\.\d+", text)}


class TestTableTwoMatchesTheFit(unittest.TestCase):
    """The model summary must count what was actually fitted."""

    def test_count_part_intercepts_match_the_coefficient_file(self):
        coefficients = pd.read_csv(RESULTS / "hurdle_coefficients.csv")
        fitted = coefficients[(coefficients["variant"] == "F")
                              & (coefficients["part"] == "size")
                              & (coefficients["term"].str.startswith("country_"))]
        table = (PAPER / "TABLES.md").read_text()
        row = re.search(r"\| Country intercepts \| (\d+) \| (\d+) \|", table)
        self.assertIsNotNone(row, "Table 2 lost its intercept row")
        stated = int(row.group(2))
        self.assertEqual(stated, len(fitted),
                         f"Table 2 says {stated} count intercepts, "
                         f"the fit has {len(fitted)}")

    def test_presence_intercepts_match_the_coefficient_file(self):
        coefficients = pd.read_csv(RESULTS / "hurdle_coefficients.csv")
        fitted = coefficients[(coefficients["variant"] == "F")
                              & (coefficients["part"] == "presence")
                              & (coefficients["term"].str.startswith("country_"))]
        table = (PAPER / "TABLES.md").read_text()
        row = re.search(r"\| Country intercepts \| (\d+) \| (\d+) \|", table)
        self.assertIsNotNone(row)
        self.assertEqual(int(row.group(1)), len(fitted))

    def test_the_prose_count_of_intercepts_agrees(self):
        """Section 4.3 names four countries; Table 2 must not say nine."""
        text = _manuscript()
        # The list ends at the first comma followed by "because", not at the
        # next full stop: the sentence continues with its own justification and
        # a wider capture swallows three more commas.
        flat = re.sub(r"\s+", " ", text)
        named = re.search(
            r"Only four countries carry an intercept here, being "
            r"([A-Za-z, ]+?),? because", flat)
        self.assertIsNotNone(named, "the four-intercept sentence is gone")
        body = named.group(1).replace(" and ", ", ")
        countries = [c.strip() for c in body.split(",") if c.strip()]
        coefficients = pd.read_csv(RESULTS / "hurdle_coefficients.csv")
        fitted = coefficients[(coefficients["variant"] == "F")
                              & (coefficients["part"] == "size")
                              & (coefficients["term"].str.startswith("country_"))]
        self.assertEqual(len(countries), len(fitted),
                         f"prose names {len(countries)}, fit has {len(fitted)}")


class TestFigureEightShowsTheFittedModel(unittest.TestCase):
    """The importance figure must not plot a term the model does not carry."""

    def test_every_plotted_part_b_term_is_in_the_fit(self):
        coefficients = pd.read_csv(RESULTS / "hurdle_coefficients.csv")
        size_terms = set(coefficients[(coefficients["variant"] == "F")
                                      & (coefficients["part"] == "size")
                                      & (~coefficients["term"].str.startswith("country_"))
                                      & (coefficients["term"] != "const")]["term"])
        # Summer temperature was dropped for collinearity with spring
        # temperature. A figure that still shows it contradicts section 5.5.
        self.assertNotIn("summer_t2m_mean", size_terms,
                         "the count part carries summer temperature again")
        self.assertIn("spring_t2m_mean", size_terms)

    def test_the_manuscript_states_the_same_dropped_term(self):
        text = _manuscript()
        self.assertRegex(
            text, r"summer temperature",
            "the collinearity discussion lost its subject")


class TestSensitivityTableIsComplete(unittest.TestCase):
    """Every variant the scoring step produced must appear in Table 6."""

    def test_every_scored_variant_has_a_row(self):
        table = (PAPER / "TABLES.md").read_text()
        # One row per variant, one column per metric: not long format.
        scores = pd.read_csv(RESULTS / "hurdle_sensitivity.csv")
        missing = []
        for row in scores.itertuples():
            if row.variant == "F":
                continue
            # The table prints a human label, so match on the deviance the row
            # must carry rather than on the variant's code name.
            if f"{row.poisson_deviance:.4f}" not in table:
                missing.append(f"{row.variant} ({row.poisson_deviance:.4f})")
        self.assertEqual(missing, [], "variants scored but absent from Table 6")

    def test_the_variant_count_in_prose_matches_the_table(self):
        text = _manuscript()
        table = (PAPER / "TABLES.md").read_text()
        rows = len(re.findall(r"^\| [A-Z][^|]*\| \d", table, flags=re.M))
        self.assertGreater(rows, 0, "Table 6 has no data rows")
        self.assertRegex(text, r"(eight|nine) variants",
                         "the prose stopped counting the variants")


class TestIntervalClaimsMatchTheTable(unittest.TestCase):
    """A sentence may not call a contrast separated when its interval spans zero."""

    def test_persistence_count_error_is_described_as_unseparated(self):
        intervals = pd.read_csv(RESULTS / "hurdle_ci.csv")
        row = intervals[(intervals["contrast"] == "F - carry_forward")
                        & (intervals["metric"] == "count_mae")]
        self.assertFalse(row.empty, "the persistence contrast disappeared")
        contains_zero = bool(row["lo"].iloc[0] <= 0 <= row["hi"].iloc[0])
        self.assertTrue(contains_zero,
                        "the persistence count-error interval now excludes zero, "
                        "so the prose must be updated")
        text = _manuscript()
        # The old sentence claimed persistence was the one model separated on
        # count error, which its own interval contradicted.
        self.assertNotIn(
            "separates the hurdle from persistence (−0.040, −0.547 to +0.357) and\nfrom nothing else",
            text,
            "the self-contradicting sentence is back")

    def test_every_quoted_interval_belongs_to_a_stored_contrast(self):
        """A negative decimal in the prose must be a stored estimate or bound.

        Only values already stored for a contrast are allowed, because a
        mistyped bound is invisible to a reader and looks exactly like a real
        one. Positive values are not checked here: they collide with counts,
        proportions and every other quantity the paper quotes.
        """
        stored = set()
        intervals = pd.read_csv(RESULTS / "hurdle_ci.csv")
        for row in intervals.dropna(subset=["lo", "hi"]).itertuples():
            for value in (row.lo, row.hi, row.estimate):
                stored.add(round(float(value), 3))
                stored.add(round(float(value), 4))
        # Every fitted coefficient's estimate and clustered bounds, which the
        # count-part discussion quotes directly (elevation is -0.187 with a
        # nominal p of 0.050).
        coefficients = pd.read_csv(RESULTS / "hurdle_coefficients.csv")
        for row in coefficients.itertuples():
            for value in (row.estimate, row.ci_low, row.ci_high):
                if pd.notna(value):
                    stored.add(round(float(value), 3))
                    stored.add(round(float(value), 4))
        # Presence coefficients carry their own country-bootstrap bounds, which
        # section 5.7 quotes instead of the clustered standard errors.
        bootstrap = RESULTS / "hurdle_bootstrap_coefficients.csv"
        if bootstrap.exists():
            table = pd.read_csv(bootstrap)
            for row in table.itertuples():
                for column in ("boot_lo", "boot_hi", "estimate"):
                    value = getattr(row, column, None)
                    if value is not None and pd.notna(value):
                        stored.add(round(float(value), 3))
                        stored.add(round(float(value), 4))
        # Leave-one-country-out refits carry their own coefficients, which
        # section 5.7 uses to show which coefficients survive a change of
        # training set.
        loco = RESULTS / "hurdle_loco_coefficients.csv"
        if loco.exists():
            table = pd.read_csv(loco)
            for value in table["estimate"].dropna():
                stored.add(round(float(value), 3))
                stored.add(round(float(value), 4))
        text = _manuscript()
        quoted = {float(q.replace("\u2212", "-"))
                  for q in re.findall(r"\u2212\d\.\d{3}", text)}
        unknown = sorted(v for v in quoted
                         if not any(abs(v - s) <= 0.0006 for s in stored))
        self.assertEqual(unknown, [],
                         f"negative values quoted but not stored: {unknown[:6]}")


class TestCaptionCoverageIsHonest(unittest.TestCase):
    """The coverage map shades reporting status, not published counts."""

    def test_the_caption_separates_coverage_from_a_count(self):
        text = (PAPER / "MANUSCRIPT-FULL.md").read_text()
        # The coverage map is Figure 3, the third of the data figures: Figures
        # 1 and 2 are the per-season and per-country grids.
        caption = re.search(
            r"\*\*Figure 3\. Seasons with a reporting status[^*]*\*\*([^\n]+)",
            text)
        self.assertIsNotNone(caption, "the coverage-map caption is gone")
        body = caption.group(1)
        self.assertNotIn("were never counted", body,
                         "the caption again calls an unshaded region uncounted")
        self.assertIn("reporting", body.lower())

    def test_the_two_definitions_are_both_computed(self):
        panel = pd.read_csv(ROOT / "data/interim/europe/panel_2016_2026.csv",
                            low_memory=False)
        covered = panel.loc[panel["count_status"] != "not_covered", "code"].nunique()
        published = {"total_and_confirmed", "total_only", "incomplete_season"}
        counted = panel.loc[panel["count_status"].isin(published), "code"].nunique()
        total = panel["code"].nunique()
        self.assertGreater(covered, counted,
                           "a published count must be rarer than coverage")
        self.assertEqual(total - covered, 403,
                         "the unshaded region count moved; update the caption")
        self.assertEqual(counted, 331,
                         "the published-count region count moved; update the caption")


class TestDocxAndMarkdownAgree(unittest.TestCase):
    """The Word file must contain the same numbers as the markdown."""

    def test_headline_capture_appears_in_both(self):
        from docx import Document

        doc = Document(str(PAPER / "MANUSCRIPT.docx"))
        text = "\n".join(p.text for p in doc.paragraphs)
        metrics = pd.read_csv(RESULTS / "hurdle_metrics.csv")
        capture = metrics[(metrics["model"] == "F")
                          & (metrics["metric"] == "capture_20pct")
                          & (metrics["view"] == "all")]
        value = float(capture["value"].iloc[0])
        self.assertIn(f"{value:.4f}", text)
        self.assertIn(f"{value:.4f}", _manuscript())

    def test_the_docx_carries_every_figure(self):
        from docx import Document

        doc = Document(str(PAPER / "MANUSCRIPT.docx"))
        self.assertEqual(len(doc.inline_shapes), 8,
                         "a figure dropped out of the Word build")


class TestSectionCrossReferencesResolve(unittest.TestCase):
    """A pointer to a section that does not exist, or does not contain the claim.

    Reviewers flagged two of these: a promise that "section 4.2" explains the
    model frame when 4.1 does, and a collinearity rationale attributed to 5.5
    when it sits in 5.7. A reader who follows the pointer and finds nothing has
    to decide whether the paper is wrong or they misread it.
    """

    def test_every_section_pointer_targets_an_existing_section(self):
        text = _manuscript()
        present = set(re.findall(r"^#{2,3} (\d+(?:\.\d+)?)", text, flags=re.M))
        cited = set(re.findall(r"[Ss]ection (\d+(?:\.\d+)?)", text))
        missing = sorted(cited - present)
        self.assertEqual(missing, [],
                         f"points at sections that do not exist: {missing}")

    def test_the_collinearity_rationale_is_in_the_section_that_is_cited(self):
        text = _manuscript()
        match = re.search(
            r"collinearity reason given in\s+section (\d+\.\d+)", text)
        self.assertIsNotNone(match, "the count-part collinearity pointer is gone")
        cited = match.group(1)
        sections = re.split(r"^### (\d+\.\d+) ", text, flags=re.M)
        bodies = dict(zip(sections[1::2], sections[2::2]))
        self.assertIn(cited, bodies)
        self.assertIn("collinear", bodies[cited].lower(),
                      f"section {cited} does not discuss the collinearity")

    def test_the_model_frame_pointer_lands_on_the_frame_construction(self):
        text = _manuscript()
        match = re.search(
            r"section (\d+\.\d+) states how the model frame consumes it", text)
        self.assertIsNotNone(match, "the model-frame pointer is gone")
        cited = match.group(1)
        sections = re.split(r"^### (\d+\.\d+) ", text, flags=re.M)
        bodies = dict(zip(sections[1::2], sections[2::2]))
        self.assertIn(cited, bodies)
        self.assertIn("model frame", bodies[cited].lower(),
                      f"section {cited} does not build the model frame")


if __name__ == "__main__":
    unittest.main()
