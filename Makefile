SHELL := /bin/bash
.PHONY: check reproduce
check:
	python3 -m unittest discover -s scripts
	python3 scripts/report.py

reproduce:
	bash scripts/setup.sh
	bash scripts/cover.sh
	python3 scripts/coverage.py
	python3 scripts/probe.py
	bash scripts/build.sh
	bash scripts/measure.sh
	bash scripts/confirm.sh
	$(MAKE) check
