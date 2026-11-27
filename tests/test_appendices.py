"""Tests for the appendices and for the naming rules the manuscript must obey.

Two rules from the plan are enforced here. Appendix A must describe exactly the
columns the panel has, so the codebook cannot describe a variable that was
dropped or omit one that was added. And no snake_case identifier may appear in
manuscript prose or in a table body outside Appendix A, because those are code
names rather than English and a reader outside this project cannot decode them.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "paper-1-data-panel"
SCHEMA = ROOT / "data" / "interim" / "europe" / "panel_schema.json"
APPENDICES = PAPER / "APPENDICES.md"
MANUSCRIPT = PAPER / "MANUSCRIPT.md"

# Two variables are built inside the model code and never appear in the panel.
BUILT_IN_CODE = {"log_pop_c", "y"}

SNAKE = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b")

# An identifier is allowed when it names a file, a directory, a make target, a
# model id from the metrics table, or a function. Those are all things a reader
# is meant to type rather than read as English.
ALLOWED_PATTERNS = [
    re.compile(r"^[a-z0-9_]+\.(py|csv|md|json|png|docx|parquet|xml)$"),
    re.compile(r"^(make|python|pip|git)$"),
]

# A backticked token is code the reader is meant to type or run, not English.
BACKTICKED = re.compile(r"`([^`]+)`")


def codebook_rows() -> dict[str, dict]:
    """The Appendix A table as {column name: {unit, description, source}}."""
    text = APPENDICES.read_text()
    start = text.index("## Appendix A")
    end = text.index("## Appendix B")
    rows: dict[str, dict] = {}
    header: list[str] | None = None
    for line in text[start:end].splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if set("".join(cells)) <= set("-: "):
            continue
        if header is None:
            header = cells
            continue
        name = cells[0].strip("`")
        rows[name] = dict(zip(header[1:], cells[1:]))
    return rows


class TestAppendixA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not APPENDICES.exists():
            raise unittest.SkipTest("APPENDICES.md not written yet")
        cls.rows = codebook_rows()

    def test_appendix_covers_exactly_the_panel_columns(self):
        schema = json.loads(SCHEMA.read_text())
        expected = {c["name"] for c in schema["columns"]}
        documented = set(self.rows) - BUILT_IN_CODE
        self.assertEqual(expected - documented, set(), "undocumented panel columns")
        self.assertEqual(documented - expected, set(), "documented but not in the panel")

    def test_appendix_documents_the_two_built_variables(self):
        for name in BUILT_IN_CODE:
            with self.subTest(name=name):
                self.assertIn(name, self.rows)

    def test_every_documented_column_has_a_description(self):
        for name, row in self.rows.items():
            with self.subTest(name=name):
                self.assertTrue(row.get("Description", "").strip(),
                                f"{name} has no description")

    def test_every_documented_column_has_a_unit(self):
        for name, row in self.rows.items():
            with self.subTest(name=name):
                self.assertTrue(row.get("Unit", "").strip(), f"{name} has no unit")

    def test_units_are_typeset_rather_than_raw_tokens(self):
        # The schema stores `degC` and `km2`; a journal prints °C and km².
        raw = {"degC", "km2", "m s-1", "persons per km2"}
        for name, row in self.rows.items():
            with self.subTest(name=name):
                self.assertNotIn(row.get("Unit", ""), raw)


class TestNoCodeNamesInProse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not MANUSCRIPT.exists():
            raise unittest.SkipTest("MANUSCRIPT.md not written yet")

    def _offenders(self, text: str, skip_tables: bool) -> list[str]:
        allowed = set(self._appendix_names())
        found = []
        in_display_math = False
        for lineno, line in enumerate(text.splitlines(), start=1):
            if line.strip() == "$$":
                in_display_math = not in_display_math
                continue
            if in_display_math or line.startswith("#"):
                continue
            if skip_tables and line.lstrip().startswith("|"):
                continue
            if line.lstrip().startswith("```"):
                continue
            # A LaTeX symbol such as \beta_0 is mathematics, not a code name.
            stripped = re.sub(r"\$[^$]*\$", " ", line)
            stripped = re.sub(r"\\[A-Za-z]+", " ", stripped)
            # Anything inside backticks is a command or a path, so it is code by
            # design. Only bare prose tokens are checked.
            stripped = BACKTICKED.sub(" ", stripped)
            for token in SNAKE.findall(stripped):
                if token in allowed:
                    continue
                if any(p.match(token) for p in ALLOWED_PATTERNS):
                    continue
                found.append(f"{lineno}: {token}")
        return found

    @staticmethod
    def _appendix_names() -> list[str]:
        if not APPENDICES.exists():
            return []
        return list(codebook_rows())

    def test_no_snake_case_in_manuscript_prose(self):
        offenders = self._offenders(MANUSCRIPT.read_text(), skip_tables=True)
        self.assertEqual(offenders, [], f"code names in prose: {offenders[:12]}")

    def test_no_snake_case_in_manuscript_table_bodies(self):
        offenders = self._offenders(MANUSCRIPT.read_text(), skip_tables=False)
        self.assertEqual(offenders, [], f"code names in tables: {offenders[:12]}")


GREEK = re.compile(r"\\?(alpha|beta|gamma|delta|mu|pi|sigma|tau|lambda|theta|"
                   r"Gamma|varepsilon|eta|rho|phi)")


class TestAppendixB(unittest.TestCase):
    """Every symbol the Methods use must be decodable from Appendix B alone."""

    @classmethod
    def setUpClass(cls):
        if not (APPENDICES.exists() and MANUSCRIPT.exists()):
            raise unittest.SkipTest("appendices not written yet")
        text = APPENDICES.read_text()
        start = text.index("## Appendix B")
        cls.appendix = text[start:]
        cls.manuscript = MANUSCRIPT.read_text()

    def _methods(self) -> str:
        start = self.manuscript.index("## 4 Methods")
        end = self.manuscript.index("## 5 Results")
        return self.manuscript[start:end]

    def test_every_greek_symbol_used_in_methods_is_in_appendix_b(self):
        used = {m.group(0).lstrip("\\") for m in GREEK.finditer(self._methods())}
        missing = sorted(s for s in used if f"\\{s}" not in self.appendix and s not in self.appendix)
        self.assertEqual(missing, [], f"symbols missing from Appendix B: {missing}")

    def test_every_metric_named_in_manuscript_is_in_appendix_b(self):
        metrics = ["Poisson deviance", "log1p", "Brier", "Capture", "AUC",
                   "calibration slope", "mean absolute error"]
        lowered = self.appendix.lower()
        for metric in metrics:
            with self.subTest(metric=metric):
                self.assertIn(metric.lower(), lowered,
                              f"{metric} not decoded in Appendix B")

    def test_every_metric_carries_an_ideal_direction(self):
        start = self.appendix.index("B.3 Metrics")
        block = self.appendix[start:]
        for direction in ("lower", "higher", "1.0"):
            with self.subTest(direction=direction):
                self.assertIn(direction, block)

    def test_acronyms_used_in_manuscript_are_expanded(self):
        # Uppercase runs that are not units or country codes; a reader meeting
        # these in the Methods needs the expansion once.
        wanted = ["AUC", "CI", "CORINE", "ECDC", "GLM", "JRC", "MAE", "NDVI",
                  "NUTS", "SRTM", "WNV"]
        for token in wanted:
            with self.subTest(token=token):
                self.assertIn(f"| {token} |", self.appendix)


if __name__ == "__main__":
    unittest.main()
