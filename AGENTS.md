# AGENTS.md

Entrypoint for agents working **on the AI-First Engineering Kit itself**. The kit follows
its own principles: this file is the router, and `make check` is the gate.

## What this is

A kit that makes codebases AI-first, in two ways:

- **A. Refactor existing repos** with the `ai-first-refactor` skill (`skills/`), backed by a
  readiness audit (`scripts/ai_readiness.py`) and a harness integrity check
  (`scripts/check_docs.py`).
- **B. Start new repos** from a language-agnostic template (`templates/scalable-service/`) with
  per-language stack overlays (`templates/scalable-service/stacks/<lang>/`).

## Commands

| Verb | Command |
|---|---|
| Everything | `make check` (`STRICT=1` in CI: skipped stacks fail) |
| Kit docs integrity | `make ai-check` |
| Script unit tests | `make test-scripts` |
| Generate and test every stack | `make verify-templates` (`-full` adds lint) |
| Before/after parity | `make parity` |

## Task router

| Task | Read first |
|---|---|
| Understand the philosophy | [principles/ai-first-engineering.md](principles/ai-first-engineering.md) |
| Module shape, boundaries, seams | [principles/architecture-guidelines.md](principles/architecture-guidelines.md) |
| Growing the harness with the codebase | [principles/scaling-guidelines.md](principles/scaling-guidelines.md) |
| Using the kit (paths A and B) | [docs/getting-started.md](docs/getting-started.md) |
| Phases of a legacy migration | [docs/migration-guide.md](docs/migration-guide.md) |
| Changing the refactor skill | [skills/ai-first-refactor/SKILL.md](skills/ai-first-refactor/SKILL.md) |
| Adding or changing a language stack | [templates/scalable-service/stacks/README.md](templates/scalable-service/stacks/README.md) |
| The worked before/after example | [examples/README.md](examples/README.md) |
| Contributing | [CONTRIBUTING.md](CONTRIBUTING.md) |

## Hot-path facts (non-negotiable)

1. **The template core stays language-agnostic.** Anything language-specific goes in a stack
   overlay. `make verify-templates` must pass for every stack.
2. **Generated projects must pass `make setup test ai-check` straight after generation.**
3. **Scripts are stdlib-only Python 3.11+.** No third-party imports; they run in any repo.
4. **Scripts never modify the repo they analyze.** `ai_readiness.py` and `check_docs.py` are
   read-only.
5. **Every check fails on zero inputs.** A check that scanned nothing has not passed.
6. **The parity test must stay non-vacuous.** `test_the_parity_test_can_fail` guards it.
7. **The kit stays generic.** No company names, internal hostnames, or proprietary domain
   details in any file.
8. **Skill scripts are symlinks** into `scripts/`; `install_skill.sh` dereferences them. Edit
   `scripts/`, never the links.

## Working agreements

- Stay in scope; new logic ships with tests (`tests/`); run `make check` before you finish.
- A principle that matters gets a check, not just prose.
