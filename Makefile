PYTHON = .venv/bin/python

.PHONY: install run debug clean lint lint-strict

install:
	python3 -m venv .venv
	$(PYTHON) -m pip install flake8 mypy

run:
	python3 main.py

debug:
	python3 -m pdb main.py

clean:
	rm -rf __pycache__ .mypy_cache

lint:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(PYTHON) -m flake8 .
	$(PYTHON) -m mypy . --strict
