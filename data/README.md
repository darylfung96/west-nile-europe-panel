# Data directory

Everything here is **real, public, published data** — no synthetic material (synthetic prototypes live in `papers/paper-2-transferability/sandbox/`).

## `vintages/` — archived ECDC weekly report snapshots

These are dated snapshots ("vintages") of the European Centre for Disease Prevention and Control's weekly West Nile virus report. Each vintage lists, for every affected small administrative region (NUTS3/GAUL), the cumulative confirmed and probable human cases reported so far that season. Comparing successive vintages measures how much the official picture is revised upward after the fact — the core evidence for Paper 3 (nowcasting), and the source of the "as reported at the time" labels used by Paper 2 (transferability).

| File | What it is | As-of date |
|---|---|---|
| `vintage_2025-08-07.html` | Archived copy of the ECDC weekly report application `wnv-weekly.ecdc.europa.eu`, retrieved via the Internet Archive Wayback Machine | 7 August 2025 |
| `vintage_2025-08-07.plain.html` | Plain-text rendering of the above (easier parsing / diffing) | 7 August 2025 |
| `vintage_2025-09-27.html` | Archived copy, same source | 27 September 2025 |
| `vintage_comparison.json` | Derived comparison of the two vintages at region level: NUTS/GAUL code, region name, country, count on 7 Aug, count on 27 Sep, increase | — |

**Provenance.** The `.html` files are Wayback Machine captures of ECDC's public weekly report app. The source data are ECDC surveillance figures, published openly; attribution to ECDC is required under their reuse policy. The Wayback capture URLs are recorded in the project session log and can be recovered from the Internet Archive by searching for the source URL and timestamp.

**What the comparison shows (30 September 2026 analysis):**
- 26 regions reporting on 7 August 2025; 128 by 27 September 2025.
- 23 of the 26 shared regions were revised upward.
- Examples: Napoli 4 → 72 confirmed cases; Caserta 12 → 39; Milano 0/1 → 23; Larisa 5 → 42; Latina 43 → 207.

**Planned work (Paper 1, Phase 0–2).**
- A harvester script will pull every available Wayback snapshot for the 2024, 2025 and 2026 seasons (and any earlier recoverable seasons), parse the embedded region-level data, and write a tidy table of `region × as-of date × counts`.
- Weekly self-archiving of the live application will begin immediately, so every future season is captured completely.
- The same approach applies to the monthly application `wnv-monthly.ecdc.europa.eu`, which additionally carries animal-outbreak context.

## Rules for this directory

1. **Never edit these files by hand.** New harvests are added as new dated files; corrections are made by re-running the harvester.
2. **Every file must be traceable** to a source URL and a retrieval date — recorded here and in the pipeline's provenance table.
3. Synthetic or generated data never goes here; see `papers/paper-2-transferability/sandbox/`.
