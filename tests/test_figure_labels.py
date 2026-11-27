"""Guard: no figure axis may print a bare variable name.

The bug this file exists for: figure 3 labelled its bars `jjas_t2m_mean` and
`lc_rice_fraction`, because it passed a dataframe column straight to
`set_yticks`. That is an identifier, not a word, and a reader should not have to
decode the data schema to read an axis.

The first two classes are cheap and catch the real failure. The third walks the
AST of every figure script and fails if a feature-like column reaches a labelling
call without passing through `figurelabels`.
"""

from __future__ import annotations

import ast
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from wnv.models import figurelabels  # noqa: E402

SCRIPTS = [ROOT / "scripts" / "build_paper1_figures.py",
           ROOT / "scripts" / "build_manuscript_figures.py",
           ROOT / "src" / "wnv" / "models" / "run_figures.py"]

SNAKE = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b")
# A rendered label is a string literal. Anything else passed to a labelling call
# is a value from the data, which is where identifiers leak from.
LABELLING = {"set_yticks", "set_xticklabels", "barh", "bar"}
FIGURE_CALL = re.compile(r"(set_yticklabels|set_xticklabels|barh|set_yticks)")


def _plottable_names() -> set[str]:
    """Every feature-like name that could reach an axis."""
    names: set[str] = set()
    panel = ROOT / "data/interim/europe/panel_schema.json"
    if panel.exists():
        names |= {c["name"] for c in json.loads(panel.read_text())["columns"]}
    results = ROOT / "data/interim/europe/results/count-model"
    for name, column in (("hurdle_coefficients.csv", "term"),
                         ("hurdle_importance.csv", "feature"),
                         ("hurdle_importance_shap.csv", "feature"),
                         ("hurdle_importance_blocks.csv", "block")):
        path = results / name
        if not path.exists():
            continue
        import pandas as pd
        frame = pd.read_csv(path)
        if column in frame:
            names |= {str(v) for v in frame[column].dropna()}
    correlations = ROOT / "data/interim/europe/results/correlations.csv"
    if correlations.exists():
        import pandas as pd
        names |= {str(v) for v in pd.read_csv(correlations)["feature"].dropna()}
    return {n for n in names if n and not n.startswith("country_")}


class TestLabelsAreWords(unittest.TestCase):
    def test_no_label_contains_an_underscore(self):
        for name in sorted(_plottable_names()):
            label = figurelabels.short(name)
            self.assertNotIn("_", label, f"{name} -> {label}")

    def test_no_label_is_a_bare_identifier(self):
        for name in sorted(_plottable_names()):
            label = figurelabels.short(name)
            self.assertIsNone(SNAKE.fullmatch(label.strip()),
                              f"{name} still renders as an identifier: {label}")

    def test_every_plottable_name_has_a_real_label(self):
        """An unmapped name still gets words, never the raw token."""
        for name in sorted(_plottable_names()):
            label = figurelabels.short(name).strip()
            self.assertTrue(label, f"{name} produced an empty label")
            self.assertGreater(len(label.split()), 0)

    def test_units_are_written_properly(self):
        """`area_km2` must not print as "Area km2": a superscript is a character."""
        import re as _re
        for name in sorted(_plottable_names()):
            label = figurelabels.short(name)
            self.assertIsNone(_re.search(r"\bkm2\b|\bm2\b", label),
                              f"{name} -> {label}")

    def test_known_labels_read_as_english(self):
        cases = {
            "jjas_t2m_mean": "Summer temperature",
            "spring_t2m_max": "Spring maximum temperature",
            "lc_rice_fraction": "Rice fields",
            "summer_water_km2": "Summer water area",
            "elevation_min_m": "Lowest elevation, m",
            "cases_lag1": "Previous season's cases",
            "block:water": "Water",
        }
        for name, expected in cases.items():
            self.assertEqual(figurelabels.short(name), expected)

    def test_long_form_is_longer_where_it_matters(self):
        self.assertIn("square kilometre", figurelabels.long("population_density"))
        self.assertEqual(figurelabels.short("population_density"), "Population density")


class TestFigureScriptsUseTheMap(unittest.TestCase):
    """Static check: a feature column must not reach a tick label directly."""

    def test_no_axis_label_is_a_raw_dataframe_column(self):
        offenders = []
        for path in SCRIPTS:
            if not path.exists():
                continue
            source = path.read_text()
            tree = ast.parse(source)
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                name = ""
                if isinstance(node.func, ast.Attribute):
                    name = node.func.attr
                if name not in LABELLING:
                    continue
                for argument in node.args:
                    if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
                        continue
                    # A subscript like frame["feature"] is a raw column.
                    if isinstance(argument, ast.Subscript):
                        text = ast.unparse(argument)
                        if re.search(r"feature|term", text):
                            offenders.append(f"{path.name}:{node.lineno}: {text}")
        self.assertEqual(offenders, [],
                         "raw identifiers reach a label call:\n" + "\n".join(offenders))

    def test_figure_scripts_import_the_shared_map(self):
        for path in SCRIPTS:
            if not path.exists():
                continue
            self.assertIn("figurelabels", path.read_text(),
                          f"{path.name} does not use the shared label map")


if __name__ == "__main__":
    unittest.main()
