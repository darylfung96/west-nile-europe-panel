#!/usr/bin/env python3
"""Look up candidate references on Crossref, one query per line of stdin.

Used to *build* the ledger, not to check it: for each candidate the script
returns the top matches with DOI, year, journal and first author, so a human
decision can be made about which one is the intended paper. A hit is not a
citation until its title matches the claim it supports.

    printf 'West Nile virus Europe epidemiology\\n' | python scripts/crossref_lookup.py
"""

from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request

API = "https://api.crossref.org/works"
FIELDS = "DOI,title,author,issued,container-title,volume,page,type"
UA = "wnv-programme/1.0 (mailto:noreply@example.org)"


def query(text: str, rows: int = 4) -> list[dict]:
    params = urllib.parse.urlencode({
        "query.bibliographic": text, "rows": rows, "select": FIELDS,
    })
    request = urllib.request.Request(f"{API}?{params}", headers={"User-Agent": UA})
    with urllib.request.urlopen(request, timeout=25) as response:
        payload = json.load(response)
    return payload["message"]["items"]


def summarise(item: dict) -> str:
    title = (item.get("title") or ["?"])[0][:96]
    authors = item.get("author") or []
    first = authors[0].get("family", "?") if authors else "?"
    year = (item.get("issued", {}).get("date-parts") or [[None]])[0][0]
    journal = (item.get("container-title") or ["?"])[0][:38]
    return (f"{item['DOI']:<34} {str(year):<5} {first:<14} {journal:<38} {title}")


def main() -> int:
    for line in sys.stdin:
        text = line.strip()
        if not text:
            continue
        print(f"\n## {text}")
        try:
            for item in query(text):
                print("  " + summarise(item))
        except Exception as exc:  # noqa: BLE001 - a lookup failure must not stop the run
            print(f"  lookup failed: {exc}")
        time.sleep(0.4)  # be polite to the API
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
