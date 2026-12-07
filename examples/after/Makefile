PY ?= python3
export PYTHONPATH := src

.PHONY: test parity ai-check check

test: ## Unit + architecture tests
	@$(PY) -m unittest discover -s tests -t . -v

parity: ## Legacy parity: before/ and after/ give identical responses and files
	@cd .. && $(PY) -m unittest parity_test -v

ai-check: ## Harness integrity (uses the kit's checker)
	@$(PY) ../../scripts/check_docs.py --root .

check: test parity ai-check ## Everything
