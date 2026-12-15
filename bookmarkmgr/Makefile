POETRY_RUN := poetry run

.PHONY: all format lint lint-pyrefly lint-ruff test

all: format lint test

format:
	$(POETRY_RUN) ruff check --fix --unsafe-fixes
	$(POETRY_RUN) ruff format

lint: lint-ruff lint-pyrefly

lint-pyrefly:
	$(POETRY_RUN) pyrefly check

lint-ruff:
	$(POETRY_RUN) ruff check .

test:
	$(POETRY_RUN) pytest -vv
