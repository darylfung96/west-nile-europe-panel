# west-nile-europe-panel

A harmonised West Nile virus panel for Europe at province (NUTS3) resolution, and the
code that evaluates regional risk models against it.

The panel covers 1,514 regions in 37 countries over the 2016-2026 seasons. Every
region-season carries one of six reporting statuses rather than a bare count, so a
reported zero, a season with no published number and a region the source never covers
stay distinguishable, because a join to case tables alone renders all three as zero.

## What the data show

The 996 counted region-seasons set what a model can be asked to do, and three facts follow.

- Only 996 of the 16,654 region-seasons carry a published count. A further 6,807 are
  reported zeros and 8,667 are not covered by the source.
- The 2024 season has no published regional counts in any ECDC product. It is present in
  the panel as affected places without numbers.
- Zeros are not distributed evenly: Germany contributes 3,152 of the 6,807, because its
  401 regions enter the reporting system in 2019.

## Using the panel

```python
import pandas as pd
panel = pd.read_parquet("data/release/panel_2016_2026.parquet")
panel.groupby("season")["cases_total"].sum()
```

`data/release/MANIFEST.md` carries a SHA-256 digest for each released file and says what
each one holds. `data/release/codebook.md` describes every column; the six statuses are
`total_and_confirmed`, `total_only`, `incomplete_season`, `observed_zero`, `no_counts` and
`not_covered`.

## Reproducing the analysis

```bash
make test      # restore the frozen intermediates and run the suite
make hurdle    # refit the model and regenerate the metrics
```

`make test` includes the number-provenance checks. `make hurdle` refits the model and
regenerates the metrics. Rebuilding the panel from the cached sources with `make panel` is
a longer path and is not needed to check the reported numbers.

## What is not here

`data/raw/` holds third-party downloads whose own terms govern redistribution, so it is
absent from the release; each source directory carries a manifest recording the origin,
retrieval date and licence. The manuscript sits in `papers/` beside the tables and figures it draws on; `make manuscript`
rebuilds it from the same numbers the tests check, so a paper and a release cannot disagree.

## Licence

Code is MIT under `LICENSE` and the panel and derived tables are CC BY 4.0 under
`LICENSE-DATA`, so the data can be reused with attribution and the code without.

## Citing this

Until the manuscript is published, cite the repository and the release tag; the article
citation goes here once it has a DOI.
