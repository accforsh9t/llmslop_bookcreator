VENV?=.venv
PYTHON?=$(VENV)/bin/python
PIP?=$(VENV)/bin/pip

.PHONY: venv install lint test schemas pipeline-mock

venv:
	python3 -m venv $(VENV)

install: venv
	$(PIP) install -r requirements.txt

lint:
	$(VENV)/bin/ruff check .

test:
	$(PYTHON) -m pytest -q --maxfail=1 --disable-warnings --capture=tee-sys

schemas:
	$(PYTHON) scripts/validate_schemas.py

pipeline-mock:
	$(PYTHON) scripts/run_pipeline_mock.py
