"""Parsing of archived ECDC weekly West Nile virus report snapshots.

The ECDC weekly report application (wnv-weekly.ecdc.europa.eu) publishes one
dated snapshot — a "vintage" — of the season's human cases for every affected
small administrative region. Each vintage embeds its dataset as parallel JSON
column arrays inside the page HTML. Comparing successive vintages shows how
strongly the official picture is revised upward after the fact (for example,
Napoli showed 4 confirmed cases on 7 August 2025 and 72 by 27 September 2025).

The page layout has changed over the years: older vintages list affected areas
only (country, region, code, flag), newer ones add probable, confirmed and total
case counts, and the column order is not stable. This module therefore locates
the arrays structurally and names each column from its contents, so every
layout maps onto the same canonical schema.

It is deliberately standard-library only, so that the parser and its tests run
in any environment with no installation step.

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

#: Canonical column order for a parsed vintage, oldest layout first.
CANONICAL_ORDER = (
    "country",
    "place_code",
    "region",
    "newly_affected",
    "probable_cases",
    "confirmed_cases",
    "total_cases",
)

_COUNT_NAMES = ("probable_cases", "confirmed_cases", "total_cases")
_FLAG_VALUES = {"Yes", "No"}
_CODE_RE = re.compile(r"^[A-Z]{2}[A-Z0-9]{2,3}$")
#: Region codes used only as a fast anchor; they are data-dependent, so the
#: structural scan below is the real guarantee.
_ANCHOR_CODES = ("ITI43", "ITF33", "EL612")


#: Table headers used by the application, mapped to canonical names. Used as a
#: fallback for vintages with no rows, where contents cannot be inspected.
_HEADER_MAP = {
    "Country": "country",
    "Affected region": "region",
    "Affected area": "region",
    "NUTS and GAUL level code": "place_code",
    "NUTS or GAUL code": "place_code",
    "Newly affected region": "newly_affected",
    "First reported this week": "newly_affected",
    "Number of probable cases": "probable_cases",
    "Probable human cases": "probable_cases",
    "Number of confirmed cases": "confirmed_cases",
    "Confirmed human cases": "confirmed_cases",
    "Total human cases": "total_cases",
}
_HEADER_RE = re.compile(r'"name":"([^"]{1,60})"')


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


def _is_numeric(value: object) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return True
    return isinstance(value, str) and value.isdigit()


def _column_matches(column: list, predicate) -> bool:
    """True when at least half (and at least one) of a column's sample matches."""
    sample = column[:50]
    if not sample:
        return False
    hits = sum(1 for value in sample if predicate(value))
    return hits > 0 and hits * 2 >= len(sample)


def _looks_like_column_bundle(obj: object, html: str = "") -> bool:
    """True when ``obj`` has the shape of the embedded dataset.

    A bundle is a list of equal-length columns containing at least a region-code
    column and either a Yes/No flag column or numeric count columns. The test is
    structural because both the column order and the column set vary by season.

    An all-empty bundle is accepted when the page carries the report's own table
    markers: that is an early-season week in which no region is affected yet,
    which is data rather than a broken page.
    """
    if not isinstance(obj, list) or len(obj) < 4:
        return False
    if not all(isinstance(col, list) for col in obj):
        return False
    if len({len(col) for col in obj}) != 1:
        return False
    if not obj[0]:
        return "NUTS" in html and "onfirmed" in html

    has_code = any(_column_matches(col, lambda v: isinstance(v, str) and _CODE_RE.match(v)) for col in obj)
    has_flag = any(_column_matches(col, lambda v: isinstance(v, str) and v in _FLAG_VALUES) for col in obj)
    has_counts = any(_column_matches(col, _is_numeric) for col in obj)
    return has_code and (has_flag or (has_counts and len(obj) >= 5))


def _find_column_arrays(html: str) -> list[list]:
    """Locate the parallel column arrays embedded in the page HTML.

    Fast path: anchor on a region code that usually appears in the dataset and
    walk backwards to the array that decodes there. Fallback: scan every nested
    array start in the document and accept the first one with the right shape —
    this covers weeks when none of the anchor regions had cases.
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
            if _looks_like_column_bundle(obj, html):
                return obj
            pos = start

    for match in re.finditer(r"\[\[", html):
        try:
            obj, _ = decoder.raw_decode(html, match.start())
        except ValueError:
            continue
        if _looks_like_column_bundle(obj, html):
            return obj

    raise VintageParseError("embedded column arrays not found in page HTML")


def _assign_column_names(arrays: list[list]) -> list[str]:
    """Name each array from its contents, so every layout maps to one schema.

    Rules: a region-code column becomes ``place_code``; a Yes/No column becomes
    ``newly_affected``; numeric columns become the case counts in order; of the
    remaining text columns, the one with fewer distinct values is the country
    and the more varied one is the region.
    """
    names: list[str | None] = [None] * len(arrays)
    numeric_columns: list[int] = []
    text_columns: list[int] = []

    for index, column in enumerate(arrays):
        if _column_matches(column, lambda v: isinstance(v, str) and _CODE_RE.match(v)):
            names[index] = "place_code"
        elif _column_matches(column, lambda v: isinstance(v, str) and v in _FLAG_VALUES):
            names[index] = "newly_affected"
        elif _column_matches(column, _is_numeric):
            numeric_columns.append(index)
        elif _column_matches(column, lambda v: isinstance(v, str)):
            text_columns.append(index)

    for position, index in enumerate(numeric_columns):
        names[index] = _COUNT_NAMES[position] if position < len(_COUNT_NAMES) else f"extra_numeric_{position}"

    if len(text_columns) >= 2:

        def distinct_ratio(index: int) -> float:
            column = arrays[index]
            return len(set(column)) / max(1, len(column))

        ordered = sorted(text_columns, key=distinct_ratio)
        names[ordered[0]] = "country"
        names[ordered[1]] = "region"
        for index in ordered[2:]:
            names[index] = f"extra_text_{index}"
    elif len(text_columns) == 1:
        names[text_columns[0]] = "region"

    return [name if name is not None else f"unused_{index}" for index, name in enumerate(names)]


def _header_names(html: str, n_columns: int) -> list[str] | None:
    """Canonical column names taken from the page's own table headers.

    Used when contents cannot decide — an empty week has no values to inspect.
    Returns None when the page's headers do not line up with the array count.
    """
    names: list[str] = []
    for label in _HEADER_RE.findall(html):
        key = re.sub(r"\s+", " ", re.sub(r"[._]", " ", label).replace("*", "")).strip()
        mapped = _HEADER_MAP.get(key)
        if mapped:
            names.append(mapped)
    if len(names) == n_columns and len(set(names)) == n_columns:
        return names
    return None


def parse_vintage_html(html: str, source: str = "") -> Vintage:
    """Parse page HTML into a :class:`Vintage`.

    Content-based naming resolves every ordinary vintage; the page's own table
    headers are used as a fallback when contents cannot decide (empty weeks).

    Raises :class:`VintageParseError` when the embedded dataset is absent — for
    example, when handed a plain-text rendering of the page.
    """
    arrays = _find_column_arrays(html)
    names = _assign_column_names(arrays)
    if any(name.startswith("unused_") for name in names):
        names = _header_names(html, len(arrays)) or names
    rows = tuple(dict(zip(names, values)) for values in zip(*arrays))
    used = tuple(name for name in CANONICAL_ORDER if name in names)
    return Vintage(source=source, columns=used, rows=rows)


def write_csv(vintage: Vintage, path: Path) -> None:
    """Write a vintage as CSV with one row per region."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(vintage.columns))
        writer.writeheader()
        writer.writerows(vintage.rows)
