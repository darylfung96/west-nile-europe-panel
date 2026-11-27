"""Parse ECDC's annual regional West Nile virus tables into one tidy table.

ECDC publishes one table per season. The 2021 and 2023 files are Excel
workbooks and the 2022 file is a CSV; all three share the same columns:

    Place Of Infection | Location Name | First Human case reported |
    Number of human cases | Number of confirmed human cases | ...

``Place Of Infection`` is usually a NUTS3 code (``ITF33``), but Serbia is
reported with GAUL1 codes (``RSG125373``) and a country without region detail
appears as ``CY000``. The parser keeps the code as published and records its
level rather than silently dropping or re-coding it.

The module is deliberately standard-library only: xlsx is read as zipped XML,
so the parser and its tests run in the project's base environment.

Typical use::

    from pathlib import Path
    from wnv.annual import parse_annual_dir, write_csv

    rows = parse_annual_dir(Path("data/raw/ecdc_annual"))
    write_csv(rows, Path("data/interim/ecdc_annual_long.csv"))
"""

from __future__ import annotations

import csv
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

#: Canonical column order in ``data/interim/ecdc_annual_long.csv``.
FIELDS = (
    "season",
    "region_code",
    "region_name",
    "level",
    "cases_total",
    "cases_confirmed",
    "first_case_date",
    "source",
)

#: Header text (normalised) -> canonical field.
HEADER_ALIASES = {
    "place of infection": "region_code",
    "location name": "region_name",
    "first human case reported": "first_case_date",
    "first case reported": "first_case_date",
    "number of human cases": "cases_total",
    "number of confirmed human cases": "cases_confirmed",
}

_NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
_CODE_RE = re.compile(r"^[A-Z]{2}[A-Z0-9]{3}$")
_GAUL_RE = re.compile(r"^[A-Z]{3}\d+$")
_SEASON_RE = re.compile(r"(20\d{2})")


def _clean(value: object) -> str:
    """Collapse whitespace and strip invisible characters used in ECDC tables."""
    return re.sub(r"[\s\u200b\ufeff]+", " ", str(value)).strip()


def _normalise_header(value: object) -> str:
    """Lower-case a header and reduce punctuation to single spaces."""
    text = _clean(value).lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _column_index(reference: str) -> int:
    """Zero-based column index from an Excel cell reference such as ``C7``."""
    letters = re.match(r"([A-Z]+)", reference)
    if not letters:
        raise ValueError(f"cell reference has no column: {reference!r}")
    index = 0
    for char in letters.group(1):
        index = index * 26 + (ord(char) - ord("A") + 1)
    return index - 1


def read_csv_rows(path: Path) -> list[list[str]]:
    """Read a CSV, trying UTF-8 then the Windows encoding ECDC used in 2022."""
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            with path.open(newline="", encoding=encoding) as handle:
                return [row for row in csv.reader(handle)]
        except UnicodeDecodeError:
            continue
    raise UnicodeDecodeError("ecdc-annual", b"", 0, 1, f"cannot decode {path}")


def read_xlsx_rows(path: Path) -> list[list[str]]:
    """Read the first worksheet of an xlsx file without openpyxl."""
    with zipfile.ZipFile(path) as archive:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", _NS):
                shared.append(
                    "".join(node.text or "" for node in item.iter(f"{{{_NS['m']}}}t"))
                )

        sheet_name = "xl/worksheets/sheet1.xml"
        if sheet_name not in archive.namelist():
            raise ValueError(f"no first worksheet in {path}")
        root = ET.fromstring(archive.read(sheet_name))

        rows: list[list[str]] = []
        for row in root.findall(".//m:sheetData/m:row", _NS):
            values: dict[int, str] = {}
            for cell in row.findall("m:c", _NS):
                reference = cell.get("r", "")
                if not reference:
                    continue
                kind = cell.get("t")
                value_node = cell.find("m:v", _NS)
                if kind == "s" and value_node is not None and value_node.text is not None:
                    value = shared[int(value_node.text)]
                elif kind == "inlineStr":
                    value = "".join(
                        node.text or "" for node in cell.iter(f"{{{_NS['m']}}}t")
                    )
                elif value_node is not None:
                    value = value_node.text or ""
                else:
                    value = ""
                values[_column_index(reference)] = value
            if values:
                rows.append([values.get(i, "") for i in range(max(values) + 1)])
        return rows


def classify_code(code: str) -> str:
    """Return ``nuts3``, ``gaul1``, ``country`` or ``other`` for a published code."""
    code = _clean(code)
    if _CODE_RE.fullmatch(code):
        return "country" if code.endswith("000") else "nuts3"
    if _GAUL_RE.fullmatch(code):
        return "gaul1"
    return "other"


def _int_or_blank(value: str) -> int | str:
    value = _clean(value)
    if not value:
        return ""
    try:
        return int(float(value))
    except ValueError:
        return ""


def _season_from_name(path: Path) -> str:
    match = _SEASON_RE.search(path.stem)
    if not match:
        raise ValueError(f"cannot tell the season from {path.name}")
    return match.group(1)


def parse_annual_file(path: Path, season: str | None = None) -> list[dict[str, object]]:
    """Parse one ECDC annual table into canonical rows."""
    rows = read_xlsx_rows(path) if path.suffix.lower() == ".xlsx" else read_csv_rows(path)
    if not rows:
        raise ValueError(f"empty ECDC annual table: {path}")

    header_index = None
    columns: dict[str, int] = {}
    for index, row in enumerate(rows):
        normalised = [_normalise_header(cell) for cell in row]
        found = {
            HEADER_ALIASES[cell]: position
            for position, cell in enumerate(normalised)
            if cell in HEADER_ALIASES
        }
        if "region_code" in found and "cases_total" in found:
            header_index = index
            columns = found
            break
    if header_index is None:
        raise ValueError(f"no recognised header in {path}")

    missing = {"region_code", "region_name", "cases_total"} - set(columns)
    if missing:
        raise ValueError(f"{path} is missing columns: {sorted(missing)}")

    season = season or _season_from_name(path)
    parsed: list[dict[str, object]] = []
    for row in rows[header_index + 1 :]:
        if not any(_clean(cell) for cell in row):
            continue
        code = _clean(row[columns["region_code"]]) if columns["region_code"] < len(row) else ""
        if not code:
            continue
        name = _clean(row[columns["region_name"]]) if columns["region_name"] < len(row) else ""
        first = (
            _clean(row[columns["first_case_date"]])
            if "first_case_date" in columns and columns["first_case_date"] < len(row)
            else ""
        )
        total = _int_or_blank(row[columns["cases_total"]]) if columns["cases_total"] < len(row) else ""
        confirmed = (
            _int_or_blank(row[columns["cases_confirmed"]])
            if "cases_confirmed" in columns and columns["cases_confirmed"] < len(row)
            else ""
        )
        if total == "" and confirmed == "" and not first:
            # ECDC includes regions with animal outbreaks but no human case;
            # they are not human case records.
            continue
        parsed.append(
            {
                "season": season,
                "region_code": code,
                "region_name": name,
                "level": classify_code(code),
                "cases_total": total,
                "cases_confirmed": confirmed,
                "first_case_date": first,
                "source": path.name,
            }
        )
    return parsed


def parse_annual_dir(directory: Path) -> list[dict[str, object]]:
    """Parse every ``WNV_*.xlsx`` or ``WNV_*.csv`` in ``directory``."""
    paths = sorted(
        path
        for path in directory.iterdir()
        if path.suffix.lower() in {".xlsx", ".csv"} and path.name.upper().startswith("WNV_")
    )
    if not paths:
        raise FileNotFoundError(f"no WNV_* annual tables in {directory}")

    rows: list[dict[str, object]] = []
    seen: set[tuple[str, str]] = set()
    for path in paths:
        for row in parse_annual_file(path):
            key = (str(row["season"]), str(row["region_code"]))
            if key in seen:
                raise ValueError(f"duplicate region-season in annual tables: {key}")
            seen.add(key)
            rows.append(row)
    return sorted(rows, key=lambda row: (str(row["season"]), str(row["region_code"])))


def write_csv(rows: list[dict[str, object]], path: Path) -> None:
    """Write canonical rows, creating the parent directory if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
