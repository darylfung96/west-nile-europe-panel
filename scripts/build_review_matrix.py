"""Build and validate the reviewer matrix.

The plan holds one row per reviewer item, so the matrix is a projection of the
plan rather than a second list. ``--check`` refuses a matrix that has lost a
row, lost a task, or cites a task that the plan does not define.

Usage:  python scripts/build_review_matrix.py [--check]
Output: docs/revision/review_matrix.csv
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/revision/TASKS-review-2.md"
DONE = ROOT / "docs/revision/done.txt"
OUT = ROOT / "docs/revision/review_matrix.csv"

SECTIONS = [(1, 14, "3 Major"), (15, 32, "4 Inconsistencies"),
            (33, 45, "5 Minor"), (46, 55, "6 References"),
            (56, 62, "7 Figures"), (63, 72, "8 Analyses")]
EXPECTED = 72


def section_of(n: int) -> str:
    for start, end, name in SECTIONS:
        if start <= n <= end:
            return name
    return "unknown"


def parse_plan() -> tuple[list[dict[str, str]], set[str]]:
    text = PLAN.read_text()
    head, _, tail = text.partition("## 12. The 72-row matrix")
    defined = set(re.findall(r"^\| (\d+\.\d+) \|", text, flags=re.M))
    checks = {
        tid: chk.strip()
        for tid, chk in re.findall(
            r"^\| (\d+\.\d+) \|[^|]*\|[^|]*\|[^|]*\|([^|]*)\|$", head, flags=re.M
        )
    }
    done = {}
    if DONE.exists():
        for line in DONE.read_text().splitlines():
            parts = line.split(None, 2)
            if len(parts) >= 2 and parts[0].isdigit():
                done[parts[0]] = " ".join(parts[1:])
    rows = []
    for num, item, tasks in re.findall(r"^\| (\d+) \| (.+?) \| (.+?) \|$", tail, flags=re.M):
        ids = [t.strip() for t in tasks.split(",") if t.strip()]
        real = [t for t in ids if re.match(r"\d+\.\d+$", t)]
        rows.append({
            "n": num,
            "section": section_of(int(num)),
            "item": item.strip(),
            "tasks": ", ".join(ids),
            "status": "Done" if num in done else ("Refused" if not real else "Open"),
            "evidence": done.get(num, checks.get(real[0], "") if real else "refusal in plan 11"),
        })
    return rows, defined


def validate(rows: list[dict[str, str]], defined: set[str]) -> list[str]:
    problems = []
    if len(rows) != EXPECTED:
        problems.append(f"{len(rows)} rows, expected {EXPECTED}")
    nums = [int(r["n"]) for r in rows]
    if nums != list(range(1, EXPECTED + 1)):
        problems.append("row numbers are not 1..72 in order")
    for r in rows:
        ids = [t.strip() for t in r["tasks"].split(",") if t.strip()]
        if not ids:
            problems.append(f"row {r['n']} has no task and no refusal")
        for tid in ids:
            if tid.startswith("R"):
                continue
            if tid not in defined:
                problems.append(f"row {r['n']} cites undefined task {tid}")
    for start, end, name in SECTIONS:
        want = end - start + 1
        got = sum(start <= int(r["n"]) <= end for r in rows)
        if got != want:
            problems.append(f"{name}: {got} rows, expected {want}")
    return problems


def render(rows: list[dict[str, str]]) -> str:
    """Return the CSV body for these rows, so a check can compare text."""
    import io

    buf = io.StringIO()
    w = csv.DictWriter(
        buf, fieldnames=["n", "section", "item", "tasks", "status", "evidence"],
        lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def main() -> int:
    rows, defined = parse_plan()
    problems = validate(rows, defined)
    for p in problems:
        print(f"review-matrix: {p}")
    if "--check" in sys.argv:
        # Validating the file on disk passes on a stale file, so a check that
        # does not compare against a fresh render misses a status that moved.
        if not OUT.exists():
            print("review-matrix: file missing, run make review-matrix")
            return 1
        if OUT.read_text() != render(rows):
            print("review-matrix: stale, run make review-matrix")
            return 1
        return 1 if problems else 0
    OUT.write_text(render(rows))
    print(f"wrote {OUT.relative_to(ROOT)} with {len(rows)} rows")
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
