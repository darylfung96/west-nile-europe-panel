#!/usr/bin/env python3
"""Validate the bibliography ledger and check it against a manuscript.

The ledger is the single source for the reference list. A citation in the text
is a ``[@key]``; the key must exist, and every entry must be cited, or the
reference list contains an entry nothing supports.

Ledger format: one entry per line, pipe-delimited, in this order:

    - [@key] authors|year|title|journal|volume|pages|doi|block|verified|claim

``verified`` is the date the DOI was resolved, or ``unverified``. A DOI that
resolves is not the same as a paper that supports the claim, so ``claim`` names
the sentence the entry backs.

    python scripts/check_bibliography.py                  # format + blocks + duplicate keys
    python scripts/check_bibliography.py --cited FILE      # also uncited and unknown keys
    python scripts/check_bibliography.py --resolve         # also hit doi.org for each DOI
"""

from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "papers" / "paper-1-data-panel" / "references.md"

# Block name -> minimum entries. The minimums sum to 77 against a target of 85,
# so a short block does not force a padding citation.
BLOCKS = {
    "wnv-europe": 20,
    "climate-vector": 15,
    "land-water": 10,
    "surveillance": 8,
    "transfer": 8,
    "count-models": 6,
    "ml-epi": 6,
    "reproducibility": 4,
}
TARGET = 85
MINIMUM = 80

ENTRY = re.compile(r"^-\s+\[@(?P<key>[A-Za-z0-9_.:-]+)\]\s+(?P<body>.+)$")
# Pandoc groups several keys in one bracket: [@a; @b]. The single-key pattern
# below matched only the first bracket of a group only when it held one key, so
# a manuscript written in the grouped style read as almost uncited.
CITATION = re.compile(r"@(?P<key>[A-Za-z0-9_.:-]+)")
DOI = re.compile(r"^10\.\d{4,9}/\S+$")
FIELDS = ("authors", "year", "title", "journal", "volume", "pages", "doi",
          "block", "verified", "claim")


def parse(path: Path) -> tuple[list[dict], list[str]]:
    """Entries and format errors.

    Only lines at or after the ``## Entries`` heading are parsed, and there only
    a ``- [@key]`` line is an entry. Prose, tables and headings above it are
    documentation, and a malformed line below it is an error rather than a skip.
    """
    entries: list[dict] = []
    errors: list[str] = []
    keys: set[str] = set()
    started = False
    for lineno, line in enumerate(path.read_text().splitlines(), start=1):
        if line.strip().startswith("## Entries"):
            started = True
            continue
        if not started:
            continue
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = ENTRY.match(line.strip())
        if not match:
            errors.append(f"{lineno}: not an entry: {line[:60]}")
            continue
        parts = [p.strip() for p in match.group("body").split("|")]
        if len(parts) != len(FIELDS):
            errors.append(f"{lineno}: {len(parts)} fields, expected {len(FIELDS)}")
            continue
        entry = dict(zip(FIELDS, parts))
        entry["key"] = match.group("key")
        entry["line"] = lineno
        if entry["key"] in keys:
            errors.append(f"{lineno}: duplicate key {entry['key']}")
        keys.add(entry["key"])
        if entry["block"] not in BLOCKS:
            errors.append(f"{lineno}: unknown block {entry['block']!r}")
        if not DOI.match(entry["doi"]):
            errors.append(f"{lineno}: malformed DOI {entry['doi']!r}")
        if not re.fullmatch(r"(19|20)\d{2}", entry["year"]):
            errors.append(f"{lineno}: implausible year {entry['year']!r}")
        if not entry["claim"]:
            errors.append(f"{lineno}: empty claim")
        entries.append(entry)
    return entries, errors


def block_counts(entries: list[dict]) -> dict[str, int]:
    counts = {name: 0 for name in BLOCKS}
    for entry in entries:
        counts[entry["block"]] = counts.get(entry["block"], 0) + 1
    return counts


def cited_keys(text: str) -> set[str]:
    return {m.group("key") for m in CITATION.finditer(text)}


def resolve(doi: str) -> str:
    """``ok``, ``unknown`` or ``network``.

    doi.org redirects to the publisher, and several publishers answer a robot
    with 403 while the DOI is perfectly valid, so a bare HTTP status cannot
    distinguish "no such paper" from "not for you". The Crossref API answers the
    question actually being asked: does this DOI exist in the registry.
    """
    request = urllib.request.Request(
        f"https://api.crossref.org/works/{doi}",
        headers={"User-Agent": "wnv-programme/1.0 (mailto:noreply@example.org)"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return "ok" if response.status < 400 else "unknown"
    except urllib.error.HTTPError as exc:
        return "unknown" if exc.code == 404 else "network"
    except Exception:  # noqa: BLE001 - offline is not a wrong DOI
        return "network"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--cited", type=Path, default=None,
                    help="manuscript to check citations against")
    ap.add_argument("--resolve", action="store_true", help="hit doi.org for each entry")
    ap.add_argument("--sleep", type=float, default=0.6)
    args = ap.parse_args()

    if not LEDGER.exists():
        print(f"ledger missing: {LEDGER.relative_to(ROOT)}", file=sys.stderr)
        return 2

    entries, errors = parse(LEDGER)
    counts = block_counts(entries)
    total = len(entries)

    print(f"{total} entries in {LEDGER.name}")
    per_block = []
    for name, minimum in BLOCKS.items():
        got = counts.get(name, 0)
        flag = "ok " if got >= minimum else "LOW"
        per_block.append(f"  {flag} {name:<16} {got:>3} / {minimum}")
    print("\n".join(per_block))

    for name, minimum in BLOCKS.items():
        if counts.get(name, 0) < minimum:
            errors.append(f"block {name} has {counts.get(name, 0)}, needs {minimum}")
    if total < MINIMUM:
        errors.append(f"{total} entries, need at least {MINIMUM}")

    if args.cited:
        if not args.cited.exists():
            errors.append(f"manuscript missing: {args.cited}")
        else:
            used = cited_keys(args.cited.read_text())
            known = {e["key"] for e in entries}
            unknown = sorted(used - known)
            uncited = sorted(known - used)
            print(f"\ncited: {len(used)}, in ledger: {len(known)}")
            if unknown:
                errors.append(f"{len(unknown)} keys cited but not in the ledger: {unknown[:8]}")
            if uncited:
                errors.append(f"{len(uncited)} entries never cited: {uncited[:8]}")
            print(f"  uncited {len(uncited)}, unknown {len(unknown)}")

    if args.resolve:
        bad, unreachable, ok = [], [], 0
        for entry in entries:
            state = resolve(entry["doi"])
            if state == "ok":
                ok += 1
            elif state == "unknown":
                bad.append(entry["doi"])
            else:
                unreachable.append(entry["doi"])
            time.sleep(args.sleep)
        print(f"\nCrossref: {ok} resolved, {len(bad)} unknown, {len(unreachable)} unreachable")
        if bad:
            errors.append(f"{len(bad)} DOIs not in Crossref: {bad[:8]}")
        if unreachable:
            # Not an error: a network failure says nothing about the citation.
            print(f"  unreachable (not counted): {unreachable[:8]}")

    if errors:
        print(f"\n{len(errors)} problem(s):")
        for problem in errors[:40]:
            print(f"  - {problem}")
        return 1
    print("\nledger ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
