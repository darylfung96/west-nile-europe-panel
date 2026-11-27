"""Number tokens: a manuscript value that names its own row in the metrics table.

A token looks like ``{{NUM:model=F|metric=poisson_deviance|view=all|year=all}}``.
The writer does not type the number; the generator substitutes it, and
``tests/test_numbers.py`` resolves the same coordinates against the frozen
fixture and compares. That is a correspondence check, so swapping two models'
values fails, where a plain "does this number appear anywhere" check would pass.

Keeping the resolver here, rather than inside the test, means the generator and
the checker cannot disagree about what a token means.
"""

from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

import pandas as pd

TOKEN = re.compile(r"\{\{NUM:(?P<spec>[a-z_]+=[^}|]+(?:\|[a-z_]+=[^}|]+)*)\}\}")
KEY = ("model", "variant", "metric", "view", "year")
REQUIRED = ("model", "metric")
DEFAULT_PLACES = 4


class NumberError(ValueError):
    """A token that does not resolve to exactly one row, or a value mismatch."""


def parse_spec(spec: str) -> dict[str, str]:
    """Split ``k=v|k=v`` into a dict, rejecting unknown and duplicate keys."""
    out: dict[str, str] = {}
    for part in spec.split("|"):
        if "=" not in part:
            raise NumberError(f"token part {part!r} is not key=value")
        k, v = part.split("=", 1)
        if k not in KEY:
            raise NumberError(f"unknown token key {k!r}; known keys are {', '.join(KEY)}")
        if k in out:
            raise NumberError(f"duplicate token key {k!r}")
        out[k] = v
    for k in REQUIRED:
        if k not in out:
            raise NumberError(f"token is missing {k!r}; got {sorted(out)}")
    return out


def resolve(table: pd.DataFrame, spec: str | dict[str, str]) -> float:
    """The single ``value`` matching the coordinates, or raise."""
    coords = parse_spec(spec) if isinstance(spec, str) else dict(spec)
    mask = pd.Series(True, index=table.index)
    for k, v in coords.items():
        mask &= table[k].astype(str) == str(v)
    hit = table[mask]
    if hit.empty:
        raise NumberError(f"no row for {coords}")
    if len(hit) > 1:
        raise NumberError(f"{len(hit)} rows for {coords}; add a key to disambiguate")
    return float(hit["value"].iloc[0])


def format_value(value: float, places: int = DEFAULT_PLACES) -> str:
    """Round half-up on the decimal string, so 3.57569 prints 3.5757 not 3.5756."""
    if value != value:  # NaN
        return "not stored"
    quantum = Decimal(1).scaleb(-places)
    try:
        return str(Decimal(repr(float(value))).quantize(quantum, rounding=ROUND_HALF_UP))
    except InvalidOperation as exc:  # pragma: no cover - defensive
        raise NumberError(f"cannot format {value!r}") from exc


def render_with_map(text: str, table: pd.DataFrame,
                    places: int = DEFAULT_PLACES) -> tuple[str, list[tuple[str, str, int]]]:
    """Replace every token, and report where each value landed.

    Returns the rendered text plus ``(spec, printed, offset)`` for each token,
    where ``offset`` is the index of the first character of the value in the
    rendered string. The offsets are what let ``check`` verify a value in place
    instead of searching the document for a number that happens to match.
    """
    out: list[str] = []
    placed: list[tuple[str, str, int]] = []
    cursor = 0
    length = 0
    for match in TOKEN.finditer(text):
        between = text[cursor:match.start()]
        out.append(between)
        length += len(between)
        printed = format_value(resolve(table, match.group("spec")), places)
        placed.append((match.group("spec"), printed, length))
        out.append(printed)
        length += len(printed)
        cursor = match.end()
    out.append(text[cursor:])
    return "".join(out), placed


def render(text: str, table: pd.DataFrame, places: int = DEFAULT_PLACES) -> str:
    """The manuscript text with every token replaced by its value."""
    return render_with_map(text, table, places)[0]


NUMERAL = re.compile(r"-?\d+(?:\.\d+)?|not stored")


def check(rendered: str, template: str, table: pd.DataFrame,
          places: int = DEFAULT_PLACES) -> list[str]:
    """Tokens whose printed value, read in place, disagrees with ``table``.

    ``template`` supplies the coordinates and the sentence layout; ``rendered``
    supplies what a reader would see. The walk holds both strings at the same
    offset, so each numeral is read where its own token sits.

    This is a correspondence check. A containment test ("does 3.5757 appear
    somewhere") passes a manuscript that gave XGBoost's deviance to the hurdle,
    because both numbers are present. This one fails, because the value under
    the hurdle's own sentence is the wrong one.
    """
    problems: list[str] = []
    pos = 0        # offset in `rendered`
    cursor = 0     # offset in `template`
    for match in TOKEN.finditer(template):
        gap = template[cursor:match.start()]
        if rendered[pos:pos + len(gap)] != gap:
            problems.append(f"layout diverges before {match.group('spec')}")
            return problems
        pos += len(gap)
        found = NUMERAL.match(rendered, pos)
        if not found:
            problems.append(f"{match.group('spec')}: no number at offset {pos}")
            return problems
        want = format_value(resolve(table, match.group("spec")), places)
        if found.group(0) != want:
            problems.append(f"{match.group('spec')}: printed {found.group(0)!r}, "
                            f"table says {want!r}")
        pos = found.end()
        cursor = match.end()
    if rendered[pos:] != template[cursor:]:
        problems.append("layout diverges after the last number")
    return problems


# The prose uses the typographic minus U+2212 in ranges, which is not ASCII
# hyphen. Folding it here keeps the scan independent of typesetting choices.
DECIMAL = re.compile(r"(?<![\w.])(?P<sign>[-\u2212])?\d+\.\d{3,6}(?!\.\d)(?!\w)")


def bare_numbers(text: str) -> list[tuple[int, str]]:
    """Decimal literals in the prose, with their line numbers.

    A model metric written by hand instead of as a token shows up here. The
    test then checks each one against a whitelist of numbers that are not model
    metrics (counts, shares, years), so a typed value has to be justified once
    rather than creeping in unnoticed.
    """
    out = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("|") and "{{NUM:" in line:
            continue
        for match in DECIMAL.finditer(line):
            raw = match.group(0).replace("\u2212", "-")
            out.append((lineno, raw))
    return out


def swap(table: pd.DataFrame, a: str, b: str) -> pd.DataFrame:
    """Copy of ``table`` with two models' values exchanged on shared rows.

    Exists so the test can prove the correspondence check fails on the exact
    defect that started this work: a metric attributed to the wrong model.
    """
    out = table.copy()
    keys = ["variant", "metric", "view", "year"]
    left = out[out["model"] == a].set_index(keys)["value"]
    right = out[out["model"] == b].set_index(keys)["value"]
    shared = left.index.intersection(right.index)
    if shared.empty:
        raise NumberError(f"models {a!r} and {b!r} share no rows to swap")

    def assign(model: str, series: pd.Series) -> None:
        mask = out["model"] == model
        keyed = out.loc[mask, keys].apply(tuple, axis=1)
        lookup = {k: v for k, v in series.items()}
        out.loc[mask, "value"] = [lookup.get(k, v) for k, v in zip(keyed, out.loc[mask, "value"])]

    assign(a, right.loc[shared])
    assign(b, left.loc[shared])
    return out
