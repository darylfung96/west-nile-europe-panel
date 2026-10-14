# Feasibility note — the WNV data panel (Paper 1)

**DRAFT for the programme lead and supervisor, 2026-10-14.** Answers the opening
request in the programme email: find the data, compile it into one panel, and say
whether it holds. Detail lives in the wiki — sources in `notes/21`–`23`, method
and checks in `notes/42` — and the frozen scope in `SCOPE.md`.

**A one-page version for meetings:** `status.html` in this folder — the coverage
figure, the source table and every column with a plain-language meaning, sized for
a short review and printable. Its numbers live in a single block at the top of the
file, so it updates in one place.

## Short answer

The data exists, all of it is open, and it compiles. Every layer joins on one key
(a NUTS3 region) with **zero unmatched rows** across a fully worked country: Italy
× 2024 is a complete vertical slice of **107 regions × 38 columns** — human cases,
climate, water, land cover and terrain, vegetation, population with age structure.
The same columns are what the modelling papers consume, and a check mapping them
against the synthetic prototype found no missing feature.

What remains is **scale, not discovery**: the same build now runs country by
country, and the column set is proven.

| | |
|---|---|
| Gate built and verified | Italy × 2024 — 107 NUTS3 regions × 38 columns, 0 unmatched keys |
| Layers | human cases; climate (season **and** ISO week); water; land cover + terrain; vegetation; population + age structure |
| Prototype compatibility | every feature of the synthetic panel has a real column; two prototype placeholders replaced by richer ones |
| Licence position | our output **CC-BY-4.0**; every input open — two verified, the rest to be recorded |
| Coverage | outcomes 2016–2020 and 2024–2026; environment 1984–2026 as far as needed |
| Gaps, named | **2021–2023 has no captured source yet and sits inside the delivery window** (route identified, below); no official regional data 2011–2014; 2024 carries no case counts |
| Decisions needed | counter-signature on scope; counted outcomes; three water columns; publication as a data descriptor |

## 1. Coverage, by source and by year

| Source | What it gives | Years | State |
|---|---|---|---|
| ECDC weekly report app (live capture + archives) | NUTS3 × week affected regions; counts from 2025 | 2021–2026 | Captured; parser handles every layout |
| ECDC Atlas open API | NUTS3 × week confirmed cases, plus bird/equid outbreaks | 2016 (from W41) – 2020 | Harvested: 117 snapshots, 863k rows; its 2015 datasets are empty shells (checked 2026-10-14) |
| ECDC Atlas "all seasons" memory | categorical seasons, reaching back to 2011 | 2011–2020 | Harvested; the only source touching 2011–2014 |
| ECDC regional tables (annual reports + dashboard downloads) | NUTS3 cases by season | 2011–2026 | **Not yet captured** — the identified route for 2021–2023, and the source the published panel used for 2021–2024 |
| Farooq & Semenza panel (published, MIT) | region-year first-invasion history, 1,084 regions | 2007–2024 | Imported and verified (26 checks) |
| ERA5-Land (Copernicus) | temperature, humidity, wind, rainfall at any grain | 1950–present | 2024 built (season + weekly); by year thereafter |
| JRC Global Surface Water | permanent/temporary water behaviour, summer occurrence | 1984–2021 | Climatology built (forecast-safe) |
| CORINE land cover | agriculture, irrigated, rice, wetland, water, urban, forest | 2018 snapshot | Built; structural, reusable every year |
| SRTM, MODIS NDVI, Eurostat population | terrain, vegetation, population and age structure | static / 2000– / annual | Built |

**Two gaps, stated plainly.** The first is 2011–2014: no official regional dataset
exists, the Atlas carries only a categorical memory of those seasons, and the
published panel starts in 2007 but records invasion years rather than counts.

The second is **2021–2023**, and it matters more because it falls inside the
window the panel is meant to deliver. The Atlas stops at 2020, our app captures
start in 2024, and the archive search found no earlier app snapshots — so for those
three seasons we currently hold neither outcomes nor counts. The route is known,
though: ECDC's own regional tables, which the published Farooq & Semenza panel
used for exactly those years, and which exist back to 2011. Capturing them is the
next data task, and until it is done the panel should not be described as covering
2015–2025. The same tables may also settle two smaller questions: whether counts
exist for 2024 at region level (our captures carry none), and whether the
week-by-week build-up exists for 2021 onwards — the one resolution that a yearly
table may not provide.

## 2. What the panel carries, and what it deliberately does not

The 38 columns group into: region identity and geometry (5); population, density
and elderly share (3); water behaviour (7); land cover and terrain (9); climate in
two windows (9); vegetation (2); and the outcome with its reporting date (3). The
climate split matters: `spring_*` is knowable before a season starts and is safe
for pre-season forecasting, while `jjas_*` describes the season itself and is
reserved for the nowcasting paper or for a following year's forecast.

Absent on purpose, each with a reason:

- **Case counts for 2024.** No source carries them — the vintages list affected
  regions only. The 2024 outcome is the paper's primary one: a region had a case,
  or it did not.
- **Counted outcomes for 2021–2024.** The app's counts begin in 2025, the public
  panel holds counts only in invasion years. The remaining route is ECDC's own
  region-level tables; this is a decision, not a blocker, because the primary
  outcome is binary.
- **Deaths or severity.** No fatality measure exists anywhere in the Atlas WNF
  catalogue; severity would need a different source.
- **Surveillance intensity.** Dropped by decision (2026-10-09): it measures
  reporting, not risk.
- **Animal and vector layers, genomics.** Deferred to the dataset's v2.

Three water questions remain open and are recorded for decision: the direct
temporary-versus-permanent water fractions (a product the scope named, proxied so
far by GSW seasonality), terrain and distance-based wetness, and whether the
proxy substitution stands as the v1 column set.

## 3. Licensing

Our dataset is **CC-BY-4.0**. Every input is open: the published panel is MIT,
ERA5-Land sits under the Copernicus licence (accepted during account setup), and
Eurostat is CC-BY-4.0. The terms for the ECDC aggregate tables and for the
CORINE / GSW / MODIS / SRTM / GISCO inputs still need recording in the data
README before release — a paperwork task, not a permission risk, and it is on the
list.

## 4. What this de-risks, and what we are asking for

The email's first question was whether the data can be assembled at all. It can:
the join key holds across a country, the column set is complete for the modelling
papers, the outcome is available in the form the papers need, and nothing in the
pipeline depends on a restricted source. The main technical risk left is
generalising the build from one country to thirty-odd — a scaling exercise, tested
next on a second country with different regional codes.

**Asks.** A counter-signature on the frozen scope; a decision on the counted
outcomes for 2021–2024; a view on the three water columns; and sign-off for
publishing the panel as its own data descriptor, which makes the forecasting
papers' inputs citable and costs no modelling time.

## 5. Next steps

1. Capture ECDC's regional tables for 2021–2023 (the hole above) — the one task
   that changes what the panel can claim.
2. Second-country slice — the generalisation test.
3. Scale the build to the European region set; publish the panel with its
   codebook, data dictionary and the documented gaps.
4. Resolve the water decisions above; counts for 2024 stay absent from every
   source and the binary outcome carries that season.
5. Hand the panel to the modelling work (paper 2), which already runs on the
   published panel in the meantime.
