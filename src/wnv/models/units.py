"""Labels for the panel codebook, shared by the table and appendix builders.

The panel schema stores machine units (`degC`, `m s-1`, `km2`, `share`). A
journal prints `°C`, `m s⁻¹`, `km²`, `proportion`. Keeping the mapping here
rather than in each generator means the manuscript table and Appendix A cannot
disagree about what a column measures, and a new unit shows up as itself rather
than silently passing through as a raw token.
"""

from __future__ import annotations

# Keyed by the exact token in panel_schema.json. A unit not listed here is
# returned unchanged, which is visible as an oddity in the output rather than a
# silent error, so it gets noticed and added.
UNIT_LABEL = {
    "0/1": "0 or 1",
    "ISO week": "ISO week",
    "cases": "cases",
    "code": "identifier",
    "degC": "\u00b0C",
    "degrees": "degrees",
    "index": "index",
    "km2": "km\u00b2",
    "m": "m",
    "m s-1": "m s\u207b\u00b9",
    "mm": "mm",
    "percent": "%",
    "persons": "persons",
    "persons per km2": "persons per km\u00b2",
    "share": "proportion",
    "source units": "source units",
    "text": "text",
    "year": "year",
}

# Units that carry no information a reader needs in a label, so the label ends
# at the description.
SILENT = {"identifier", "text", "0 or 1"}


def unit(token: object) -> str:
    """The printed form of a schema unit, or the token itself when unknown."""
    if token is None:
        return ""
    text = str(token).strip()
    return UNIT_LABEL.get(text, text)


def with_unit(description: str, token: object) -> str:
    """A description with its unit appended, unless the unit adds nothing."""
    label = unit(token)
    description = str(description).strip().rstrip(".")
    if not label or label in SILENT:
        return description
    return f"{description} ({label})"
