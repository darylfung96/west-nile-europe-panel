# Europe NUTS3 label inventory, 2016–2026

Built by `scripts/build_europe_labels.py` in 4 s. Regions: **1514** in **37** NUTS3 countries. Rows: **16,654**.

<!-- prose-ok: coverage definition -->
A blank outcome marks a country outside the source's coverage. Inside a covered country, an absent region is 0.

| Season | Source | Covered countries | Observed regions | Affected | Counts |
|---|---|---:|---:|---:|---|
| 2016 | ECDC Atlas | 8 | 373 | 56 | observed_zero=317, total_and_confirmed=56 |
| 2017 | ECDC Atlas | 7 | 365 | 56 | observed_zero=309, total_and_confirmed=56 |
| 2018 | ECDC Atlas | 10 | 392 | 127 | observed_zero=265, total_and_confirmed=127 |
| 2019 | ECDC Atlas | 12 | 784 | 80 | observed_zero=704, total_and_confirmed=80 |
| 2020 | ECDC Atlas | 8 | 749 | 59 | observed_zero=690, total_and_confirmed=59 |
| 2021 | ECDC annual | 7 | 716 | 40 | observed_zero=676, total_and_confirmed=37, total_only=3 |
| 2022 | ECDC annual | 11 | 854 | 99 | observed_zero=755, total_and_confirmed=94, total_only=5 |
| 2023 | ECDC annual | 9 | 811 | 126 | observed_zero=685, total_and_confirmed=110, total_only=16 |
| 2024 | ECDC vintages | 16 | 990 | 184 | no_counts=184, observed_zero=806 |
| 2025 | ECDC vintages | 13 | 957 | 158 | observed_zero=799, total_and_confirmed=158 |
| 2026 | ECDC vintages | 16 | 996 | 195 | incomplete_season=195, observed_zero=801 |

## Known gaps

- **2016–2020:** only NUTS3 codes that match GISCO 2021; GAUL/other codes are excluded.
- **2021–2023:** only NUTS3 rows in the annual tables; GAUL1 and country-level rows are excluded.
- **2024:** binary only; every captured count field is empty.
- **2025:** `cases_total` is confirmed plus probable when ECDC omits a total.
- **2026:** incomplete season; counts are as reported through the latest capture.
- **Population 2026:** Eurostat has not published it; 2025 population is reused.

## Files

- `data/interim/europe/regions.csv` — 1,514 regions
- `data/interim/europe/labels.csv` — 16,654 region-season rows

Inputs: `NUTS_RG_01M_2021_4326_LEVL_3.geojson` sha256 `554336d416056abc…`, `atlas_long.csv` sha256 `9d166877c015e389…`, `ecdc_annual_long.csv` sha256 `fe853e708c6bed25…`, `vintages_long.csv` sha256 `2a959b67f8715f6a…`.
