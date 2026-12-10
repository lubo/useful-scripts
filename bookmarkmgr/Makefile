POETRY_RUN := poetry run

.PHONY: all lint lint-pyrefly lint-ruff test

all: lint test

lint: lint-ruff lint-pyrefly

lint-pyrefly:
	$(POETRY_RUN) pyrefly check

lint-ruff:
	$(POETRY_RUN) ruff check .

test:
	$(POETRY_RUN) pytest -vv
