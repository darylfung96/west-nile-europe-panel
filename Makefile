.PHONY: help test extract clean

help:
	@echo "make test     - run the test suite (standard-library unittest)"
	@echo "make extract  - parse archived vintages into data/interim/vintages_long.csv"
	@echo "make clean    - remove generated interim outputs"

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

extract:
	python3 scripts/extract_vintages.py --input data/raw/ecdc_weekly --output data/interim/vintages_long.csv

clean:
	rm -f data/interim/vintages_long.csv
