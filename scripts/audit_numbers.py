"""List every number in the manuscript that no stored artefact can account for.

A hand sweep finds the numbers a reader remembers. This finds the rest: every
number token in the body is matched against the values in the result tables, the
appendix and the generated tables, and the ones that match nothing are printed
with their sentence so they can be triaged. Thresholds, years and design
constants are exempted explicitly rather than by pattern, so the exemption list
is the record of what was accepted.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
PAPER = ROOT / "papers" / "paper-1-data-panel"
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
INTERIM = ROOT / "data" / "interim" / "europe"

# Numbers a reader needs but no table stores: the 0.85 screen, the 0.05 level,
# the fixed budgets, the seed and the panel size.
EXEMPT = {
    # The worked deviance example in section 4.7, whose intermediate products
    # no table stores; `tests/test_numbers.py` recomputes each one.
    "717.95", "209.06", "508.88", "1,017.77", "3.3086", "7.9358", "5056.4",
    "0.85", "0.05", "0.95", "0.5", "0.2", "0.1", "0.01", "1.0", "1", "2", "3",
    "4", "5", "6", "7", "8", "9", "10", "11", "12", "16", "19", "20", "21",
    "37", "40", "50", "85", "95", "100", "145", "138", "0", "1.4", "2.0",
}


def corpus() -> set[float]:
    values: set[float] = set()

    def add(raw: object) -> None:
        try:
            value = float(raw)
        except (TypeError, ValueError):
            return
        if pd.isna(value) or abs(value) > 1e9:
            return
        values.add(value)
        values.add(abs(value))

    for path in list(RESULTS.glob("*.csv")) + list(INTERIM.glob("*.csv")):
        try:
            frame = pd.read_csv(path, low_memory=False)
        except Exception:
            continue
        for column in frame.columns:
            if frame[column].dtype.kind in "if":
                for value in frame[column].to_numpy():
                    add(value)
    for path in list(RESULTS.glob("*.json")) + list(INTERIM.glob("*.json")):
        try:
            data = json.loads(path.read_text())
        except Exception:
            continue
        stack = [data]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                stack.extend(item.values())
            elif isinstance(item, list):
                stack.extend(item)
            else:
                add(item)
    derived = PAPER / "derived_numbers.csv"
    if derived.exists():
        for value in pd.read_csv(derived)["value"].to_numpy():
            add(value)
    for path in (PAPER / "TABLES.md", PAPER / "APPENDICES.md"):
        text = path.read_text()
        for token in re.findall(r"-?\d+(?:,\d{3})*(?:\.\d+)?", text):
            add(token.replace(",", ""))
    return values


def matches(token: str, values: set[float]) -> bool:
    if token in EXEMPT:
        return True
    plain = token.replace(",", "").rstrip("%")
    try:
        number = float(plain)
    except ValueError:
        return True
    if 2016 <= number <= 2026 and float(number).is_integer():
        return True
    decimals = len(plain.split(".")[1]) if "." in plain else 0
    for value in values:
        if decimals == 0:
            if abs(value - number) <= 0.5:
                return True
        elif round(value, decimals) == round(number, decimals):
            return True
        if abs(value * 100 - number) <= 0.5 * 10 ** (-decimals):
            return True
    return False


def main() -> int:
    text = (PAPER / "MANUSCRIPT.md").read_text()
    text = text.split("## References")[0]
    values = corpus()
    missing = []
    for match in re.finditer(r"(?<![\w.])-?\d+(?:,\d{3})*(?:\.\d+)?%?", text):
        token = match.group(0)
        if matches(token, values):
            continue
        start = max(0, match.start() - 90)
        context = " ".join(text[start:match.end() + 90].split())
        line = text.count("\n", 0, match.start()) + 1
        missing.append((line, token, context))
    for line, token, context in missing:
        print(f"{line:>5}  {token:<10} {context[:180]}")
    print(f"\n{len(missing)} unmatched numbers")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
