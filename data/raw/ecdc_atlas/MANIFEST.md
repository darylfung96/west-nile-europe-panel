# ECDC Atlas — retrieval provenance

Written by [`../../scripts/extract_atlas.py`](../../scripts/extract_atlas.py)
on 2026-10-13.

- Source: `https://atlas.ecdc.europa.eu/public/AtlasService/rest/GetMeasuresResultsExportFile`, health topic 60
  (West Nile virus infection), `geoLevel=1` (NUTS3/GAUL), `timeUnit=W`.
  Measures and populations are read per dataset because the schema changed over time;
  the per-dataset catalogue is in `measures.json`.
- Weekly snapshots: **117** (2016-W41.WNF.WEEKLY → CURRENT.WNF.WEEKLY), each the picture
  as of that week, carrying the season's series back to its first reported week.
- **Empty in the catalogue** (42 datasets, no measures, header-only
  export): the 2015–2016 era `*.WNF` family and the yearly dataset.
- No 2011–2014 datasets exist.

## Indicators seen across the snapshots

| Indicator | Snapshots |
|---|---|
| `ALL.AFFECTEDAREASCURRPREV` | 117 |
| `ALL.CONFIRMED.CUMULATIVE.COUNT` | 117 |
| `ALL.COUNT` | 117 |
| `ALL.CUMULATIVE.COUNT` | 117 |
| `ALL.FIRSTCASEREPORTED` | 117 |
| `ALL.POPULATION` | 117 |
| `BIRDS.CUMULATIVE.COUNT` | 39 |
| `EQUIDAE.CUMULATIVE.COUNT` | 100 |
