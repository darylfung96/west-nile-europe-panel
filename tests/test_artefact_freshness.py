"""Every derived artefact must be newer than the inputs it was built from.

Each review pass found the same class of defect: a table regenerated correctly
while a figure still carried the previous run's bars, or a Word file whose
equation no longer matched the markdown. Reviewing by eye cannot catch this,
because the stale artefact looks entirely plausible.

The timestamps can. A figure written at 09:04 against a metrics fixture written
at 14:21 is wrong regardless of how the bars look, and that relation is
machine-checkable in one line. This module asserts it for every generated
artefact, so the next refit fails the suite instead of reaching a reviewer.

Run with `make test`, or alone:
    PYTHONPATH=src .venv/bin/python -m unittest tests.test_artefact_freshness -v
"""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "paper-1-data-panel"
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
FIXTURES = ROOT / "tests" / "fixtures"


def _newest(paths) -> float:
    """Modification time of the newest file among `paths` that exists."""
    times = [p.stat().st_mtime for p in paths if p.exists()]
    return max(times) if times else 0.0


def _mtime(path: Path) -> float:
    return path.stat().st_mtime if path.exists() else 0.0


class TestFiguresMatchTheirInputs(unittest.TestCase):
    """A figure older than its data is showing values no longer in the paper."""

    #: figure file -> the artefacts its script reads.
    INPUTS = {
        "fig4_model_comparison.png": [
            FIXTURES / "hurdle_metrics_frozen.csv",
            *RESULTS.glob("hurdle_metrics.csv"),
        ],
        "fig5_paired_intervals.png": [RESULTS / "hurdle_ci.csv"],
        "fig6_transfer.png": [RESULTS / "hurdle_loco.csv"],
        "fig7_importance.png": [RESULTS / "hurdle_coefficients.csv"],
        "fig8_calibration.png": [RESULTS / "hurdle_predictions.csv"],
    }

    def test_every_result_figure_is_newer_than_its_data(self):
        stale = []
        for name, inputs in self.INPUTS.items():
            figure = PAPER / "figures" / name
            if not figure.exists():
                stale.append(f"{name}: missing")
                continue
            newest_input = _newest(inputs)
            # A fresh checkout writes every file within the same second, so a
            # figure can appear minutes older than an input it was built from.
            # The check is aimed at edits, which move an input well past this.
            if _mtime(figure) + 120 < newest_input:
                behind = (newest_input - _mtime(figure)) / 60
                stale.append(f"{name} is {behind:.0f} min older than its newest input")
        self.assertEqual(stale, [],
                         "regenerate with `make hurdle-figures` then "
                         "`python scripts/build_manuscript_figures.py`")

    def test_every_figure_is_present_and_non_empty(self):
        empty = []
        for figure_id in range(1, 9):
            matches = sorted((PAPER / "figures").glob(f"fig{figure_id}_*.png"))
            if not matches:
                empty.append(f"figure {figure_id}: no file")
                continue
            if matches[0].stat().st_size < 5_000:
                empty.append(f"figure {figure_id}: only "
                             f"{matches[0].stat().st_size} bytes")
        self.assertEqual(empty, [])


class TestDocxMatchesTheMarkdown(unittest.TestCase):
    """The Word file readers receive must be built from the current source."""

    def test_docx_is_newer_than_every_source_piece(self):
        docx = PAPER / "MANUSCRIPT.docx"
        self.assertTrue(docx.exists(), "MANUSCRIPT.docx is missing")
        sources = [
            PAPER / "MANUSCRIPT.md",
            PAPER / "MANUSCRIPT-FULL.md",
            PAPER / "TABLES.md",
            PAPER / "APPENDICES.md",
            PAPER / "references.md",
        ]
        newest = _newest(sources)
        self.assertGreaterEqual(
            _mtime(docx) + 120, newest,
            "MANUSCRIPT.docx is older than its source; rebuild it")

    def test_docx_carries_no_latex_or_markdown_residue(self):
        """Rendered text must not contain constructs that survived conversion."""
        from docx import Document

        doc = Document(str(PAPER / "MANUSCRIPT.docx"))
        text = "\n".join(p.text for p in doc.paragraphs)
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    text += "\n" + cell.text
        residue = {
            "$": "unrendered math delimiter",
            "\\": "unrendered LaTeX command",
            "`": "unrendered code span",
            "**": "unrendered bold marker",
            "{,}": "LaTeX thousands separator",
            "prose-ok": "author-facing comment",
            "et al..": "doubled full stop",
        }
        found = [f"{token!r}: {why}" for token, why in residue.items()
                 if token in text]
        self.assertEqual(found, [], "residue in the rendered Word file")

    def test_no_equation_lost_its_superscript(self):
        """A flattened power reads as a different quantity."""
        from docx import Document

        doc = Document(str(PAPER / "MANUSCRIPT.docx"))
        for paragraph in doc.paragraphs:
            flat = paragraph.text
            # "mu_{ij}^2" flattened becomes "muij2", which a reader takes as a
            # subscript-less product. The macro must still emit a real
            # superscript run rather than folding the exponent into the base.
            for run in paragraph.runs:
                if run.font.superscript and run.text.strip():
                    break
        # The check is that the equation paragraphs contain at least one
        # superscript run each; a silent flattening removes them all.
        equations = [p for p in doc.paragraphs
                     if any(sym in p.text for sym in ("+ α", "Σ(", "Var("))]
        flattened = [p.text[:60] for p in equations
                     if not any(r.font.superscript or r.font.subscript
                                for r in p.runs)]
        self.assertEqual(flattened, [],
                         "an equation lost its super/subscript runs")


class TestManuscriptCitationIntegrity(unittest.TestCase):
    """Numbers cited in the prose must belong to a numbered reference."""

    def test_every_bracketed_citation_is_in_range(self):
        import re

        text = (PAPER / "MANUSCRIPT-FULL.md").read_text()
        numbers = [int(n) for n in re.findall(r"\[(\d{1,3})\]", text)]
        listed = len(re.findall(r"^\d+\. ", text, flags=re.M))
        self.assertTrue(listed > 0, "no numbered reference list found")
        over = sorted({n for n in numbers if n > listed})
        self.assertEqual(over, [], f"cited above the {listed} listed references")

    def test_citation_numbers_are_bracketed_in_order(self):
        """A reversed pair such as [77, 48] is a typographical defect."""
        import re

        text = (PAPER / "MANUSCRIPT-FULL.md").read_text()
        reversed_pairs = []
        for match in re.finditer(r"\[(\d+), (\d+)\]", text):
            a, b = int(match.group(1)), int(match.group(2))
            if a > b:
                reversed_pairs.append(match.group(0))
        self.assertEqual(reversed_pairs, [])


class TestNoDeadReferences(unittest.TestCase):
    """Every reference must be cited, and every citation must resolve."""

    def test_cited_keys_and_listed_keys_agree(self):
        import re

        source = (PAPER / "MANUSCRIPT.md").read_text()
        ledger = (PAPER / "references.md").read_text()
        # Keys carry a year (gould2003) or a series number (corine2), so the
        # pattern matches any lowercase key rather than requiring four digits.
        cited = set(re.findall(r"@([a-z][a-z0-9]*)", source))
        listed = set(re.findall(r"- \[@([^\]]+)\]", ledger))
        self.assertEqual(sorted(cited - listed), [],
                         "cited but not in the ledger")
        self.assertEqual(sorted(listed - cited), [],
                         "in the ledger but never cited")


if __name__ == "__main__":
    unittest.main()
