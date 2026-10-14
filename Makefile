.PHONY: help env test extract capture capture-archive atlas climate landcover vegetation farooq verify-farooq check-slice slice status clean

# All runs go through the uv-managed environment (house toolchain rule).
PY := .venv/bin/python

help:
	@echo "make env             - create the uv environment and install the panel extras"
	@echo "make test            - run the test suite"
	@echo "make capture         - capture this week live report + rebuild the vintage table"
	@echo "make capture-archive - recover archived weekly reports from the Internet Archive"
	@echo "make extract         - parse archived vintages into data/interim/vintages_long.csv"
	@echo "make atlas           - extract the official 2016-2020 Atlas snapshots"
	@echo "make climate         - fetch ERA5-Land and build the Italy climate layer"
	@echo "make landcover       - CORINE land cover + elevation per NUTS3 (Earth Engine)"
	@echo "make vegetation      - MODIS NDVI per NUTS3 (Earth Engine)"
	@echo "make farooq          - import the public Farooq & Semenza panel"
	@echo "make verify-farooq   - verify that panel against our own captures"
	@echo "make check-slice     - check the slice against every column the papers need"
	@echo "make slice           - build the Italy x 2024 slice (joins every source)"
	@echo "make status          - refresh the meeting page (map + sample) from the data"
	@echo "make clean           - remove generated interim outputs"

env:
	uv venv --python 3.11 .venv
	uv pip install --python $(PY) -e ".[panel]"

test:
	PYTHONPATH=src $(PY) -m unittest discover -s tests -v

capture:
	$(PY) scripts/harvest_ecdc_vintages.py --mode live
	$(PY) scripts/extract_vintages.py --input data/raw/ecdc_weekly --output data/interim/vintages_long.csv

capture-archive:
	$(PY) scripts/harvest_ecdc_vintages.py --mode wayback

extract:
	$(PY) scripts/extract_vintages.py --input data/raw/ecdc_weekly --output data/interim/vintages_long.csv

atlas:
	$(PY) scripts/extract_atlas.py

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

slice:
	$(PY) scripts/check_slice_schema.py

slice:
	$(PY) scripts/build_italy_slice.py

clean:
	rm -f data/interim/vintages_long.csv
