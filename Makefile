.PHONY: help test extract capture capture-archive clean

help:
	@echo "make test            - run the test suite (standard-library unittest)"
	@echo "make capture         - capture this week live report + rebuild the vintage table"
	@echo "make capture-archive - recover archived weekly reports from the Internet Archive"
	@echo "make extract         - parse archived vintages into data/interim/vintages_long.csv"
	@echo "make clean           - remove generated interim outputs"

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

capture:
	python3 scripts/harvest_ecdc_vintages.py --mode live
	python3 scripts/extract_vintages.py --input data/raw/ecdc_weekly --output data/interim/vintages_long.csv

capture-archive:
	python3 scripts/harvest_ecdc_vintages.py --mode wayback

extract:
	python3 scripts/extract_vintages.py --input data/raw/ecdc_weekly --output data/interim/vintages_long.csv

clean:
	rm -f data/interim/vintages_long.csv
