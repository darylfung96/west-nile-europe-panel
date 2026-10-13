.PHONY: help env test extract capture capture-archive clean

# All runs go through the uv-managed environment (house toolchain rule).
PY := .venv/bin/python

help:
	@echo "make env             - create the uv environment and install the panel extras"
	@echo "make test            - run the test suite"
	@echo "make capture         - capture this week live report + rebuild the vintage table"
	@echo "make capture-archive - recover archived weekly reports from the Internet Archive"
	@echo "make extract         - parse archived vintages into data/interim/vintages_long.csv"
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

clean:
	rm -f data/interim/vintages_long.csv
