# Python stack: implementation of the Makefile verbs.
# Tests use the stdlib (unittest); lint/format use ruff, installed into .venv by `make setup`.

PY      ?= python3
VENV    := .venv
RUFF    := $(VENV)/bin/ruff
export PYTHONPATH := src

.PHONY: setup build test lint fmt

setup: ## Create .venv and install dev tools (ruff)
	@test -d $(VENV) || $(PY) -m venv $(VENV)
	@$(VENV)/bin/pip install --quiet --upgrade pip ruff

build: ## Byte-compile sources and tests (fails on syntax errors)
	@$(PY) -m compileall -q src tests

test: ## Run all tests, offline and deterministic (includes the architecture test)
	@$(PY) -m unittest discover -s tests -t . -v

lint: ## Lint and check formatting with ruff (needs `make setup`)
	@test -x $(RUFF) || { echo "lint: $(RUFF) not found. Run 'make setup' first."; exit 1; }
	@$(RUFF) check src tests
	@$(RUFF) format --check src tests

fmt: ## Auto-format with ruff
	@test -x $(RUFF) || { echo "fmt: $(RUFF) not found. Run 'make setup' first."; exit 1; }
	@$(RUFF) check --fix src tests
	@$(RUFF) format src tests
