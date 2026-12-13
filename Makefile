.PHONY: help env test panel capture capture-archive atlas annual climate landcover vegetation farooq verify-farooq check-slice slice slice-year status clean europe-labels europe-static europe-env europe-panel europe-audit hurdle-frame hurdle-fit hurdle-score hurdle-importance hurdle-plot hurdle-figures hurdle numbers sensitivity bootstrap loco bib audit-numbers audit-bootstrap

# All runs go through the uv-managed environment (house toolchain rule).
PY := .venv/bin/python

help:
	@echo "make env             - create the uv environment and install the panel extras"
	@echo "make test            - run the test suite"
	@echo "make capture         - capture this week live report + rebuild the vintage table"
	@echo "make capture-archive - recover archived weekly reports from the Internet Archive"
	@echo "make extract         - parse archived vintages into data/interim/vintages_long.csv"
	@echo "make atlas           - extract the official 2016-2020 Atlas snapshots"
	@echo "make annual          - parse the 2021-2023 annual regional tables"
	@echo "make climate         - fetch ERA5-Land and build the Italy climate layer"
	@echo "make landcover       - CORINE land cover + elevation per NUTS3 (Earth Engine)"
	@echo "make vegetation      - MODIS NDVI per NUTS3 (Earth Engine)"
	@echo "make farooq          - import the public Farooq & Semenza panel"
	@echo "make verify-farooq   - verify that panel against our own captures"
	@echo "make check-slice     - check the slice against every column the papers need"
	@echo "make slice           - build the Italy x 2024 slice (joins every source)"
	@echo "make slice-year      - build the Italy x YEAR slice (YEAR=2022)"
	@echo "make status          - refresh the meeting page (map + sample) from the data"
	@echo "make europe-labels   - NUTS3 region master + 2016-2026 ECDC label inventory"
	@echo "make europe-static   - all-Europe water, land cover and terrain layers"
	@echo "make europe-env      - all-Europe season climate + NDVI, 2016-2026"
	@echo "make europe-panel    - join Europe labels, static and environment"
	@echo "make europe-audit    - first feature-label correlation screen"
	@echo "make hurdle-frame    - build the count-model frame (train/test/2024)"
	@echo "make hurdle-fit      - fit the hurdle negative binomial"
	@echo "make hurdle-score    - score the frozen fit, write metrics and predictions"
	@echo "make hurdle-importance - permutation and block importance"
	@echo "make hurdle-plot     - calibration and country-year figures"
	@echo "make hurdle-figures  - the four plain result figures (prediction, presence, importance)"
	@echo "make hurdle          - run the five count-model stages in order"
	@echo "make numbers         - regenerate papers/paper-1-data-panel/NUMBERS.md from the fixture"
	@echo "make sensitivity     - the 8 robustness variants -> hurdle_sensitivity.csv"
	@echo "make bootstrap       - region-clustered paired bootstrap -> hurdle_ci.csv"
	@echo "make loco            - leave-one-country-out transfer -> hurdle_loco.csv"
	@echo "make bib             - validate the bibliography ledger against the manuscript"
	@echo "make clean           - remove generated interim outputs"

env:
	uv venv --python 3.11 .venv
	uv pip install --python $(PY) -e ".[panel,models]"

frozen:
	$(PY) scripts/install_frozen.py

test: frozen
	PYTHONPATH=src $(PY) -m unittest discover -s tests -v

# Everything the paper is built from, in dependency order, ending with the Word
# file. Run this before any review: the freshness tests fail if a figure or the
# docx is older than its inputs, and that is how stale bars reached three
# separate readers.
manuscript: numbers sensitivity loco bootstrap hurdle-figures
	$(PY) scripts/build_paper1_figures.py
	$(PY) scripts/build_manuscript_figures.py
	$(PY) scripts/build_manuscript_tables.py
	$(PY) scripts/build_appendices.py
	$(PY) scripts/build_reference_list.py
	$(PY) scripts/assemble_manuscript.py
	$(PY) scripts/build_manuscript_docx.py
	@echo "manuscript rebuilt; run 'make test' to verify freshness"


verify-a-f:
	$(PY) scripts/verify_a_to_f.py

audit-numbers:
	$(PY) scripts/audit_numbers.py

audit-bootstrap:
	$(PY) scripts/audit_bootstrap.py

capture:
	$(PY) scripts/harvest_ecdc_vintages.py --mode live
	$(PY) scripts/extract_vintages.py --input data/raw/ecdc_weekly --output data/interim/vintages_long.csv

capture-archive:
	$(PY) scripts/harvest_ecdc_vintages.py --mode wayback

extract:
	$(PY) scripts/extract_vintages.py --input data/raw/ecdc_weekly --output data/interim/vintages_long.csv

atlas:
	$(PY) scripts/extract_atlas.py

annual:
	$(PY) scripts/extract_ecdc_annual.py

climate:
	$(PY) scripts/fetch_era5_land.py --year 2024
	$(PY) scripts/build_italy_climate.py --year 2024

landcover:
	$(PY) scripts/build_italy_landcover.py

vegetation:
	$(PY) scripts/build_italy_vegetation.py

farooq:
	$(PY) scripts/import_farooq_panel.py

verify-farooq:
	$(PY) scripts/verify_farooq_panel.py

check-status:
	$(PY) scripts/render_status_page.py

check-slice:
	$(PY) scripts/check_slice_schema.py

slice:
	$(PY) scripts/build_italy_slice.py

slice-year:
	@test -n "$(YEAR)" || (echo "usage: make slice-year YEAR=2022"; exit 1)
	$(PY) scripts/build_italy_slice.py --year $(YEAR)

europe-labels:
	$(PY) scripts/build_europe_labels.py

europe-static:
	$(PY) scripts/build_europe_static.py --layer all

europe-env:
	$(PY) scripts/build_europe_environment.py --years 2016-2026

panel: europe-labels europe-panel
	echo "panel rebuilt from the cached sources"

europe-panel:
	$(PY) scripts/build_europe_panel.py

europe-audit:
	$(PY) scripts/audit_europe_features.py

hurdle-frame:
	$(PY) scripts/build_model_frame.py

hurdle-fit:
	$(PY) scripts/fit_hurdle_nb.py

hurdle-score:
	$(PY) scripts/score_hurdle.py

hurdle-importance:
	$(PY) scripts/importance_hurdle.py

hurdle-plot:
	$(PY) scripts/plot_hurdle.py

hurdle-figures:
	$(PY) scripts/figures_hurdle.py

hurdle: hurdle-frame hurdle-fit hurdle-score hurdle-importance hurdle-plot hurdle-figures

numbers:
	$(PY) scripts/build_numbers_table.py

review-checklist:
	$(PY) scripts/build_review_checklist.py

f1-budget:
	$(PY) scripts/run_f1_budget.py

grid-scenario:
	$(PY) scripts/run_grid_scenario.py

rolling-origin:
	$(PY) scripts/run_rolling_origin.py

country-skill:
	$(PY) scripts/run_country_skill.py

spatial:
	$(PY) scripts/run_spatial.py

capture-curve:
	$(PY) scripts/run_capture_curve.py

distributional:
	$(PY) scripts/score_distributional.py

elasticity:
	$(PY) scripts/report_elasticity.py

review-docs: review-matrix review-checklist

review-matrix:
	$(PY) scripts/build_review_matrix.py

verify-review:
	$(PY) scripts/verify_review_items.py --write

review-check:
	$(PY) scripts/build_review_matrix.py --check

revision-checks:
	$(PY) scripts/run_revision_checks.py

doi-check:
	$(PY) scripts/check_dois.py

sensitivity:
	$(PY) scripts/run_sensitivity.py

bootstrap:
	$(PY) scripts/bootstrap_metrics.py

bootstrap-coefficients:
	$(PY) scripts/bootstrap_coefficients.py

loco:
	$(PY) scripts/run_loco.py

bib:
	$(PY) scripts/check_bibliography.py --cited papers/paper-1-data-panel/MANUSCRIPT.md

clean:
	rm -f data/interim/vintages_long.csv

release-manifest:
	$(PY) scripts/build_release_manifest.py
