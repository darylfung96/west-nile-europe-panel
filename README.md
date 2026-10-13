# West Nile Virus in Europe — Research Programme

Building open data and machine-learning methods for West Nile virus surveillance and risk in Europe.

**Start here → [`MASTER-PLAN.md`](MASTER-PLAN.md)** — the full programme: three papers, sequence, timeline, status, and a map of every document.

---

## What this repository is

Three interlocking research papers on West Nile virus in Europe:

1. **Paper 1 — The data panel.** One harmonised, validated, openly licensed dataset covering Europe at province (NUTS3) × week resolution, 2015–2025 (2011–2014 only where verifiable) — human cases, climate, water and wetland features, land cover, population — with every gap documented. *Deliverable: a citable dataset with a DOI.*
2. **Paper 2 — Transferability.** Testing whether risk models trained in one country work in another, and whether uncertainty correctly flags the cases where they do not.
3. **Paper 3 — Nowcasting.** Correcting the reporting delay in real time: estimating how many cases already exist but have not yet reached the database. *Status: plans complete; data harvesting under way.*

The programme began from a measured fact: comparing ECDC's weekly report of 7 August 2025 with that of 27 September 2025, Napoli showed 4 confirmed cases in August and 72 in late September, and 23 of the 26 then-reporting regions were revised upward. Legal and policy decisions are made on those incomplete numbers. This programme measures, models, and corrects that.

---

## Repository layout

```
.
├── README.md                        ← you are here
├── MASTER-PLAN.md                   ← the whole programme (read this first)
├── docs/architecture.md             ← repository layout, data flow, code rules
├── notes/                           ← durable decisions (indexed by memory)
├── papers/
│   ├── paper-1-data-panel/          ← the dataset paper
│   │   └── PLAN.md
│   ├── paper-2-transferability/     ← the cross-country model paper
│   │   ├── PLAN.md
│   │   └── sandbox/                 ← synthetic prototype (NOT findings; pipeline validation only)
│   └── paper-3-nowcasting/          ← the reporting-delay paper
│       ├── PLAN.md
│       ├── SCIENTIFIC-CASE.md
│       ├── LITERATURE-REVIEW.md
│       ├── PLAIN-LANGUAGE-EXPLAINER.md
│       ├── project-summary.pdf
│       └── project-summary.html
├── data/
│   ├── README.md                    ← provenance of every data file
│   ├── raw/                         ← immutable inputs (versioned)
│   ├── interim/                     ← derived tables (regenerable; not versioned)
│   └── processed/                   ← the published panel (Zenodo; not versioned)
├── src/wnv/                         ← the Python package (parser, sources, harmonisation)
├── scripts/                         ← CLI entry points
├── tests/                           ← test suite (standard library)
├── Makefile                         ← make test / make extract / make clean
└── pyproject.toml                   ← packaging and opt-in extras
```

## Working with the code

```bash
make test       # run the test suite (standard-library unittest, no install needed)
make extract    # parse archived vintages -> data/interim/vintages_long.csv
```

Layout and data-flow rules are in [`docs/architecture.md`](docs/architecture.md);
settled decisions are in [`notes/05-standing-decisions.md`](notes/05-standing-decisions.md)
(indexed by the local memory system as the `west-nile` collection).

---

## Conventions

- **One folder per paper.** Each paper's plan is its `PLAN.md`; supporting documents sit beside it.
- **Synthetic or prototype material lives in `sandbox/` folders** and is never quoted as a result.
- **Data lives under `data/`**, documented in [`data/README.md`](data/README.md), and is never edited by hand.
- **Novelty claims** are phrased "to our knowledge, at the time of writing" and backed by date-stamped literature searches.

## Licence and citation

Licence and authorship to be finalised with the supervisor; the dataset and code are intended for release under open licences (data CC-BY-4.0, code MIT) with a Zenodo DOI at publication.
