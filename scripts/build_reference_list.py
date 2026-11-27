#!/usr/bin/env python3
"""Replace the reference list in the manuscript with one built from the ledger.

The list is generated rather than typed so that an entry's author order, year,
journal or DOI cannot drift from `references.md`, which is the file the DOI
resolution check runs against. Order is first citation in the manuscript, which
is what a numbered style prints.

    python scripts/build_reference_list.py            # rewrite the section
    python scripts/build_reference_list.py --check     # fail if it is stale
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_bibliography import parse  # noqa: E402

PAPER = ROOT / "papers" / "paper-1-data-panel"
LEDGER = PAPER / "references.md"
MANUSCRIPT = PAPER / "MANUSCRIPT.md"

CITATION = re.compile(r"@(?P<key>[A-Za-z0-9_.:-]+)")
HEADING = "## References"


def first_citation_order(text: str) -> list[str]:
    """Keys in the order the manuscript first cites them, without duplicates."""
    seen: list[str] = []
    for match in CITATION.finditer(text):
        key = match.group("key")
        if key not in seen:
            seen.append(key)
    return seen


def format_entry(entry: dict) -> str:
    """One numbered reference, in the style the ledger stores."""
    authors = entry.get("authors", "").strip() or entry["key"]
    year = entry.get("year", "").strip()
    title = entry.get("title", "").strip()
    journal = entry.get("journal", "").strip()
    volume = entry.get("volume", "").strip()
    pages = entry.get("pages", "").strip()
    doi = entry.get("doi", "").strip()

    # "et al." already ends in a full stop, so appending one gives "et al.." which
    # appeared on 38 of the 108 entries. Same for an institutional author whose
    # name ends in a stop.
    sep = "" if authors.endswith(".") else "."
    text = f"{authors}{sep} {title}."
    venue = journal
    if venue and venue.lower() not in {"n/a", ""}:
        if volume and volume.lower() not in {"n/a", ""}:
            venue = f"{venue} {volume}"
        if pages and pages.lower() not in {"n/a", ""}:
            venue = f"{venue}: {pages}"
        text = f"{text} {venue}."
    if year and year.lower() not in {"n/a", ""}:
        text = f"{text} ({year})."
    if doi and doi.lower() not in {"n/a", ""}:
        text = f"{text} https://doi.org/{doi}"
    # Journal titles arrive from Crossref with HTML entities and italic tags.
    # They are text in a reference list, not markup.
    text = (text.replace("&amp;", "&").replace("<i>", "")
                .replace("</i>", "").replace("<sup>", "").replace("</sup>", "")
                .replace("<sub>", "").replace("</sub>", ""))
    return text


def build_body(text: str) -> str:
    entries, errors = parse(LEDGER)
    if errors:
        raise SystemExit("ledger has format errors: " + "; ".join(errors))
    by_key = {entry["key"]: entry for entry in entries}
    order = first_citation_order(text.split(HEADING)[0])

    missing = [key for key in order if key not in by_key]
    if missing:
        raise SystemExit(f"cited but not in the ledger: {missing}")

    lines = [f"{position}. {format_entry(by_key[key])}"
             for position, key in enumerate(order, start=1)]
    return "\n".join(lines)


def rewrite(text: str) -> str:
    body = build_body(text)
    head = text.split(HEADING)[0].rstrip() + "\n\n"
    # Provenance lives in a comment, not in the rendered list: a build note in
    # the reference section reaches the submitted PDF as body text.
    return (f"{head}{HEADING}\n\n"
            f"<!-- {len(body.splitlines())} entries, generated from references.md in "
            f"first-citation order. -->\n\n"
            f"{body}\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    current = MANUSCRIPT.read_text()
    updated = rewrite(current)
    if args.check:
        if current != updated:
            print("the reference list is stale; run without --check", file=sys.stderr)
            return 1
        print("reference list is current")
        return 0
    MANUSCRIPT.write_text(updated)
    count = len(updated.split(HEADING)[1].strip().splitlines()) - 2
    print(f"wrote {count} references into {MANUSCRIPT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
