#!/usr/bin/env python3
"""Capture and archive ECDC West Nile weekly report snapshots.

Two modes, one job: make sure every weekly snapshot we can reach ends up in
``data/raw/ecdc_weekly/`` as ``vintage_<as-of-date>.html``, where the parser
(``scripts/extract_vintages.py``) can pick it up.

    --mode live       fetch the live report app now and store today's snapshot
    --mode wayback    enumerate Internet Archive captures and download the ones
                      we are missing (skips anything already on disk)

Notes
-----
* Files already on disk are never overwritten — a vintage is evidence.
* The Internet Archive sometimes serves the capture gzip-compressed; this script
  detects and decompresses that case.
* Live captures are named by the **capture date**, which is a close but not
  exact proxy for the report's own as-of date; archived captures are named by
  the archive timestamp.
* Requests are sequential with a delay, to stay polite to both services.

Typical weekly use::

    python3 scripts/harvest_ecdc_vintages.py --mode live && make extract
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data/raw/ecdc_weekly"

LIVE_URL = "https://wnv-weekly.ecdc.europa.eu/"
WAYBACK_CDX = (
    "https://web.archive.org/cdx/search/cdx"
    "?url=wnv-weekly.ecdc.europa.eu*&output=json&fl=timestamp,original,statuscode"
    "&filter=statuscode:200&collapse=timestamp:8"
)
USER_AGENT = "Mozilla/5.0 (compatible; wnv-europe research archiver; +local)"
REQUEST_DELAY_SECONDS = 2.0


def _ssl_context() -> ssl.SSLContext:
    """TLS context, preferring certifi's CA bundle over the system one.

    macOS ships OpenSSL a certificate bundle at /private/etc/ssl/cert.pem that
    lags behind: in October 2026 ECDC moved to a GlobalSign intermediate issued
    in 2025, and urllib then failed with "self-signed certificate in certificate
    chain" while curl (which uses the system keychain) kept working.
    """
    try:
        import certifi
    except ImportError:
        return ssl.create_default_context()
    return ssl.create_default_context(cafile=certifi.where())


def _fetch(url: str, timeout: int = 120) -> bytes:
    """Fetch a URL and transparently decompress gzip payloads."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout, context=_ssl_context()) as response:
        payload = response.read()
    if payload[:2] == b"\x1f\x8b":  # gzip magic number
        payload = gzip.decompress(payload)
    return payload


def _looks_like_report(payload: bytes) -> bool:
    """Sanity check that the payload is the report app, not an error page.

    The whole document is searched: the embedded dataset sits about a megabyte
    into the page, so a window is not enough. "West Nile" always appears in the
    title; "Affected" or "WNF" appear in the table configuration.
    """
    text = payload.decode("utf-8", "ignore")
    return "West Nile" in text and ("Affected" in text or "WNF" in text)


def _write(path: Path, payload: bytes) -> bool:
    """Store a capture unless it already exists; return True when written."""
    if path.exists():
        print(f"  skip (already have) {path.name}")
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    print(f"  saved {path.name}  ({len(payload) / 1_000_000:.1f} MB)")
    return True


def capture_live(as_of: date) -> None:
    """Fetch the live report application and store today's snapshot."""
    print(f"live capture as of {as_of.isoformat()}")
    payload = _fetch(LIVE_URL)
    if not _looks_like_report(payload):
        print("  WARNING: payload does not look like the report app; not saving", file=sys.stderr)
        return
    _write(RAW_DIR / f"vintage_{as_of.isoformat()}.html", payload)


def harvest_wayback(limit: int | None = None) -> None:
    """Download every Internet Archive capture of the report app we do not have."""
    print("enumerating Internet Archive captures…")
    listing = json.loads(_fetch(WAYBACK_CDX).decode("utf-8"))
    rows = listing[1:] if listing and listing[0][0] == "timestamp" else listing
    print(f"  {len(rows)} captures found")

    downloaded = 0
    for timestamp, original, _status in rows:
        if limit is not None and downloaded >= limit:
            print(f"  stopping at the requested limit ({limit})")
            break
        day = f"{timestamp[0:4]}-{timestamp[4:6]}-{timestamp[6:8]}"
        target = RAW_DIR / f"vintage_{day}.html"
        if target.exists():
            print(f"  skip (already have) {target.name}")
            continue
        raw_url = f"https://web.archive.org/web/{timestamp}id_/{original}"
        try:
            payload = _fetch(raw_url)
        except (urllib.error.URLError, TimeoutError) as exc:
            print(f"  WARNING: {day} failed: {exc}", file=sys.stderr)
            continue
        if not _looks_like_report(payload):
            print(f"  WARNING: {day} does not look like the report app; skipped", file=sys.stderr)
            continue
        if _write(target, payload):
            downloaded += 1
        time.sleep(REQUEST_DELAY_SECONDS)

    print(f"done: {downloaded} new capture(s)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mode", choices=["live", "wayback"], required=True)
    parser.add_argument("--as-of", help="override the live capture date (YYYY-MM-DD)")
    parser.add_argument("--limit", type=int, help="wayback mode: maximum new downloads")
    args = parser.parse_args()

    if args.mode == "live":
        as_of = datetime.strptime(args.as_of, "%Y-%m-%d").date() if args.as_of else date.today()
        capture_live(as_of)
    else:
        harvest_wayback(limit=args.limit)

    print("next: run `make extract` to rebuild data/interim/vintages_long.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
