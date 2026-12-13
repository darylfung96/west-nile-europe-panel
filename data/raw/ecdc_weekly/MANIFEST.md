# Retrieval manifest — ECDC weekly vintages and the 2024 case list

## Weekly report vintages

`vintage_<as-of-date>.html` holds the ECDC weekly West Nile virus page as published
on that date, harvested by `scripts/harvest_ecdc_vintages.py` into this directory.
The parser is `scripts/extract_vintages.py` and it reads only `*.html`, so the CSV
below cannot enter the vintage table.

## 2024 case list

The December 2024 page links a downloadable dataset. The manuscript quotes its
shape; this copy is the retrieval that was counted.

| File | Bytes | sha256 | Retrieval | Source |
|---|---:|---|---|---|
| `download_2026-12-06_cases.csv` | 125,566 | `c92a9f952c190ccc5671b9bed8cf4078bf237ea63cd306fbbf058ca4bcffbd64` | 2026-12-06; first inspected 2026-11-20 | `https://opendata.ecdc.europa.eu/wnv/cases/csv/data.csv` |

Shape, recounted from this file on 2026-12-06:

| Quantity | Value |
|---|---:|
| Rows | 2,694 |
| Distinct places | 214 |
| Countries | 19 |

Columns: `Country`, `Place of infection (NUTS3/Gaul1)`, `Place of infection name`,
`TimeCode first human infection reported current season (yyyy-mm-dd)`,
`New places with human cases`, `Data as of`. There is no count column, which is
why the season carries no numbers in the panel.
