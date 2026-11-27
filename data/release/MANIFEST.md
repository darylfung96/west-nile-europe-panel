# Release manifest

Written 2026-11-27 by `scripts/build_release_manifest.py`.

Five files carry the data the manuscript was built from, and the digest beside
each one is what `shasum -a 256` returns for it today. A match says the file is
this version and says nothing about whether the analysis behind it is right,
which is what the tests in `tests/` are for.

| File | Bytes | SHA-256 | What it holds |
|---|---:|---|---|
| codebook.md | 4,792 | `a0c3a0c1683e11ecc9f34aebb994867df8d1ab8b27442440e8eab0157ec205cb` | human-readable description of every panel column |
| model_frame.csv | 2,128,038 | `08d3b94e9fed4fa76686af201c8e27cddcff1da58a479bd9758d0b0c333d1cd0` | the 6,111 rows the models see, with features and split labels |
| panel_2016_2026.parquet | 1,339,848 | `2bd6dbc406cf811396413656fbd7bad3c616f29b58364ca37854bfb39f2e02f9` | 1,514 NUTS3 regions by season, 2016-2026, with one count_status per region-season |
| panel_schema.json | 13,396 | `b5c89a18d7630b8a5109a579015c039de68c037a341cff8e546fbb590394edf2` | column meanings and the six count_status values |
| regions.csv | 85,548 | `8d9f8b83de7a8252ea55548f29f8154933702849f69d984d44a9e0264e35acd7` | region identifiers, names, countries and centroids |

`data/raw/` is not in this release because it holds third-party downloads whose
own terms govern redistribution; `data/raw/*/MANIFEST.md` records the source,
the retrieval date and the licence for each.
