# Java stack: implementation of the Makefile verbs (Maven, JUnit 5, ArchUnit).

MVN ?= mvn -B -q

.PHONY: setup build test lint fmt

setup: ## Download dependencies and plugins into the local Maven cache
	@$(MVN) dependency:go-offline

build: ## Compile main and test sources (javac -Xlint:all -Werror)
	@$(MVN) test-compile

test: ## Run all tests (includes the ArchUnit architecture tests)
	@$(MVN) test

lint: build ## Strict compilation is the lint gate (add Checkstyle/Spotless here as the project grows)

fmt: ## No formatter configured yet: wire Spotless + google-java-format here
	@echo "fmt: no formatter configured for the java stack yet (see docs/STACK.md)"; exit 1
