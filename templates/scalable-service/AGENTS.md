# AGENTS.md

Entrypoint for any AI agent (and any human) working in **{{PROJECT_NAME}}**. It tells you what this
is, how to run it, where to read next, and the facts you must never violate. Everything else lives
in routed docs. Read those on demand, not up front.

## What this is

<!-- One paragraph: what the system does, who uses it, and what "correct" means for it. -->
{{PROJECT_NAME}} is a modular service built from the AI-first template. Stack: **{{STACK}}**
(stack specifics: [docs/STACK.md](docs/STACK.md)).

## Commands (the only ones you need)

| Verb | Command | Notes |
|---|---|---|
| Install deps | `make setup` | idempotent |
| Build | `make build` | |
| Test | `make test` | offline, no secrets, deterministic |
| Lint / format | `make lint` / `make fmt` | |
| Harness check | `make ai-check` | docs, links, router coverage, skill frontmatter |
| Everything CI runs | `make check` | run before declaring work done |

Never invent a command. If a verb is missing, add it to the `Makefile` instead of running ad-hoc
tooling.

## Task router

| Task | Read first |
|---|---|
| Understand the architecture, module boundaries, dependency rule | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| A term means something unexpected | [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| Writing or changing code | [docs/CODING_STANDARDS.md](docs/CODING_STANDARDS.md) + [docs/STACK.md](docs/STACK.md) |
| Writing or changing tests | [docs/TEST_STRATEGY.md](docs/TEST_STRATEGY.md) |
| Adding a new module | [docs/ARCHITECTURE.md § Adding a module](docs/ARCHITECTURE.md#adding-a-module) |
| Why is it built this way? | [docs/decisions/](docs/decisions/README.md) |
| How much planning / verification a task needs | [docs/harness/operating-model.md](docs/harness/operating-model.md) |
| Deciding whether a task is done | [docs/harness/completion-gate.md](docs/harness/completion-gate.md) |
| Full doc index | [docs/index.md](docs/index.md) |

**Read progressively:** open a routed doc, read its *When to read / When to stop* header and the
nearest summary, then stop unless the task needs more.

## Hot-path facts (non-negotiable)

<!-- Keep this list short. Each fact: the rule, one line of why, a link, and ideally a check
     that enforces it. Replace the examples with your project's real footguns. -->

1. **Modules talk only through public APIs.** Never import another module's internals. Enforced
   by the architecture test (`make test`). See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
2. **Domain code is pure.** No I/O, clock, randomness or env reads inside `domain/`. Inject them.
3. **Money never uses binary floating point.** Use a decimal type or integer minor units at every
   layer.
4. **Behavior changes and refactors never share a commit.** Refactors are behavior-neutral and
   proven by tests.
5. **Never hand-edit generated code.** Regenerate from the contract.
6. **No secrets in the repo.** Only placeholders; real values come from the environment or a
   secret store.

## Source-of-truth precedence

When sources disagree: **code/config → generated references → `docs/` → tool adapters
(`CLAUDE.md`, `.claude/`) → historical notes.** If you can't resolve a conflict with that order,
surface it to the user. Don't pick silently.

## Working agreements

- **Stay in scope.** No drive-by refactors. Note follow-ups instead of doing them.
- **Match existing patterns.** The reference module is `{{REFERENCE_MODULE}}`; copy its shape.
- **New logic ships with tests in the same change.**
- **Size the task first** (`fast` / `structured` / `orchestrated`). See the operating model.
- **Risky work gets an independent verifier.** Use the `verifier` agent via `/verify-change`.
- **Run `make check` before saying you're done**, and report exactly what ran.
- **Corrected twice for the same thing?** Run `/teach-harness` so the repo learns it.
