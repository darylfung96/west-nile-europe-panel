"""wnv-europe: data and models for West Nile virus in Europe.

Package layout:
    wnv.vintages   — parsing of archived ECDC weekly report snapshots
    wnv.sources.*  — one module per external data source (planned)
    wnv.harmonize  — NUTS crosswalks, zonal statistics, weekly calendar (planned)
    wnv.validate   — cross-checks against published sources (planned)

See docs/architecture.md for the full data flow.
"""

__version__ = "0.1.0"
