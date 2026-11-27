# Retrieval manifest — ECDC annual regional tables, 2021–2023

Downloaded with curl on **2026-10-25** from ECDC's publication pages. Raw files
are immutable; the parser is [`../../scripts/extract_ecdc_annual.py`](../../scripts/extract_ecdc_annual.py)
and the tidy table is `data/interim/ecdc_annual_long.csv`.

| File | Bytes | sha256 | ECDC page | Download |
|---|---:|---|---|---|
| `WNV_2021.xlsx` | 9,760 | `ec67b3eb4353c944307b07b4be3b8a2f6f9dbcf62d91e3531aff18ed7d36228b` | [Data set, June–December 2021](https://www.ecdc.europa.eu/en/publications-data/data-set-transmission-west-nile-virus-june-december-2021) | `https://www.ecdc.europa.eu/sites/default/files/documents/WNV_June_to_Nov_2021_0.xlsx` |
| `WNV_2022.csv` | 5,501 | `a66f213cb9ada9653cf66408b09b09cfb7e27fb95c9ee2d381907051ccff9b17` | [Transmission, July–December 2022](https://www.ecdc.europa.eu/en/publications-data/transmission-west-nile-virus-july-december-2022) | `https://www.ecdc.europa.eu/sites/default/files/documents/WNV_2022.csv` |
| `WNV_2023.xlsx` | 31,260 | `706b3d9a7f3735a0fdd2580b901423b95861d6f2d939638805857cb5f6e11ad6` | [Transmission, 2023 season](https://www.ecdc.europa.eu/en/publications-data/transmission-west-nile-virus-2023-season) | `https://www.ecdc.europa.eu/sites/default/files/documents/transmission-WNV-2023-season.xlsx` |

## What the files contain

Each table has `Place Of Infection`, `Location Name`, `First Human case reported`,
`Number of human cases` and `Number of confirmed human cases` (2021 also carries
outbreak and population columns; 2023 carries outbreak columns). Codes are NUTS3
for most countries, GAUL1 (`RSG…`) for Serbia, and `CY000` for Cyprus in 2023
because ECDC published no region-level Cypriot row that season.

## Totals and caveats

- **2021:** 46 human-case rows, **157** cases in the 2021-W52 snapshot. ECDC's
  final 2021 total was **159**; two cases were added after this table.
- **2022:** 115 human-case rows, **1,335** cases, against ECDC's published
  **1,340** (the table is the 30 June 2023 snapshot).
- **2023:** 141 human-case rows, **801** cases; ECDC's summary reports **728**
  human cases (709 locally acquired + 19 travel-associated) for the EU/EEA.
  The table includes EU-neighbouring countries, which the EU/EEA summary leaves
  out; that is the main difference, not the animal-outbreak rows (the parser
  drops those).

The parser drops rows with no human case count and no first-case date (regions
listed only because of animal outbreaks). It does not fill unlisted regions with
zeros; that belongs to the season-panel build, where the region universe is fixed.
