# .NET stack: implementation of the Makefile verbs.
# One project per module: `internal` makes module internals invisible to other modules at compile time.

SLN := App.slnx

.PHONY: setup build test lint fmt

setup: ## Restore NuGet packages
	@dotnet restore $(SLN) --verbosity quiet

build: ## Build all projects (warnings are errors)
	@dotnet build $(SLN) --no-restore --nologo --verbosity quiet

test: ## Run all tests, offline once restored (includes the architecture tests)
	@dotnet test $(SLN) --no-restore --nologo --verbosity quiet

lint: ## Verify formatting and analyzer rules from .editorconfig (no changes made)
	@dotnet format $(SLN) --verify-no-changes --no-restore --verbosity quiet

fmt: ## Apply formatting and analyzer fixes
	@dotnet format $(SLN) --no-restore --verbosity quiet
