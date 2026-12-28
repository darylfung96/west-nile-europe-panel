# Release manifest

Written 2026-12-28 by `scripts/build_release_manifest.py`.

Five files carry the data the manuscript was built from, and the digest beside
each one is what `shasum -a 256` returns for it today. A match says the file is
this version and says nothing about whether the analysis behind it is right,
which is what the tests in `tests/` are for.

| File | Bytes | SHA-256 | What it holds |
|---|---:|---|---|
| codebook.md | 5,253 | `cd843e1aabe3e46ad1825579a3f2526bed571122dc5ec5c4762862d03ca0ef93` | human-readable description of every panel column |
| model_frame.csv | 2,128,038 | `08d3b94e9fed4fa76686af201c8e27cddcff1da58a479bd9758d0b0c333d1cd0` | the 6,111 rows the models see, with features and split labels |
| panel_2016_2026.parquet | 1,341,748 | `86c001075d53cb4d79a86868d4873df2cf5ddd00fbb702663d02ba5f2e1dda9e` | 1,514 NUTS3 regions by season, 2016-2026, with one count_status per region-season |
| panel_schema.json | 14,369 | `bc0e89f3b967912ba9f2c306d5005554455f1d586c1316f460e8044db0e2e204` | column meanings and the six count_status values |
| regions.csv | 85,548 | `8d9f8b83de7a8252ea55548f29f8154933702849f69d984d44a9e0264e35acd7` | region identifiers, names, countries and centroids |

`data/raw/` is not in this release because it holds third-party downloads whose
own terms govern redistribution; `data/raw/*/MANIFEST.md` records the source,
the retrieval date and the licence for each.
