"""Assert that every A-to-F item is present in the built paper.

The review has 36 discrete requests. Re-reading the manuscript to check them is what
has already failed twice, so each one becomes a predicate over the assembled text and
appendix. A row that fails is a row that is not done.

Run: `make verify-a-f`.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "paper-1-data-panel"

BODY = (PAPER / "MANUSCRIPT-FULL.md").read_text()
APPENDIX = (PAPER / "APPENDICES.md").read_text()
BOTH = BODY + "\n" + APPENDIX


def has(*needles: str) -> tuple[bool, str]:
    """Every needle must appear in the body or the appendix."""
    missing = [n for n in needles if n not in BOTH]
    return (not missing, f"missing {missing}" if missing else "present")


def near(a: str, b: str, window: int = 400) -> tuple[bool, str]:
    """`a` and `b` must appear within `window` characters of each other.

    The window runs both ways, because a quantity is as often framed by the
    sentence before it as by the one after, and a one-way scan reports a
    present claim as missing.
    """
    for m in re.finditer(re.escape(a), BOTH):
        lo = max(0, m.start() - window)
        chunk = BOTH[lo: m.end() + window]
        if b in chunk:
            return True, f"{b!r} within {window} chars of {a!r}"
    return False, f"{b!r} not near {a!r}"




def requires_and_retracts(needle: str, retracted: str) -> tuple[bool, str]:
    """The corrected sentence is present and the withdrawn number is gone."""
    ok, detail = has(needle)
    return (ok and retracted not in BOTH, f"{detail}; {retracted} absent")
CHECKS: list[tuple[str, str, tuple[bool, str]]] = [
    # A
    ("A1", "roster frame over 16 countries, prevalence and capture reported",
     has("0.1075", "0.9499", "roster")),
    ("A2", "six count statuses and provenance recorded",
     has("observed_zero", "not_covered", "no_counts", "incomplete_season")),
    ("A3", "2024 CSV retrieved and inspected",
     has("2,694", "214")),
    ("A4", "2025 scored as complete, not incomplete",
     has("2026-03-11", "158")),
    ("A5", "2024 flag means newly reported, not ever affected",
     has("newly")),
    ("A6", "reconciliation table in the appendix",
     has("Table C1")),
    # B
    ("B1", "equations restated as a conditional-mean estimator",
     has("untruncated")),
    ("B1b", "truncation named as what a full hurdle would need",
     has("1 - f(0") if "1 - f(0" in BOTH else has("f(0;")),
    ("B2", "equation 5 brackets",
     has(r"\left(\frac{\pi_{ij}}{1-\pi_{ij}}\right)")),
    ("B3", "32% shortfall read as a level statement",
     near("32.1", "level error")),
    # C
    ("C1", "retrospective framing",
     has("retrospective")),
    ("C2", "feature timing groups by closing month",
     has("31 May", "30 September")),
    ("C3", "standardisation fitted on training rows",
     near("Standardisation", "2016-2021")),
    ("C4", "four coverage figures separated",
     has("37 countries", "1,067")),
    ("C5", "GAUL1 resolution distinguished",
     has("GAUL1")),
    ("C6", "contemporary benchmark cited",
     has("Pappa")),
    # D
    ("D1", "2025 evaluation removed, 2024 lag missing",
     # Superseded 2026-12-12: the 2025 block predicted from a 2024 lag that the
     # panel does not hold, so the review's held-out season was withdrawn.
     requires_and_retracts("not used for fitting or scoring", "5.0573")),
    ("D2", "matched environmental comparison",
     has("4.0995")),
    ("D3", "both seasons reported separately",
     has("4.9051", "2.1844")),
    ("D4", "country-block interval",
     has("0.6323", "0.9756")),
    ("D5", "France, Croatia and Slovakia reported",
     has("1.4998", "Croatia")),
    # E
    ("E1", "proper scoring separated from the rest",
     has("proper")),
    ("E2", "capture across budgets",
     has("0.5388", "0.9918")),
    ("E3", "no equivalence from a null result",
     has("does not detect a clear difference")),
    ("E4", "figure 5 drawn from the hurdle's own probability",
     has("own presence probability")),
    ("E5", "calibration intercept and slope",
     has("1.0145", "0.796")),
    ("E6", "recode no longer called conservative",
     (not re.search(r"recod[^.]*\bconservative\b", BOTH, re.I | re.S),
      "no conservative claim attached to the recode")),
    ("E7", "persistence advantage qualified",
     near("persistence", "log-scale")),
    ("E8", "predicted against observed totals",
     has("1,187", "1,750")),
    # F
    ("F1a", "figure 2 caption matches the graphic",
     (has("each candidate against the outcome")
      and not re.search(r"rejected pairs marked", BOTH),
      'caption present and no "rejected pairs marked"')),
    ("F1b", "figure 5 caption names pi",
     has("Poisson recode of the expected count")),
    ("F1c", "German zeros stated correctly",
     has("only 11 of them carry a count in 2022")),
    ("F1d", "test-year exclusions reconciled",
     has("Austria is absent from the 2023 source")),
    ("F1e", "table 7 p-values described as nominal",
     near("nominal", "country-bootstrap")),
    ("F1f", "repository identifier cited, no DOI invented",
     (("github.com/darylfung96/west-nile-europe-panel" in BOTH)
      and ("DOI to be registered" in BOTH)
      and not re.search(r"doi\.org/10\.5281", BOTH, re.I),
      "cites the repository and marks the DOI as pending")),
    ("F2", "reproduction commands named",
     has("make panel", "make hurdle", "make test")),
    ("F3", "four verified studies cited",
     has("Farooq", "Serres", "Pappa", "Angelou")),
    ("F4", "ethics names recruitment, intervention and identifiability",
     has("no recruitment", "no intervention", "no identifiable")),
]


def main() -> int:
    failed = 0
    for code, label, (ok, detail) in CHECKS:
        print(f"  {'ok  ' if ok else 'FAIL'}  {code:<4} {label}: {detail}")
        failed += not ok
    print(f"\n{len(CHECKS) - failed} of {len(CHECKS)} checks pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
