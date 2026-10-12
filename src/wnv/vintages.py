"""Parsing of archived ECDC weekly West Nile virus report snapshots.

The ECDC weekly report application (wnv-weekly.ecdc.europa.eu) publishes one
dated snapshot — a "vintage" — of the season's human cases for every affected
small administrative region. Each vintage embeds its dataset as parallel JSON
column arrays inside the page HTML. Comparing successive vintages shows how
strongly the official picture is revised upward after the fact (for example,
Napoli showed 4 confirmed cases on 7 August 2025 and 72 by 27 September 2025).

This module locates those arrays, maps them to stable column names, and
returns tidy records. It is deliberately standard-library only, so that the
parser and its tests run in any environment with no installation step.

Typical use::

    from pathlib import Path
    from wnv.vintages import parse_vintage_html, write_csv

    html = Path("data/raw/ecdc_weekly/vintage_2025-09-27.html").read_text()
    vintage = parse_vintage_html(html, source="vintage_2025-09-27.html")
    write_csv(vintage, Path("data/interim/vintage_2025-09-27.csv"))
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass
from pathlib import Path

#: Header labels used by the report application, mapped to stable column names.
KNOWN_HEADERS: dict[str, str] = {
    "Country": "country",
    "NUTS and GAUL level code": "place_code",
    "NUTS or GAUL code": "place_code",
    "Affected region": "region",
    "Affected area": "region",
    "Newly affected region*": "newly_affected",
    "First reported this week*": "newly_affected",
    "Number of probable cases": "probable_cases",
    "Probable human cases": "probable_cases",
    "Number of confirmed cases": "confirmed_cases",
    "Confirmed human cases": "confirmed_cases",
    "Total human cases": "total_cases",
}

#: Fallback layouts for vintages published before the app exposed header names.
POSITIONAL_LAYOUTS: dict[int, list[str]] = {
    6: ["country", "place_code", "region", "newly_affected", "probable_cases", "confirmed_cases"],
    7: ["country", "place_code", "region", "newly_affected", "probable_cases", "confirmed_cases", "total_cases"],
}

#: Region codes that reliably appear in every vintage, used to anchor the search.
_ANCHOR_CODES = ("ITI43", "ITF33", "EL612")
_NAME_RE = re.compile(r'"name":"([^"]{1,60})"')


class VintageParseError(ValueError):
    """Raised when the embedded dataset cannot be located in the page HTML."""


@dataclass(frozen=True)
class Vintage:
    """One dated snapshot of the ECDC weekly report."""

    source: str
    columns: tuple[str, ...]
    rows: tuple[dict[str, object], ...]

    @property
    def n_regions(self) -> int:
        """Number of affected regions listed in this vintage."""
        return len(self.rows)

    def by_code(self, place_code: str) -> dict[str, object]:
        """Return the row for one region code, raising KeyError if absent."""
        for row in self.rows:
            if row.get("place_code") == place_code:
                return row
        raise KeyError(place_code)


def _find_column_arrays(html: str) -> list[list]:
    """Locate the parallel column arrays embedded in the page HTML.

    Strategy: anchor on a region code that always appears in the dataset, then
    walk backwards to the first JSON array that decodes from that position and
    looks like a set of equal-length columns.
    """
    decoder = json.JSONDecoder()
    for anchor in _ANCHOR_CODES:
        idx = html.find(f'"{anchor}"')
        if idx == -1:
            continue
        pos = idx
        while pos > 0:
            start = html.rfind("[", 0, pos)
            if start < 0:
                break
            try:
                obj, _ = decoder.raw_decode(html, start)
            except ValueError:
                pos = start
                continue
            if (
                isinstance(obj, list)
                and len(obj) >= 6
                and all(isinstance(col, list) for col in obj)
                and len({len(col) for col in obj}) == 1
            ):
                return obj
            pos = start
    raise VintageParseError("embedded column arrays not found in page HTML")


def _column_names(html: str, n_columns: int) -> tuple[str, ...]:
    """Resolve stable column names, preferring the page's own header labels."""
    labels = [m.group(1) for m in _NAME_RE.finditer(html) if m.group(1) in KNOWN_HEADERS]
    mapped = [KNOWN_HEADERS[label] for label in labels]
    if len(mapped) == n_columns and len(set(mapped)) == n_columns:
        return tuple(mapped)
    layout = POSITIONAL_LAYOUTS.get(n_columns)
    if layout is None:
        raise VintageParseError(f"no column layout known for {n_columns} columns")
    return tuple(layout)


def parse_vintage_html(html: str, source: str = "") -> Vintage:
    """Parse page HTML into a :class:`Vintage`.

    Raises :class:`VintageParseError` when the embedded dataset is absent —
    for example, when handed a plain-text rendering of the page.
    """
    arrays = _find_column_arrays(html)
    columns = _column_names(html, len(arrays))
    rows = tuple(dict(zip(columns, values)) for values in zip(*arrays))
    return Vintage(source=source, columns=columns, rows=rows)


def write_csv(vintage: Vintage, path: Path) -> None:
    """Write a vintage as CSV with one row per region."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(vintage.columns))
        writer.writeheader()
        writer.writerows(vintage.rows)
