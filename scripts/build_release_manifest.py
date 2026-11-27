"""Write the checksum manifest for the released data files.

A reader who downloads `data/release/` can recompute every digest here and know the
files match the ones the paper was built from. A digest identifies a version; it does
not certify that the analysis is right, and the manifest says so.

Run: `make release-manifest`.
"""

from __future__ import annotations

import hashlib
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "data" / "release"

DESCRIPTIONS = {
    "panel_2016_2026.parquet": "1,514 NUTS3 regions by season, 2016-2026, with one "
                              "count_status per region-season",
    "model_frame.csv": "the 6,111 rows the models see, with features and split labels",
    "panel_schema.json": "column meanings and the six count_status values",
    "regions.csv": "region identifiers, names, countries and centroids",
    "codebook.md": "human-readable description of every panel column",
}


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    files = sorted(p for p in RELEASE.glob("*") if p.is_file() and p.name != "MANIFEST.md")
    rows = [
        "# Release manifest",
        "",
        f"Written {date.today().isoformat()} by `scripts/build_release_manifest.py`.",
        "",
        "Five files carry the data the manuscript was built from, and the digest beside",
        "each one is what `shasum -a 256` returns for it today. A match says the file is",
        "this version and says nothing about whether the analysis behind it is right,",
        "which is what the tests in `tests/` are for.",
        "",
        "| File | Bytes | SHA-256 | What it holds |",
        "|---|---:|---|---|",
    ]
    for path in files:
        rows.append(
            f"| {path.name} | {path.stat().st_size:,} | `{digest(path)}` | "
            f"{DESCRIPTIONS.get(path.name, 'released artefact')} |")
    rows += [
        "",
        "`data/raw/` is not in this release because it holds third-party downloads whose",
        "own terms govern redistribution; `data/raw/*/MANIFEST.md` records the source,",
        "the retrieval date and the licence for each.",
        "",
    ]
    out = RELEASE / "MANIFEST.md"
    out.write_text("\n".join(rows))
    print(f"wrote {out.relative_to(ROOT)} ({len(files)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
