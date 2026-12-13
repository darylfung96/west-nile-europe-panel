#!/usr/bin/env python3
"""Entry point: restore the frozen Europe intermediates from the release.

    make frozen

The release carries the intermediates the tests and the refit read, so a clone
can run them without rebuilding the panel from the cached sources. Files are
copied only when absent, so a working tree that already holds fresher outputs
is left alone.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "release" / "frozen"
TARGET = ROOT / "data" / "interim" / "europe"


def main() -> int:
    if not SOURCE.is_dir():
        print(f"missing {SOURCE}")
        return 1
    copied = 0
    for path in SOURCE.rglob("*"):
        if not path.is_file():
            continue
        dest = TARGET / path.relative_to(SOURCE)
        if dest.exists():
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        copied += 1
    print(f"frozen intermediates in place: {copied} copied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
