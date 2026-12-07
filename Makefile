# AI-First Engineering Kit: verifies itself with its own rules.

PY      ?= python3
STACKS  := python typescript dotnet java

.DEFAULT_GOAL := help
.PHONY: help ai-check test-scripts verify-templates verify-templates-full parity example-after audit check

ai-check: ## Kit docs: entrypoint budget, headers, links, orphans, skill frontmatter
	@$(PY) scripts/check_docs.py --root . --docs docs --docs principles --skills skills

test-scripts: ## Unit tests for check_docs.py and ai_readiness.py
	@$(PY) -m unittest discover -s tests -t . -v

verify-templates: ## Generate a project per stack; run setup + test + ai-check in each
	@scripts/verify_stacks.sh "setup test ai-check" $(STACKS)

verify-templates-full: ## Same, plus lint (full make check) in each generated project
	@scripts/verify_stacks.sh "setup check" $(STACKS)

parity: ## Before/after example: identical behavior
	@$(PY) -m unittest examples/parity_test.py -v

example-after: ## The refactored example passes its own checks
	@$(MAKE) -s -C examples/after test ai-check

audit: ## Readiness scores for the before/after examples
	@$(PY) scripts/ai_readiness.py examples/before | sed -n '1,3p'
	@$(PY) scripts/ai_readiness.py examples/after | sed -n '1,3p'

check: ai-check test-scripts verify-templates parity example-after ## Everything (dev tools download on first run; STRICT=1 fails on skipped stacks)

help: ## List targets
	@grep -hE '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-22s %s\n", $$1, $$2}'
