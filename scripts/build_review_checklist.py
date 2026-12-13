"""Build the reviewer checklist from the task plan.

The plan holds the 72-row matrix, so the checklist is a view of it rather than a
second copy. Regenerating after an edit keeps the two from drifting.

Usage:  python scripts/build_review_checklist.py
Output: docs/revision/CHECKLIST.md and docs/revision/checklist.csv
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/revision/TASKS-review-2.md"
OUT_MD = ROOT / "docs/revision/CHECKLIST.md"
OUT_CSV = ROOT / "docs/revision/checklist.csv"
DONE = ROOT / "docs/revision/done.txt"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_review_matrix import SECTIONS, parse_plan  # noqa: E402

PHASE = {"0": "Phase 0", "1": "Phase 1", "2": "Phase 2", "3": "Phase 3",
         "4": "Phase 4", "5": "Phase 5"}


def phase_of(tasks: str) -> str:
    for tid in tasks.split(","):
        tid = tid.strip()
        if re.match(r"\d+\.\d+$", tid):
            return PHASE.get(tid.split(".")[0], "—")
    return "Refused"


def refusals(plan: Path) -> list[tuple[str, str, str]]:
    """Return (code, title, reason) for each refusal in section 11."""
    text = plan.read_text()
    body = text[text.index("## 11. Refusals"):text.index("## 12.")]
    out = []
    for chunk in body.split("\n- **R")[1:]:
        head, _, rest = chunk.partition("**")
        code, _, title = head.partition(",")
        reason = " ".join(rest.split())
        out.append((f"R{code.strip()}", title.strip().rstrip("."), reason.rstrip(".")))
    return out


def main() -> None:
    rows, _ = parse_plan()
    for r in rows:
        r["phase"] = phase_of(r["tasks"])
    if len(rows) != 72:
        raise SystemExit(f"expected 72 matrix rows, found {len(rows)}")
    done_ids = set()
    if DONE.exists():
        done_ids = {ln.split()[0] for ln in DONE.read_text().splitlines()
                    if ln.strip() and not ln.startswith("#")}
    for r in rows:
        if r["n"] in done_ids:
            r["status"] = "Done"
    open_n = sum(r["status"] == "Open" for r in rows)
    refused = sum(r["status"] == "Refused" for r in rows)
    done = sum(r["status"] == "Done" for r in rows)
    lines = [
        "# Reviewer checklist",
        "",
        "Generated from `TASKS-review-2.md` by `scripts/build_review_checklist.py`, so the",
        "checklist and the plan cannot drift apart, so a plan edit is followed by a run of this",
        "script rather than by a second hand edit here.",
        "",
        "## Status",
        "",
        "| State | Count | Meaning |",
        "|---|---:|---|",
        f"| Open | {open_n} | Has a task with a check that fails until it is done |",
        f"| Refused | {refused} | Answered in the letter with a reason, not fixed |",
        f"| Done | {done} | Check passed; row and commit noted in `done.txt` |",
        "",
        "## How to update",
        "",
        "A row moves from `Open` to `Done` once its check passes, with the commit hash noted",
        "beside it. A `Refused` row stays refused, and its justification sits in §11 of the",
        "plan for the manager to read. <!-- prose-ok: procedural instruction, one action -->",
        "",
    ]
    lines += ["## Refusals", "",
              "| Code | What is refused | Reason |", "|---|---|---|"]
    for code, title, reason in refusals(PLAN):
        lines.append(f"| {code} | {title} | {reason} |")
    lines.append("")
    for start, end, title in SECTIONS:
        block = [r for r in rows if start <= int(r["n"]) <= end]
        lines += [
            f"## {title}",
            "",
            "| # | Item | Task | Phase | Status | Check |",
            "|---:|---|---|---|---|---|",
        ]
        for r in block:
            lines.append(
                f"| {r['n']} | {r['item']} | {r['tasks']} | {r['phase']} | {r['status']} | {r['evidence']} |"
            )
        lines.append("")
    OUT_MD.write_text("\n".join(lines).rstrip() + "\n")
    with OUT_CSV.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["n", "section", "item", "tasks", "phase", "status", "evidence"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT_MD.relative_to(ROOT)} and {OUT_CSV.relative_to(ROOT)}")
    print(f"{open_n} open, {refused} refused, {len(rows)} rows")


if __name__ == "__main__":
    main()
