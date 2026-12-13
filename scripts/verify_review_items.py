#!/usr/bin/env python3
"""Check every review item against the artefact it claims to have changed.

The review has 72 items. Each one was answered by a change to the manuscript, a
stored table, a figure, a script or a reference. This reads the current tree and
reports, item by item, whether the claim still holds. It is deliberately literal:
a claim that a number is reported fails when the number is absent.

    python scripts/verify_review_items.py            # report only
    python scripts/verify_review_items.py --write    # rewrite the checklist
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "papers" / "paper-1-data-panel"
RESULTS = ROOT / "data" / "interim" / "europe" / "results" / "count-model"
FIGURES = ROOT / "scripts" / "build_manuscript_figures.py"
P1_FIGURES = ROOT / "scripts" / "build_paper1_figures.py"


def read(path: Path) -> str:
    return path.read_text()

M = read(PAPER / "MANUSCRIPT.md")
FULL = read(PAPER / "MANUSCRIPT-FULL.md")
TABLES = read(PAPER / "TABLES.md")
APPENDIX = read(PAPER / "APPENDICES.md")
REFS = read(PAPER / "references.md")
MATRIX = list(csv.DictReader(open(ROOT / "docs" / "revision" / "review_matrix.csv")))
MATRIX_BY_N = {int(r["n"]): r for r in MATRIX}

CHECKS: list[tuple[int, object]] = []


def item(n: int):
    def register(fn):
        CHECKS.append((n, fn))
        return fn
    return register


def body() -> str:
    """The manuscript before the reference list."""
    return M.split("## References")[0]


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def all_in(text: str, *needles: str) -> tuple[bool, str]:
    missing = [n for n in needles if n not in text]
    shown = ", ".join(needles[:4]) + (", ..." if len(needles) > 4 else "")
    return (not missing, f"present: {shown}" if not missing else f"missing {missing}")


def csv_values(name: str, column: str) -> list[float]:
    import pandas as pd
    return pd.read_csv(RESULTS / name)[column].tolist()


@item(1)
def m1() -> tuple[bool, str]:
    import pandas as pd
    t = pd.read_csv(RESULTS / "hurdle_truncated.csv")
    ok = set(t["form"]) == {"untruncated", "truncated"}
    numbers = all_in(flat(M), "4.0065", "9.0877", "5.4782", "6.4139")
    return (ok and numbers[0], f"forms {sorted(t['form'])}; {numbers[1]}")


@item(2)
def m2() -> tuple[bool, str]:
    header = read(ROOT / "data" / "interim" / "europe" / "labels.csv").split("\n")[0]
    pinned = "test_zero_basis_marks_how_each_absence_was_read" in read(
        ROOT / "tests" / "test_europe_panel.py")
    return ("zero_basis" in header and pinned, f"labels header {header[:40]}; pinned {pinned}")


@item(3)
def m3() -> tuple[bool, str]:
    import pandas as pd
    t = pd.read_csv(RESULTS / "hurdle_capture_curve.csv")
    budgets = t.loc[t.metric == "capture", "budget"].nunique()
    scopes = t["scope"].nunique()
    prose = all_in(flat(M), "0.5388", "0.9421")
    return (budgets >= 10 and scopes == 2 and prose[0],
            f"{budgets} budgets, {scopes} scopes; {prose[1]}")


@item(4)
def m4() -> tuple[bool, str]:
    return all_in(TABLES, "Variance inflation", "10.1")


@item(5)
def m5() -> tuple[bool, str]:
    has_interval = "Part A 95% interval" in TABLES and "Part B 95% interval" in TABLES
    no_p = not re.search(r"\| *p *\|", TABLES)
    return (has_interval and no_p, f"intervals {has_interval}, no p column {no_p}")


@item(6)
def m6() -> tuple[bool, str]:
    import pandas as pd
    rows = len(pd.read_csv(RESULTS / "hurdle_loco_coefficients.csv"))
    prose = all_in(flat(M), "0.643", "0.948", "0.8847")
    return (rows > 300 and prose[0], f"{rows} coefficient rows; {prose[1]}")


@item(7)
def m7() -> tuple[bool, str]:
    return all_in(flat(M), "0.357", "0.159 to 0.556", "0.5880", "1.2385")


@item(8)
def m8() -> tuple[bool, str]:
    # Superseded 2026-12-12: the scored distribution was a zero-truncated form the
    # estimator never fitted, so item 8's log score, ranked probability score and PIT
    # figure were removed. The check now asserts the claim is gone, not present.
    gone = not any(k in M for k in ("logarithmic score", "ranked probability score", "PIT"))
    kept = all_in(flat(M), "0.5654", "0.7036")
    return (gone and kept[0], f"claim absent {gone}; F1 rows kept {kept[1]}")


@item(9)
def m9() -> tuple[bool, str]:
    import pandas as pd
    seasons = pd.read_csv(RESULTS / "hurdle_rolling_origin.csv")["test_season"].nunique()
    prose = all_in(flat(M), "0.9367", "0.9035")
    return (seasons == 4 and prose[0], f"{seasons} test seasons; {prose[1]}")


@item(10)
def m10() -> tuple[bool, str]:
    data = json.loads((RESULTS / "hurdle_spatial.json").read_text())
    keys = json.dumps(data)
    prose = all_in(flat(M), "0.2911", "0.3196", "0.2513", "0.6004")
    return ("morans_i" in keys and prose[0], f"json keys present; {prose[1]}")


@item(11)
def m11() -> tuple[bool, str]:
    return all_in(flat(M), "count:poisson")


@item(12)
def m12() -> tuple[bool, str]:
    schema = json.dumps(json.loads(
        (ROOT / "data" / "interim" / "europe" / "panel_schema.json").read_text())).lower()
    prose = all_in(flat(M), "share of months", "share of years")
    return (("share of the months" in schema or "share of months" in schema) and prose[0],
            f"schema and prose; {prose[1]}")


@item(13)
def m13() -> tuple[bool, str]:
    return all_in(flat(M), "Bremerhaven", "Ceuta", "Melilla")


@item(14)
def m14() -> tuple[bool, str]:
    abstract = M[M.index("## Abstract"):M.index("**Keywords:**")]
    claims = all_in(flat(M), "0.221", "5.345", "0.061")
    return ("ranking skill is real" not in abstract and claims[0],
            f"abstract claim absent; contrasts {claims[1]}")


@item(15)
def m15() -> tuple[bool, str]:
    return all_in(flat(M), "158", "2025")


@item(16)
def m16() -> tuple[bool, str]:
    return all_in(flat(M), "996", "801", "777")


@item(17)
def m17() -> tuple[bool, str]:
    ok = "16 countries that contribute training rows" in flat(M)
    return (ok, "cluster sentence present" if ok else "cluster sentence absent")


@item(18)
def m18() -> tuple[bool, str]:
    import pandas as pd
    panel = pd.read_csv(ROOT / "data" / "interim" / "europe" / "panel_2016_2026.csv", low_memory=False)
    at = panel[panel["country"] == "AT"]
    covered_2022 = int((at.loc[at["season"] == 2022, "count_status"].isin(
        ["total_and_confirmed", "total_only", "observed_zero"])).sum())
    covered_2023 = int((at.loc[at["season"] == 2023, "count_status"].isin(
        ["total_and_confirmed", "total_only", "observed_zero"])).sum())
    prose = "Austria is absent from the 2023 source" in flat(M)
    return (covered_2022 == 35 and covered_2023 == 0 and prose,
            f"AT covered 2022={covered_2022}, 2023={covered_2023}, prose={prose}")


@item(19)
def m19() -> tuple[bool, str]:
    return all_in(flat(M), "252", "18 positives", "64")


@item(20)
def m20() -> tuple[bool, str]:
    ok = "zero in every season" not in M
    return (ok, "no such claim" if ok else "claim present")


@item(21)
def m21() -> tuple[bool, str]:
    return all_in(read(P1_FIGURES), "Seasons covered")


@item(22)
def m22() -> tuple[bool, str]:
    caption = re.search(r"\*\*Figure 2\..*?(?=\*\*Figure 3)", FULL, re.S).group(0)
    ok = "rejected" not in caption
    return (ok, "caption carries no rejected-pair claim" if ok else "claim present")


@item(23)
def m23() -> tuple[bool, str]:
    passage = flat(M)
    i = passage.find("reliability table")
    window = passage[i: i + 400] if i >= 0 else ""
    ok = "0.570" in window and "0.697" in window
    return (ok, "highest decile forecast 0.570 against observed 0.697")


@item(24)
def m24() -> tuple[bool, str]:
    passage = flat(M)
    i = passage.find("Twenty contrasts were computed")
    window = passage[i: i + 400] if i >= 0 else ""
    ok = "six" in window
    return (ok, "the twenty-contrast passage names the six")


@item(25)
def m25() -> tuple[bool, str]:
    passage = flat(M)
    i = passage.find("every interval excludes zero")
    window = passage[max(i - 400, 0): i + 400] if i >= 0 else ""
    return (i >= 0 and "twenty" in window, "scoped to the named contrasts" if i >= 0 else "claim absent")


@item(26)
def m26() -> tuple[bool, str]:
    ok = not re.search(r"\| *p *\|", TABLES)
    return (ok, "no p-value column" if ok else "p column present")


@item(27)
def m27() -> tuple[bool, str]:
    passage = flat(M)
    ok = "keeps the offset anyway" in passage and "section 5.6 gives both" in passage
    return (ok, "section 6 names both reasons" if ok else "section 6 still one-sided")


@item(28)
def m28() -> tuple[bool, str]:
    return all_in(flat(M), "section 5.5")


@item(29)
def m29() -> tuple[bool, str]:
    return all_in(APPENDIX, "equation 11")


@item(30)
def m30() -> tuple[bool, str]:
    return all_in(APPENDIX, "mathrm{Var}")


@item(31)
def m31() -> tuple[bool, str]:
    return all_in(TABLES, "not entered")


@item(32)
def m32() -> tuple[bool, str]:
    abstract = M[M.index("## Abstract"):M.index("**Keywords:**")]
    return all_in(flash(abstract), "16,654")


def flash(text: str) -> str:
    return flat(text)


@item(33)
def m33() -> tuple[bool, str]:
    return all_in(M, "\\operatorname{logit}", "\\frac{P_i}{\\bar{P}}")


@item(34)
def m34() -> tuple[bool, str]:
    return all_in(flat(M), "4.9684", "3.5785")


@item(35)
def m35() -> tuple[bool, str]:
    passage = flat(M)
    return (("tie" in passage.lower() and "region code" in passage), "tie rule present")


@item(36)
def m36() -> tuple[bool, str]:
    return all_in(flat(M), "458", "all 400")


@item(37)
def m37() -> tuple[bool, str]:
    return all_in(flat(M), "per standard deviation")


@item(38)
def m38() -> tuple[bool, str]:
    ok = "restuans" not in body()
    return (ok, "absent from the body" if ok else "still in the body")


@item(39)
def m39() -> tuple[bool, str]:
    block = re.search(r"## Highlights\n\n((?:- .+\n)+)", M)
    if not block:
        return (False, "highlights block not found")
    lengths = [len(line[2:].strip()) for line in block.group(1).strip().split("\n")]
    return (len(lengths) == 5 and max(lengths) <= 85, f"lengths {lengths}")


@item(40)
def m40() -> tuple[bool, str]:
    abstract = M[M.index("## Abstract"):M.index("**Keywords:**")]
    words = len(abstract.split())
    return (words <= 250, f"{words} words")


@item(41)
def m41() -> tuple[bool, str]:
    block = re.search(r"\*\*Objectives\.\*\*\n\n((?:\d\. .+\n)+)", M)
    if not block:
        return (False, "objectives block not found")
    lines = [l for l in block.group(1).strip().split("\n") if l.strip()]
    joined = all(not l.startswith("   ") for l in lines)
    return (len(lines) == 5 and joined, f"{len(lines)} lines, no continuations {joined}")


@item(42)
def m42() -> tuple[bool, str]:
    ok = "honest" not in M.lower()
    return (ok, "absent" if ok else "still present")


@item(43)
def m43() -> tuple[bool, str]:
    window = '("spring", 4, 5)' in read(ROOT / "src" / "wnv" / "climate.py")
    prose = "April to May" in M
    return (window and prose, f"window {window}, prose {prose}")


@item(44)
def m44() -> tuple[bool, str]:
    ok = "github.com/darylfung96/west-nile-europe-panel" in M
    return (ok, "release URL named" if ok else "URL absent")


@item(45)
def m45() -> tuple[bool, str]:
    row = MATRIX_BY_N[45]
    letter = read(ROOT / "docs" / "revision" / "RESPONSE-TO-REVIEW-2.md")
    explained = "Funding and author contributions" in letter
    return (row["status"] == "Open" and explained,
            f"status {row['status']}, explained in the letter {explained}")


@item(46)
def m46() -> tuple[bool, str]:
    return all_in(flat(M), "completeness and timeliness")


@item(47)
def m47() -> tuple[bool, str]:
    return all_in(flat(M), "other applied fields")


@item(48)
def m48() -> tuple[bool, str]:
    return all_in(flat(M), "correction for the variance")


@item(49)
def m49() -> tuple[bool, str]:
    return all_in(flat(M), "Strobl", "Olden")


@item(50)
def m50() -> tuple[bool, str]:
    ledger = [l for l in REFS.split("\n") if l.startswith("- [@hilbe2011]")]
    cited = "hilbe2011" in M
    return (bool(ledger) and cited, f"ledger {bool(ledger)}, cited {cited}")


@item(51)
def m51() -> tuple[bool, str]:
    return all_in(flat(M), "paired bootstrap")


@item(52)
def m52() -> tuple[bool, str]:
    return all_in(flat(M), "Field", "Cameron")


@item(53)
def m53() -> tuple[bool, str]:
    out = subprocess.run(["make", "doi-check"], cwd=ROOT, capture_output=True, text=True).stdout
    ok = "116 references, 116 with a DOI" in out
    return (ok, out.strip().splitlines()[-1] if out.strip() else "no output")


@item(54)
def m54() -> tuple[bool, str]:
    has_pekel = "[@pekel2016]" in REFS
    has_erazo = "[@erazo2024]" in REFS
    return (has_pekel and has_erazo, f"pekel {has_pekel}, erazo {has_erazo}")


@item(55)
def m55() -> tuple[bool, str]:
    has = "[@record2026]" in REFS
    return (has, "record2026 in the ledger" if has else "entry absent")


@item(56)
def m56() -> tuple[bool, str]:
    return all_in(read(P1_FIGURES), "Seasons covered")


@item(57)
def m57() -> tuple[bool, str]:
    return m22()


@item(58)
def m58() -> tuple[bool, str]:
    return all_in(read(P1_FIGURES), "Spearman")


@item(59)
def m59() -> tuple[bool, str]:
    return all_in(read(FIGURES), "errorbar")


@item(60)
def m60() -> tuple[bool, str]:
    return all_in(read(FIGURES), "equal-count tenths")


@item(61)
def m61() -> tuple[bool, str]:
    passage = flat(M)
    i = passage.find("runs from 0.279")
    window = passage[max(i - 200, 0): i + 200] if i >= 0 else ""
    ok = "0.279" in window and "1.000" in window
    return (ok, "the per-country range is stated in one sentence")


@item(62)
def m62() -> tuple[bool, str]:
    return all_in(read(FIGURES), "excludes_zero")


@item(63)
def m63() -> tuple[bool, str]:
    row = MATRIX_BY_N[63]
    reported = (RESULTS / "hurdle_truncated.csv").exists() and "4.0065" in flat(M)
    pattern = re.compile(r"(α|alpha)\s*4\.004|from 0\.838 to 4\.004|4\.004 against")
    # The consolidated report is a dated review of an earlier response; it carries
    # the old numbers with an annotation, so it is excluded from the assertion check.
    stale = [p.name for p in (ROOT / "docs" / "revision").glob("*.md")
             if p.name != "consolidated_review_report.md" and pattern.search(p.read_text())]
    return (row["status"] == "Refused" and reported and not stale,
            f"status {row['status']}, attempt reported {reported}, stale copies {stale}")


@item(64)
def m64() -> tuple[bool, str]:
    return all_in(flat(M), "801", "6,807", "9,046")


@item(65)
def m65() -> tuple[bool, str]:
    return all_in(flat(M), "within country")


@item(66)
def m66() -> tuple[bool, str]:
    script = (ROOT / "scripts" / "run_rolling_origin.py").exists()
    reason = "2024" in M and ("no counts" in M or "no count" in M)
    return (script and reason, f"script {script}, 2024 reason {reason}")


@item(67)
def m67() -> tuple[bool, str]:
    stored = (RESULTS / "mixed_hurdle.json").exists()
    prose = "converge" in M.lower()
    return (stored and prose, f"stored {stored}, prose {prose}")


@item(68)
def m68() -> tuple[bool, str]:
    # Superseded 2026-12-12 with item 8: the PIT histogram and its top-bin count of
    # 204 rows were removed with the truncated distribution.
    gone = not any(k in M for k in ("logarithmic score", "ranked probability score", "PIT"))
    return (gone, "distributional claim absent" if gone else "distributional claim still present")


@item(69)
def m69() -> tuple[bool, str]:
    script = (ROOT / "scripts" / "run_spatial.py").exists()
    return (script and (RESULTS / "hurdle_spatial.json").exists(), f"script {script}")


@item(70)
def m70() -> tuple[bool, str]:
    row = MATRIX_BY_N[70]
    letter = read(ROOT / "docs" / "revision" / "RESPONSE-TO-REVIEW-2.md")
    return (row["status"] == "Refused" and "ZINB" in letter, f"status {row['status']}")


@item(71)
def m71() -> tuple[bool, str]:
    script = (ROOT / "scripts" / "report_elasticity.py").exists()
    prose = all_in(flat(M), "0.159 to 0.556")
    return (script and prose[0], f"script {script}; {prose[1]}")


@item(72)
def m72() -> tuple[bool, str]:
    row = MATRIX_BY_N[72]
    letter = read(ROOT / "docs" / "revision" / "RESPONSE-TO-REVIEW-2.md")
    return (row["status"] == "Refused" and "population-weighted" in letter.lower(),
            f"status {row['status']}")


def main() -> int:
    rows, failures = [], []
    for n, fn in CHECKS:
        try:
            ok, detail = fn()
        except Exception as exc:  # a broken check is a failed item, not a crash
            ok, detail = False, f"error: {exc}"
        rows.append({"n": n, "item": MATRIX_BY_N[n]["item"], "status": MATRIX_BY_N[n]["status"],
                     "verified": "pass" if ok else "fail", "detail": detail})
        if not ok:
            failures.append(n)
    width = max(len(r["item"]) for r in rows)
    for r in sorted(rows, key=lambda r: r["n"]):
        mark = "PASS" if r["verified"] == "pass" else "FAIL"
        print(f"{mark} {r['n']:>2} {r['item']:<{width}}  {r['detail']}")
    print(f"\n{len(rows)} items, {len(failures)} failed")
    if "--write" in sys.argv:
        ordered = sorted(rows, key=lambda r: r["n"])
        out = ROOT / "docs" / "revision" / "VERIFICATION-CHECKLIST.csv"
        with out.open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=["n", "item", "status", "verified", "detail"])
            writer.writeheader()
            writer.writerows(ordered)
        passed = sum(1 for r in ordered if r["verified"] == "pass")
        lines = ["# Verification checklist", "",
                 "Each of the 72 review items was checked against the artefact that answers it. "
                 "`scripts/verify_review_items.py --write` regenerates this file, so the checklist "
                 "cannot drift from the tree.", "",
                 "| Done | # | Item | State | What was checked |",
                 "|:--:|---:|---|---|---|"]
        for r in ordered:
            tick = "x" if r["verified"] == "pass" else " "
            lines.append(f"| [{tick}] | {r['n']} | {r['item']} | {r['status']} | {r['detail']} |")
        lines += ["", "## Totals", "",
                  f"- Items checked: {len(ordered)}",
                  f"- Passing: {passed}",
                  f"- Failing: {len(ordered) - passed}",
                  f"- Open by design: {sum(1 for r in ordered if r['status'] == 'Open')}",
                  f"- Refused by design: {sum(1 for r in ordered if r['status'] == 'Refused')}", ""]
        md = ROOT / "docs" / "revision" / "VERIFICATION-CHECKLIST.md"
        md.write_text("\n".join(lines))
        print(f"wrote {out.relative_to(ROOT)} and {md.relative_to(ROOT)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
