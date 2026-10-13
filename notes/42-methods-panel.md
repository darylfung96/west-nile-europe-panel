# 42 — Panel construction: keys, outcome, and the Italy × 2024 gate

How the NUTS3 panel is assembled, and the evidence that the joins hold.
Built by [`../scripts/build_italy_slice.py`](../scripts/build_italy_slice.py).
Source caveats live on the source pages ([21](21-ecdc-access.md),
[22](22-environment-sources.md)); this page holds the design and the result.

## Keys and grain

| Layer | Key | Grain | Italy availability |
|---|---|---|---|
| Regions | NUTS 2021 level 3 `NUTS_ID` | region | 107 |
| Population | Eurostat geo code | region-year | 107 |
| Water | Earth Engine zonal statistic | region | 107 |
| Outcome | ECDC `place_code` | region-season (cumulative) | 38 affected in 2024 |

## Water features in the slice

| Column | Meaning |
|---|---|
| `gsw_occurrence`, `gsw_seasonality`, `gsw_recurrence` | long-term character: share of months with water, months per year, recurrence |
| `summer_wet_fraction` | share of the region under water in an average Jul–Sep month, 2015–2021 |
| `summer_wet_months` | within-summer persistence: how many of the 21 summer months held water |
| `summer_water_std` | between-year variability — permanent water barely moves, temporary water swings with the rain |
| `summer_water_km2` | mean summer water extent in km² |

## Outcome definition

`affected = 1` if the region appears in the season's **final weekly vintage**
(2024: the 30 December capture, from 9 archived snapshots). Regions that appear
mid-season and are dropped from the final table are listed in the coverage
report — an outcome built only from the last capture would miss them, so the
union across vintages is carried alongside as a check.

## The Italy × 2024 gate (2026-10-13)

75 s end to end at 100 m water sampling. Regenerable with
`python scripts/build_italy_slice.py`; coverage report at
`data/interim/italy_2024_coverage.md`.

| Check | Result |
|---|---|
| NUTS3 regions | 107 |
| … with population | 107 |
| … with water statistics | 107 |
| … affected in 2024 | 38 (36 %) |
| ECDC codes unmatched to a boundary | **0** |
| Region names agree between GISCO and ECDC | verified by eye, see below |

**Water layer validation.** The ten Italian regions with most summer water are
Brescia (239 km²), Verona (177), Ferrara (147), Viterbo (131), Foggia (129),
Perugia (125), Como (103), Varese (102) — Lake Garda and Lake Iseo, the Po
delta, Lake Bolsena, the Foggia lagoons, Lake Trasimeno, Lake Como, Lake
Maggiore. The layer recovers the water bodies it is supposed to. National summer
total: 2,717 km², 0.91 % of land.

**First look, not a finding.** Comparing the 38 affected against the 69
unaffected regions (medians): population density 212 vs 162 per km², summer
water 10.4 vs 8.0 km², and **inter-annual water variability 0.0008 vs 0.0004 —
twice as unstable in affected regions**. The most unstable summer water sits in
the irrigated and riverine north (Gorizia, Venezia, Rovigo, Pavia — the rice
paddies, Udine); the most stable is in urbanised or dry regions (Monza, Pescara,
Isernia). Long-term water *occurrence* runs the other way — 77.9 % vs 85.1 % —
and seasonality is nearly equal (9.1 vs 9.7 months).

The shape of the signal is therefore **people plus unstable, seasonal water, not
permanent water** — which is the mechanism the clinician predicted and the
Californian work found (irrigation decoupling local water from rainfall). One
country-season cannot carry that claim; it sets the hypothesis for the
multi-country, multi-year analysis.

## What the gate proved, and what it did not

Proved: every source joins on a key we already hold; the region key survives
between GISCO, Eurostat and ECDC without a code map; the water features are real
and interpretable; the whole slice rebuilds in about a minute.

Not yet tested: the **climate layer** (ERA5-Land) is the one source still outside
the gate; non-Italian `place_code`s (GAUL-style codes for non-EU countries,
border revisions) will need a map that Italy did not; and animal/host layers are
absent.

## Constraints the gate found

- **2024 vintages carry no case counts** — four columns only, so the outcome is
  binary there; counts start with the 2025 season ([21](21-ecdc-access.md)).
- **JRC Global Surface Water ends December 2021**, so summer water is a
  2015–2021 July–September climatology. Forecast-safe, but blind to drought-year
  variation ([22](22-environment-sources.md)).
- **GISCO leaves `AREA_KM2` empty for Italy**, so region areas are computed
  geodesically from the boundary geometry (validated against published province
  areas: within 0.3 %).
