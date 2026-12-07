# {{PROJECT_NAME}}: one command per verb.
#
# The verbs are the contract and are the same in every stack. Their
# implementation lives in stack.mk, which comes from the chosen stack
# (templates/scalable-service/stacks/<stack>/stack.mk in the kit).

include stack.mk

.DEFAULT_GOAL := help
.PHONY: help ai-check check

ai-check: ## Harness integrity: entrypoint budget, doc headers, links, orphans, skill frontmatter
	@python3 scripts/check_docs.py --root .

check: lint test ai-check ## Everything CI runs. Run before declaring work done.

help: ## List the verbs
	@grep -hE '^[a-zA-Z_-]+:.*## ' $(MAKEFILE_LIST) | sort | awk -F':.*## ' '{printf "  %-10s %s\n", $$1, $$2}'
