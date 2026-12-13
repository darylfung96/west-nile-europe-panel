# Europe data — file guide

Start with **`panel_2016_2026.csv`**.
<!-- prose-ok: file guide -->
It has one row per region per year.

<!-- prose-ok: target guidance -->
For total cases, use **`cases_total_filled.csv`**; every target value is filled.

## Files

| File | Rows | Use |
|---|---:|---|
| [`panel_2016_2026.csv`](panel_2016_2026.csv) | 16,654 | Main table: all regions, all years |
| [`cases_total_filled.csv`](cases_total_filled.csv) | 6,001 | Total cases with zeros filled; 2016–2023 and 2025; no missing target |
| [`cases_total_filled_with_2026.csv`](cases_total_filled_with_2026.csv) | 6,997 | Same, plus incomplete 2026 |
| [`cases_complete.csv`](cases_complete.csv) | 801 | Positive cases only; affected-area analysis |
| [`cases_all.csv`](cases_all.csv) | 996 | Every positive case number, including unfinished 2026 |
| [`labels.csv`](labels.csv) | 16,654 | Cases, population and source notes |
| [`regions.csv`](regions.csv) | 1,514 | Region names, countries and locations |
| [`static/water.csv`](static/water.csv) | 1,514 | Long-term and summer water |
| [`static/landcover.csv`](static/landcover.csv) | 1,514 | Land cover and height |
| [`environment/2016.csv`](environment/2016.csv) … [`2026.csv`](environment/2026.csv) | 1,514 each | Weather and greenness for each year |
| [`reports/label_coverage.md`](reports/label_coverage.md) | — | Case coverage by year |
| [`reports/panel_coverage.md`](reports/panel_coverage.md) | — | Join completeness by year |
| [`results/cases_total_spearman_simple.csv`](results/cases_total_spearman_simple.csv) | 30 | Total-case screen with only the key columns |
| [`results/correlations.csv`](results/correlations.csv) | 30 | First feature screen |
| [`results/correlations.md`](results/correlations.md) | — | First feature screen, readable |

## Folders

- `static/` — one value per region, reused every year.
- `environment/` — one file per year.
- `reports/` — coverage checks.
- `results/` — analysis output.

## Rebuild

```bash
make europe-labels
make europe-static
make europe-env
make europe-panel
make europe-audit
```

<!-- prose-ok: build note -->
The main table and the two case files are written by `make europe-panel`.

## Count model

| Path | What it is |
|---|---|
| `model_frame.csv` | One row per region-season for the count model: 2016–2023 from the filled panel, 2024 from `panel_2016_2026.csv`; raw features, `split`, `headline`, country group, lag columns |
| `hurdle_fit.pkl` | Frozen fit for Model F and the climate baseline, plus the XGBoost challenger |
| `results/count-model/` | Metrics, coefficients, predictions, 2024 forecast, importance and figures; see its own README |

Rebuild with `make hurdle`; the design is `papers/paper-2-transferability/PLAN-COUNT-MODEL.md`.
