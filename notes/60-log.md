# 60 — Log

Chronological, append-only. Format: `## [YYYY-MM-DD] type | title`
(types: `ingest`, `discovery`, `decision`, `housekeeping`, `lint`).
Tail: `grep "^## \[" notes/60-log.md | tail -5`.

## [2026-09-30] discovery | ECDC weekly reports are archivable and the revision is large
The weekly report application embeds its dataset in the page. The two 2025
captures showed a large upward revision; numbers in [20-wnv-europe](20-wnv-europe.md).

## [2026-09-30] discovery | Novelty position established
Structured searches (PubMed, Europe PMC full text + preprints, GitHub, web)
date-stamped. Gaps: no European NUTS3 delay-aware nowcasting; no cross-country
transfer evaluation for WNV.

## [2026-10-09] decision | Paper numbering settled
Paper 1 = data panel, Paper 2 = transferability, Paper 3 = nowcasting
(supersedes the earlier numbering with nowcasting as Paper 2).

## [2026-10-12] discovery | ECDC Atlas REST API is open
`atlas.ecdc.europa.eu/public/AtlasService/rest` exports NUTS3 × week CSV —
human cases plus bird and equid counts, 2015–2020 — with no account or request.
Demonstrated: 802 rows in one call. The planned ECDC data request is dropped.

## [2026-10-12] discovery | ECDC stores per-week snapshot datasets
~159 WNV datasets, one per week for 2015–2020, plus `CURRENT.WNF.WEEKLY` —
an official revision-history archive for Paper 3, and a coverage gap for
2011–2014.

## [2026-10-12] decision | Scope updated for the programme email and the open route
Paper 1 SCOPE now records the modelling target (probability of ≥1 locally
acquired case), the forecast-date safety rule, and 2015–2025 delivery with the
2011–2014 gap documented.

## [2026-10-12] decision | Paper 2 starts on real data
The public Farooq & Semenza panel (2007–2024) is the immediate real-data
substrate; Paper 1's panel later upgrades the features.

## [2026-10-12] housekeeping | Repository organised and duplicate consolidated
Data tiers (`raw` versioned, `interim`/`processed` regenerable), `src/wnv/`
package with parser and passing tests, `docs/architecture.md`. The stale
prototype copy at `docs/prototype/WNV_codes/` reduced to a pointer.

## [2026-10-12] decision | Memory is qmd + LLM wiki, per project
Each project keeps an agent-maintained wiki under `notes/`, indexed by a qmd
collection (`west-nile`), with the schema in the project `AGENTS.md`. The wiki
layer was built out on this date (index, entities, concepts, sources, log).

## [2026-10-12] decision | Paper 1 scope approved by the programme lead
`papers/paper-1-data-panel/SCOPE.md` approved by the programme lead on
2026-10-12. The five decisions (geography, time, spatial unit, v1 layers,
licence/outputs) plus the modelling target (≥1 locally acquired case) and the
forecast-date safety rule are now frozen. The supervisor's counter-signature
remains pending and does not block the build. Any in-scope additions go to the
v2 wishlist rather than into v1.
