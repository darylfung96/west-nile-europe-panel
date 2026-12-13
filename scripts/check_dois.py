"""Check that every DOI cited in the manuscript resolves.

A DOI that 404s is a citation a reader cannot follow, and a reviewer who
dereferences one has no way to tell a typo from an invented source. This script
resolves each DOI through doi.org and reports the ones that fail.

Usage:
    .venv/bin/python scripts/check_dois.py            # query doi.org
    .venv/bin/python scripts/check_dois.py --offline  # replay the cache
    .venv/bin/python scripts/check_dois.py --update   # refresh the cache

Exit code is 1 when any DOI fails to resolve, so `make doi-check` can gate a
release. References with no DOI (books, reports, working papers) are listed
separately and do not fail the run.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT / "papers/paper-1-data-panel/MANUSCRIPT.md"
CACHE = ROOT / "data/interim/doi_check.json"
UA = "west-nile-panel/1.0 (mailto:noreply@example.org)"


def parse() -> list[tuple[str, str]]:
    """Return (number, doi) for each reference that carries a DOI."""
    text = MANUSCRIPT.read_text()
    body = text[text.index("## References"):]
    out = []
    for num, line in re.findall(r"^(\d+)\. (.+)$", body, flags=re.M):
        m = re.search(r"https://doi\.org/(\S+)", line)
        out.append((num, m.group(1).rstrip(".") if m else ""))
    return out


def resolve(doi: str) -> str:
    """Ask the DOI handle service whether the identifier exists.

    A publisher page can answer 403 to a bot and still hold a real article, so
    the check reads the handle API rather than the landing page: responseCode 1
    means the handle is registered, 100 means it is not.
    """
    url = f"https://doi.org/api/handles/{doi}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            body = json.loads(r.read().decode())
        code = body.get("responseCode")
        return "ok" if code == 1 else f"missing({code})"
    except urllib.error.HTTPError as e:
        return f"http {e.code}"
    except Exception as e:
        return type(e).__name__


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    refs = parse()
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    todo = [(n, d) for n, d in refs if d and (args.update or d not in cache)]
    if args.limit:
        todo = todo[:args.limit]
    if not args.offline:
        for n, d in todo:
            cache[d] = {"status": resolve(d), "ref": n, "at": time.strftime("%Y-%m-%d")}
            time.sleep(0.2)
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(cache, indent=0, sort_keys=True) + "\n")

    bad = [(n, d, cache.get(d, {}).get("status")) for n, d in refs
           if d and cache.get(d, {}).get("status") != "ok"]
    nodoi = [n for n, d in refs if not d]
    print(f"{len(refs)} references, {len(refs) - len(nodoi)} with a DOI, "
          f"{len(nodoi)} without")
    for n, d, st in bad:
        print(f"  ref {n}: {st} {d}")
    if nodoi:
        print("  no DOI: " + ", ".join(nodoi))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
