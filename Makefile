# PYTHON ?= python3
# VENV ?= .venv
# PIP = $(VENV)/bin/pip
# FLASK_APP = run.py

# .PHONY: help venv install run migrate test

# help:
# \t@echo "Common commands:"
# \t@echo "  make venv     - create virtualenv"
# \t@echo "  make install  - install dependencies"
# \t@echo "  make migrate  - create DB tables"
# \t@echo "  make run      - run API locally"
# \t@echo "  make test     - run unit tests"

# venv:
# \t$(PYTHON) -m venv $(VENV)

# install: venv
# \t$(PIP) install -r requirements.txt
# \t$(PIP) install pytest

# migrate:
# \t$(VENV)/bin/python -m migrations.create_tables

# run:
# \tFLASK_ENV=development $(VENV)/bin/python run.py

# test:
# \t$(VENV)/bin/pytest

PYTHON ?= python3
VENV ?= .venv
PIP = $(VENV)/bin/pip

.PHONY: venv install migrate run test

venv:
	$(PYTHON) -m venv $(VENV)

install: venv
	$(PIP) install -r requirements.txt

migrate:
	@echo "DB Migration in progress..."
	$(VENV)/bin/python migrations/create_tables.py

run:
	@echo "Starting App..."
	FLASK_ENV=development $(VENV)/bin/python run.py

# test:
# 	$(VENV)/bin/pytest

test:
	@echo "Running tests..."
	PYTHONPATH=. $(VENV)/bin/pytest