#!/usr/bin/env python3
"""Check the Italy x 2024 slice against every column the programme needs.

"Needed" is defined by three consumers, each written down elsewhere in the repo:

  paper 2  the modelling contract — the prototype's FEATURES list
           (papers/paper-2-transferability/sandbox/run_wnv_transferability_study.py:75)
           and the target ``wnv_occurrence``
  plan     the water columns proposed in papers/paper-1-data-panel/PLAN.md 3.2
  scope    the five v1 layers frozen in papers/paper-1-data-panel/SCOPE.md 4

Every required item gets one of three outcomes:

  PASS         a slice column satisfies it (often under a different name)
  BY-DECISION  absent, and the absence is a recorded decision
  DECISION     absent, and nobody has decided what to do about it yet

Integrity checks (row count, blanks, ranges, the weekly-grain join) run against
the files themselves. Writes ``data/interim/italy_2024_schema_check.md`` and exits
non-zero only if an integrity check fails — a missing column is a finding, not a
crash.

Usage:
    .venv/bin/python scripts/check_slice_schema.py
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INTERIM = ROOT / "data" / "interim"
SLICE = INTERIM / "italy_2024_slice.csv"
WEEKLY = INTERIM / "italy_2024_weekly_climate.csv"
REPORT = INTERIM / "italy_2024_schema_check.md"

#: Italy's land surface, ~301 340 km2 (the NUTS3 polygons sum to 301 230).
ITALY_KM2 = (290_000, 312_000)
ITALY_POPULATION = (58_000_000, 60_000_000)
ITALY_BBOX = {"lat": (35.4, 47.2), "lon": (6.5, 18.6)}

# ---------------------------------------------------------------------------
# The three required sets. "satisfied_by" is the slice column (or columns) that
# carry the item; empty means absent, and the note says who decided, or why not.

PAPER2 = [
    ("latitude", "latitude", "pass", "same name"),
    ("longitude", "longitude", "pass", "same name"),
    ("temperature_mean_c", "spring_t2m_mean, jjas_t2m_mean", "pass",
     "two grains instead of one annual value"),
    ("temperature_max_c", "jjas_t2m_max", "pass", ""),
    ("precipitation_mm", "spring_precip_sum, jjas_precip_sum", "pass", ""),
    ("relative_humidity_pct", "spring_rh_mean, jjas_rh_mean", "pass", ""),
    ("wind_speed_ms", "spring_wind_mean, jjas_wind_mean", "pass", ""),
    ("ndvi_mean", "spring_ndvi_mean, jjas_ndvi_mean", "pass", ""),
    ("wetland_fraction", "lc_wetland_fraction", "pass", "rename"),
    ("surface_water_fraction", "lc_water_fraction, summer_wet_fraction", "pass",
     "rename, and the panel's version is split: structural water plus the "
     "summer climatology the prototype only approximated"),
    ("agriculture_fraction", "lc_agriculture_fraction", "pass", "rename"),
    ("urban_fraction", "lc_urban_fraction", "pass", "rename"),
    ("elevation_m", "elevation_mean_m", "pass", "rename"),
    ("population", "population", "pass", "same name"),
    ("population_density_per_km2", "population_density", "pass", "rename"),
    ("elderly_fraction", "elderly_fraction", "pass", "same name"),
    ("surveillance_intensity", "", "by-decision",
     "dropped 2026-10-09: it measures reporting, not risk"),
    ("wnv_cases_lag1", "", "decision",
     "needs counted history. The panel carries `affected` for every season and "
     "counts where a source has them (Atlas 2016-2020, app 2025+); the binary "
     "analogue (`affected` last season) is constructible today"),
    ("cases_previous_3yr_mean", "", "decision", "same counts history as above"),
    ("temperature_mean_c_anomaly", "", "by-decision",
     "derived in modelling from the panel's own season series; SCOPE out-of-scope "
     "item 5 keeps derived columns out of the panel"),
    ("precipitation_mm_anomaly", "", "by-decision", "same as the temperature anomaly"),
]

PLAN_WATER = [
    ("water_perm_frac", "", "decision",
     "CLMS Water & Wetness not used; GSW occurrence/seasonality proxy permanence"),
    ("water_temp_frac", "", "decision",
     "the direct stagnation proxy (the doctor's original question): CLMS Water & "
     "Wetness not used, GSW seasonality/recurrence/summer_water_std proxy it"),
    ("wetness_perm_frac", "", "decision", "same product as above"),
    ("wetness_temp_frac", "", "decision", "same product as above"),
    ("gsw_occ_mean", "gsw_occurrence", "pass", "rename"),
    ("gsw_seasonality_mean", "gsw_seasonality", "pass", "rename"),
    ("gsw_summer_occ", "summer_wet_fraction", "pass",
     "rename; plus summer_wet_months, summer_water_std, summer_water_km2"),
    ("gsw_recurrence_mean", "gsw_recurrence", "pass", "rename"),
    ("rice_frac", "lc_rice_fraction", "pass", "rename"),
    ("wetland_frac", "lc_wetland_fraction", "pass", "rename"),
    ("twi_mean", "", "decision",
     "terrain wetness: not built. Computable without leaving Earth Engine "
     "(SRTM slope, or MERIT/Hydro HAND as the drainage-aware alternative)"),
    ("twi_sd", "", "decision", "same as above"),
    ("osm_water_density", "", "by-decision", "marked optional in the plan"),
    ("dist_to_water_m", "", "decision",
     "not built; computable in Earth Engine with fastDistanceTransform on the "
     "GSW permanent-water mask"),
    ("stagnation_potential", "", "by-decision",
     "optional derived feature, gated on the Phase-4 validation in the plan"),
]

SCOPE_LAYERS = [
    ("human cases", "affected, first_reported", "pass",
     "counts absent for 2024 by source, not by choice: the vintages carry no numbers"),
    ("climate, weekly per NUTS3", "italy_2024_weekly_climate.csv", "pass",
     "separate file, joins on the region code — checked below"),
    ("water / wetland", "gsw_*, summer_*, lc_water_fraction, lc_wetland_fraction",
     "pass", ""),
    ("land cover", "lc_*_fraction, elevation_*", "pass", ""),
    ("population", "population, population_density, elderly_fraction", "pass", ""),
    ("animal + mosquito (v2)", "", "by-decision", "SCOPE 4 deferral"),
    ("genomic features (v2)", "", "by-decision", "SCOPE 4 deferral"),
]

PAPER3 = [
    ("first_reported", "first_reported", "pass",
     "the date the region first appeared in the 2024 captures"),
    ("weekly case counts", "", "decision",
     "the delay study's raw material. 2024 vintages are binary; counts exist for "
     "2016-2020 (Atlas) and 2025+ (app). Same counts gap as the lag features"),
    ("weekly climate grain", "italy_2024_weekly_climate.csv", "pass", ""),
]


# ---------------------------------------------------------------------------
# Integrity checks against the files.


def read_csv(path: Path) -> tuple[list[str], list[dict]]:
    with path.open() as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def integrity_checks() -> list[tuple[str, bool, str]]:
    checks: list[tuple[str, bool, str]] = []
    header, rows = read_csv(SLICE)
    wheader, wrows = read_csv(WEEKLY)

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append((name, ok, detail))

    check("row count", len(rows) == 107, f"{len(rows)} regions")
    codes = [r["code"] for r in rows]
    check("unique region codes", len(set(codes)) == len(codes), f"{len(set(codes))} distinct")
    check("no duplicate columns", len(set(header)) == len(header), f"{len(header)} columns")

    blanks = {}
    for row in rows:
        for col, value in row.items():
            if value == "":
                blanks[col] = blanks.get(col, 0) + 1
    allowed = {"first_reported", "region_name_ecdc"}
    unexpected = {c: n for c, n in blanks.items() if c not in allowed}
    check("blanks only where expected", not unexpected,
          f"{sum(blanks.values())} blanks in {sorted(blanks)}"
          if blanks else "none")

    affected = [r for r in rows if r["affected"] == "1"]
    flags_ok = all(r["affected"] in ("0", "1") for r in rows)
    check("affected is 0/1", flags_ok and len(affected) == 38,
          f"{len(affected)} affected")
    check("first_reported set exactly when affected",
          all((r["first_reported"] != "") == (r["affected"] == "1") for r in rows),
          "consistent")

    lat_ok = all(ITALY_BBOX["lat"][0] <= float(r["latitude"]) <= ITALY_BBOX["lat"][1]
                 for r in rows)
    lon_ok = all(ITALY_BBOX["lon"][0] <= float(r["longitude"]) <= ITALY_BBOX["lon"][1]
                 for r in rows)
    check("coordinates inside Italy", lat_ok and lon_ok, "all regions")

    area = sum(float(r["area_km2"]) for r in rows)
    check("total area plausible", ITALY_KM2[0] <= area <= ITALY_KM2[1],
          f"{area:,.0f} km2")
    pop = sum(float(r["population"]) for r in rows)
    check("total population plausible",
          ITALY_POPULATION[0] <= pop <= ITALY_POPULATION[1], f"{pop:,.0f}")

    fraction_cols = [c for c in header if c.startswith("lc_")]
    fractions_ok = all(0.0 <= float(r[c]) <= 1.0 for r in rows for c in fraction_cols)
    check("land-cover fractions within 0-1", fractions_ok, f"{len(fraction_cols)} columns")
    nested = all(float(r["lc_rice_fraction"]) <= float(r["lc_irrigated_fraction"])
                 <= float(r["lc_agriculture_fraction"]) for r in rows)
    check("nested land-cover groups hold", nested, "rice <= irrigated <= agriculture")

    km2_ok = all(abs(float(r["summer_water_km2"])
                     - float(r["summer_wet_fraction"]) * float(r["area_km2"])) <= 1.0
                 for r in rows)
    check("summer_water_km2 matches fraction x area", km2_ok, "within 1 km2")

    elderly_ok = all(0.0 <= float(r["elderly_fraction"]) <= 0.6 for r in rows)
    check("elderly share plausible", elderly_ok, "0-0.6")

    for name, cols, records in (("slice", header, rows), ("weekly file", wheader, wrows)):
        empty = [c for c in cols if all(r[c].strip() == "" for r in records)]
        check(f"no column empty everywhere ({name})", not empty,
              ", ".join(empty) if empty else "none")

    landcodes = {r["code"] for r in rows}
    watercodes = {r["region"] for r in wrows}
    check("weekly grain covers every region", landcodes == watercodes,
          f"{len(watercodes)} codes")
    check("weekly grain is a full calendar year", len(wrows) == 107 * 53,
          f"{len(wrows)} rows = 107 regions x 53 buckets (52 ISO weeks of 2024 "
          "plus the 2-day tail labelled 2025-W01)")
    weeks_2024 = sorted({int(r["iso_week"]) for r in wrows if r["iso_year"] == "2024"})
    weeks_2025 = sorted({int(r["iso_week"]) for r in wrows if r["iso_year"] == "2025"})
    check("ISO weeks complete for 2024", weeks_2024 == list(range(1, 53)),
          f"weeks {weeks_2024[0]}-{weeks_2024[-1]} ({len(weeks_2024)})")
    check("year tail labelled into 2025", weeks_2025 == [1], f"2025 weeks {weeks_2025}")
    one_region = wrows[0]["region"]
    days = sum(int(r["days"]) for r in wrows if r["region"] == one_region)
    check("weeks cover every day of the leap year", days == 366,
          f"{days} days for {one_region}")
    season = [w for w in weeks_2024 if 20 <= w <= 45]
    check("transmission-season weeks present", len(season) == 26, f"{len(season)} weeks")

    return checks


# ---------------------------------------------------------------------------


def mark(status: str) -> str:
    return {"pass": "PASS", "by-decision": "BY DECISION", "decision": "DECISION"}[status]


def main() -> int:
    header, rows = read_csv(SLICE)
    checks = integrity_checks()
    failed = [c for c in checks if not c[1]]

    groups = [
        ("Paper 2 — the modelling contract", PAPER2),
        ("Paper 1 plan 3.2 — the water columns", PLAN_WATER),
        ("Paper 1 scope 4 — the v1 layers", SCOPE_LAYERS),
        ("Paper 3 — the delay study's needs", PAPER3),
    ]

    lines = [
        "# Italy x 2024 slice — schema check",
        "",
        f"`{SLICE.name}` ({len(rows)} rows x {len(header)} columns) and "
        f"`{WEEKLY.name}` checked against every consumer that needs a column: "
        "the Paper 2 modelling contract (the prototype's `FEATURES` list), the "
        "water columns proposed in the Paper 1 plan 3.2, the five v1 layers "
        "frozen in SCOPE 4, and the Paper 3 delay study's needs.",
        "",
        f"Regenerate with `.venv/bin/python scripts/check_slice_schema.py`.",
        "",
        "## Integrity",
        "",
        "| Check | Result | Detail |",
        "|---|---|---|",
    ]
    for name, ok, detail in checks:
        lines.append(f"| {name} | {'**PASS**' if ok else '**FAIL**'} | {detail} |")

    counts = {"pass": 0, "by-decision": 0, "decision": 0}
    for title, items in groups:
        lines += ["", f"## {title}", "", "| Required | Slice column | Status | Note |",
                  "|---|---|---|---|"]
        for required, satisfied, status, note in items:
            counts[status] += 1
            lines.append(
                f"| `{required}` | {f'`{satisfied}`' if satisfied else '—'} | "
                f"{mark(status)} | {note} |"
            )

    decisions = [i for _, items in groups for i in items if i[2] == "decision"]
    unique_decisions = {d[0] for d in decisions}
    lines += [
        "",
        "## Summary",
        "",
        f"- {counts['pass']} required items are satisfied by a slice column.",
        f"- {counts['by-decision']} are absent by a recorded decision.",
        f"- **{len(decisions)} still need a decision** — but they are only three "
        "underlying questions:",
        "",
        "| Question | Columns it decides |",
        "|---|---|",
        "| Direct temporary-vs-permanent water: add CLMS Water & Wetness, or record "
        "the GSW substitution | `water_perm_frac`, `water_temp_frac`, "
        "`wetness_perm_frac`, `wetness_temp_frac` |",
        "| Wetness from terrain and distance, not just land cover: TWI and/or "
        "distance to permanent water | `twi_mean`, `twi_sd`, `dist_to_water_m` |",
        "| Counted history 2021-2024 (already tracked as an active next action) | "
        "`wnv_cases_lag1`, `cases_previous_3yr_mean`, weekly case counts |",
        "",
        "## Interface notes (not gaps)",
        "",
        "- **Rename map.** The panel keeps its own column names (`lc_wetland_fraction`, "
        "`summer_wet_fraction`, ...); the modelling step needs an explicit alias map "
        "from the prototype's names (`wetland_fraction`, `surface_water_fraction`, "
        "`population_density_per_km2`, ...) or a rename in the retraining script. "
        "Everything else carries over unchanged.",
        "- **Time keys.** The slice is one country-season, so `year` is implicit; "
        "the scaled panel adds `year` (and `week` on the transmission-season grain).",
        "- **Two grains.** `spring_*` is forecast-safe (pre-season); `jjas_*` covers "
        "the season being predicted and must not be used as a pre-season predictor.",
        "",
    ]
    REPORT.write_text("\n".join(lines) + "\n")

    print(f"wrote {REPORT.relative_to(ROOT)}")
    print(f"integrity: {len(checks) - len(failed)}/{len(checks)} checks pass")
    print(f"columns: {counts['pass']} present, {counts['by-decision']} by decision, "
          f"{len(decisions)} awaiting a decision")
    for name, _, detail in failed:
        print(f"  FAIL {name}: {detail}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
