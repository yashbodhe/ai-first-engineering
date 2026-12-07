# TypeScript stack: implementation of the Makefile verbs.
# Runs .ts directly on Node >= 22.18 (native type stripping); tests use node:test.
# Type-checking uses tsc, installed by `make setup`.

NODE ?= node
TSC  := node_modules/.bin/tsc
TEST_GLOBS := "src/**/*.test.ts" "tests/**/*.test.ts"

.PHONY: setup build test lint fmt

setup: ## Install dev dependencies (typescript)
	@npm install --no-audit --no-fund --silent

build: ## Type-check the project (no emit; Node runs .ts directly)
	@test -x $(TSC) || { echo "build: $(TSC) not found. Run 'make setup' first."; exit 1; }
	@$(TSC) --noEmit

test: ## Run all tests, offline and deterministic (includes the architecture test)
	@$(NODE) --test $(TEST_GLOBS)

lint: build ## Strict type-check is the lint gate (add eslint/biome here as the project grows)

fmt: ## No formatter configured yet: wire prettier or biome here
	@echo "fmt: no formatter configured for the typescript stack yet (see docs/STACK.md)"; exit 1
