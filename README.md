# AI-First Engineering Kit

**Turn any codebase into one that AI agents can understand, modify, test, and scale safely.**

Coding agents start every session with no memory. They find their way by listing directories,
read whole files, copy whatever patterns they see most, and call a task done when whichever tests
they ran were green. Most codebases were never designed for a reader like that, and the larger
the codebase, the worse agents do in it.

An **AI-first** codebase is built for that reader:

- **The repo carries the context.** Domain terms, deliberate oddities, and known footguns are
  written down where agents look.
- **The structure explains itself.** Modules have a public API, a pure domain, and adapters at the
  edges.
- **Rules are checks, not prose.** If breaking a rule causes damage, a test, hook, or CI job
  enforces it.
- **"Done" needs proof.** Tests that actually ran, a scoped diff, and an independent verifier for
  risky work.

This kit helps you get there from either direction:

| | **A. Refactor an existing project** | **B. Start a new project** |
|---|---|---|
| **What** | the `ai-first-refactor` skill: analyze → plan → apply one step at a time → validate | the `scalable-service` template: a language-agnostic core plus a language stack |
| **Safety** | refactor steps must be behavior-neutral and proven by tests; behavior changes are split out for separate approval | `make setup && make check` passes on the first commit |
| **Start** | `scripts/install_skill.sh <repo>`, then `/ai-first-refactor` | `scripts/new_project.sh <dir> --stack <python\|typescript\|dotnet\|java>` |

Both paths aim at the same target shape, so a refactored legacy repo and a brand-new one look
the same to an agent.

**Who it's for:** engineers and tech leads who want coding agents (Claude Code, Codex, Cursor,
Copilot, ...) to do real work in their codebase safely, whether that codebase is a 10-year-old
monolith or a service that doesn't exist yet.

**Contents:** [What's inside](#whats-inside) · [Prerequisites](#prerequisites) ·
[Quick start](#quick-start) · [Proof it works](#proof-it-works) · [How it works](#how-it-works) ·
[Using other agents](#using-other-agents) · [Layout](#repository-layout) ·
[Status](#status-and-limitations)

---

## What's inside

The kit is mostly guidance. The code exists to make that guidance measurable, runnable, and
proven.

| Part | What it is | Who uses it | Code? |
|---|---|---|---|
| [**Guides**](principles/ai-first-engineering.md) | principles, architecture and scaling guidelines, migration guide | people | no |
| [**Skill**](skills/ai-first-refactor/SKILL.md) | `ai-first-refactor`: the step-by-step procedure an agent follows to refactor a repo | agents | no (Markdown) |
| [**Tools**](scripts/) | readiness audit, docs integrity check, project generator, skill installer | the skill, CI, you | yes, stdlib Python + bash |
| [**Starters**](templates/scalable-service/) | a language-agnostic project core plus Python / TypeScript / .NET / Java overlays | new projects | yes, small sample modules |
| [**Proof**](examples/README.md) | a legacy service refactored with the skill's method, plus a parity test | skeptics | yes |

Why the code is there:

- **Tools give the skill evidence instead of opinions.** "Analyze this repo" becomes a repeatable
  score, and "the docs are fine" becomes a check that fails on a broken link or an orphan doc.
  Agents skip rules that exist only in prose; they don't skip a red check.
- **Starters have to run.** A template that's only docs is a description. The starters give
  you working module boundaries, the test that enforces them, and a green `make check` from the
  first commit.
- **The kit tests itself.** Every generated project is built and tested by the kit's own
  `make check`, so the starters don't silently rot.

**Only want the ideas?** Read [the principles](principles/ai-first-engineering.md) and
[the migration guide](docs/migration-guide.md). They stand on their own; nothing needs to be
installed or run.

---

## Prerequisites

Clone or copy this repository; every command below runs from its root. You need:

- `bash`, `make`, `git`
- Python 3.11+ (the scripts use only the standard library)
- For the stack you generate: Node 22.18+ (TypeScript), .NET 10 SDK, or JDK 21 + Maven (Java)
- For path A: Claude Code, or any agent that can follow a Markdown procedure (see
  [Using other agents](#using-other-agents))

## Quick start

### 1. Measure any repo (read-only, ~seconds)

```sh
python3 scripts/ai_readiness.py /path/to/repo
```

```text
**Score: 17/100 (L0 AI-opaque)**
1 source files, 0 test files, 1 markdown files

| Dimension                      | Points  |
|--------------------------------|---------|
| Agent entrypoint               | 0 / 15  |
| Navigation & domain knowledge  | 0 / 15  |
| One-command workflows          | 0 / 15  |
| Test safety net                | 0 / 20  |
| Modularity & file size         | 15 / 15 |
| Guardrails                     | 2 / 10  |
| Decisions & scoped rules       | 0 / 10  |

## Suggested next actions
1. Add a thin AGENTS.md: what this is, how to build/test, task router, hot-path facts
2. Add docs/index.md listing every doc with one line on when to read it
...
```

Add `--json` to get machine-readable output. The score is a heuristic that points at where
agents will struggle first; treat it as a starting point for discussion, not a grade.

| Level | Score | What agents can do |
|---|---|---|
| L0 AI-opaque | < 30 | local edits, heavily steered; every change is a gamble |
| L1 AI-tolerant | 30–49 | small changes when a human supplies the context |
| L2 AI-assisted | 50–69 | routine tasks; humans carry the context |
| L3 AI-guided | 70–84 | most tasks; the repo carries the context |
| L4 AI-native | 85+ | multi-step work end to end, independently verified |

### 2A. Refactor an existing repo

```sh
scripts/install_skill.sh /path/to/repo     # writes only .claude/skills/ai-first-refactor/
```

Then, in Claude Code inside that repo:

```text
/ai-first-refactor            # analyze + plan, then STOPS for your approval
/ai-first-refactor apply      # execute the next approved step
/ai-first-refactor status     # where the migration stands
```

The skill works through phases ordered from least to most risky. Each phase creates the safety
net the next one needs:

| Phase | | Touches runtime code? |
|---|---|---|
| 0 | **Harness layer**: `AGENTS.md` router, glossary, hot-path facts, ADRs, permission deny-list | no |
| 1 | **One-command workflows**: `make setup/build/test/lint/check` wrapping existing tools | build files only |
| 2 | **Safety net**: offline green test suite, characterization and parity tests on hotspots | tests only |
| 3 | **Boundaries**: extract modules with the strangler pattern, inject dependencies | yes, behavior-neutral |
| 4 | **Enforcement**: architecture tests, path-scoped rules, hooks for footguns | tests / CI |
| 5 | **Scale** (optional): nested routers, skills catalog, verifier agent, run-state | no |

Phase 0 alone usually moves a repo up a full level. Each step becomes one reviewable PR and
must pass six gates before it counts as done: tests unchanged, docs check, score delta, scope,
an independent verifier (for riskier steps), and a set of completion questions. Evidence goes into
`ai-first/LOG.md` in the target repo, so work can resume in a later session.

The skill's hard rules: **a refactor never changes behavior** (bugs it finds are pinned and
recorded, never "fixed" in passing), **no surgery without tests**, and **nothing runs from an
unapproved plan**.

### 2B. Start a new project

```sh
scripts/new_project.sh ~/code/my-service --stack typescript --name "My Service" --git
cd ~/code/my-service
make setup && make check
```

Available stacks:

| `--stack` | Runtime | Tests | How module boundaries are enforced |
|---|---|---|---|
| `python` | Python 3.11+ | unittest | AST import test |
| `typescript` | Node 22.18+ | node:test | import-scan test |
| `dotnet` | .NET 10 SDK | xUnit | `internal` per module project (compiler) + reflection tests |
| `java` | JDK 21 + Maven | JUnit 5 | ArchUnit |

What you get:

```text
my-service/
├── AGENTS.md              entrypoint: commands, task router, hot-path facts (≤ 200 lines, checked)
├── CLAUDE.md              imports AGENTS.md; never a second copy
├── Makefile + stack.mk    setup · build · test · lint · fmt · ai-check · check
├── docs/                  architecture, glossary, coding standards, test strategy, stack notes
│   ├── decisions/         ADRs
│   └── harness/           operating model (fast/structured/orchestrated) + completion gate
├── ai-runs/               run-state files for multi-session agent work
├── .claude/
│   ├── settings.json      allow-list for safe verbs; deny-list for destructive cmds and secrets;
│   │                      a Stop hook that blocks a turn that broke the docs
│   ├── agents/verifier.md read-only, independent verifier
│   ├── skills/            verify-change, teach-harness, _template
│   └── rules/             path-scoped language conventions
├── scripts/               check_docs.py + hooks
└── src/ + tests/          two sample modules, a composition root, and an architecture test
                           that fails on cross-module internal imports or side effects in domain/
```

The core is **language-agnostic**. Each language lives in its own overlay under
[`templates/scalable-service/stacks/`](templates/scalable-service/stacks/README.md), which also
documents the contract for adding Go, Rust, Kotlin, or any other language.

## Proof it works

[`examples/`](examples/README.md) contains a legacy single-file service and its AI-first
refactor:

| | before | after |
|---|---|---|
| Readiness score | 17 / 100 (L0) | 86 / 100 (L4) |
| Tests | none | unit + architecture + parity |
| Behavior | | **identical**: 3,200 generated requests and 13 pinned edge cases give the same responses and the same saved files |

The example also shows what a refactor deliberately leaves alone. Float money and odd validation
quirks are pinned, documented as an ADR and as known quirks, and left for separate, approved
changes. The parity test includes a guard that changes one pricing rule and asserts the test
fails, which proves the test can fail.

## How it works

Seventeen principles, distilled into [principles/ai-first-engineering.md](principles/ai-first-engineering.md).
These are the load-bearing ones:

| Principle | Mechanism in the kit |
|---|---|
| Thin entrypoint, routed depth | `AGENTS.md` as a router, with a line budget enforced by `check_docs.py` |
| Progressive disclosure | every doc opens with *When to read / When to stop*; enforced |
| No orphan knowledge | every doc must be reachable from a router; enforced |
| Rules become checks | architecture test, Stop hook, `make check` in CI |
| A check that scanned nothing hasn't passed | every check in the kit fails on zero inputs |
| Size the work, then plan to that size | `fast` / `structured` / `orchestrated` operating model |
| The implementer doesn't grade its own homework | read-only `verifier` agent via `/verify-change` |
| Close the correction loop | `/teach-harness` turns a recurring mistake into a durable repo fix |

Further reading: [architecture guidelines](principles/architecture-guidelines.md) ·
[scaling guidelines](principles/scaling-guidelines.md) ·
[migration guide](docs/migration-guide.md) · [getting started](docs/getting-started.md)

## Using other agents

The harness is plain Markdown and Make, so it isn't tied to one tool:

- `AGENTS.md` is read natively by most coding agents (Codex, Cursor, Copilot, and others);
  `CLAUDE.md` simply imports it.
- The refactor skill is a Markdown procedure. Point any agent at
  `.claude/skills/ai-first-refactor/SKILL.md` and ask it to follow the procedure.
- `.claude/settings.json` (permissions and the Stop hook) is Claude Code-specific. Replicate
  the deny-list and the `make ai-check` gate in your tool's equivalent, or in pre-commit hooks.

## Repository layout

```text
ai-first-engineering/
├── AGENTS.md / CLAUDE.md          the kit's own agent entrypoint (it follows its own rules)
├── principles/                    philosophy, architecture, scaling
├── skills/ai-first-refactor/      SKILL.md · analyze.md · refactor.md · validate.md
│                                  (scripts/ and assets/ are symlinks; the installer copies real files)
├── templates/scalable-service/    language-agnostic core
│   └── stacks/{python,typescript,dotnet,java}  language overlays
├── examples/{before,after}/       worked refactor + parity_test.py
├── scripts/                       ai_readiness.py · check_docs.py · new_project.sh · install_skill.sh · verify_stacks.sh
├── tests/                         tests for the scripts
├── docs/                          getting-started.md · migration-guide.md
└── CONTRIBUTING.md
```

## Verifying the kit

```sh
make check                   # docs, script tests, generate + test every stack, parity, example
make verify-templates-full   # same, plus lint in every generated project
STRICT=1 make check          # for CI: fail if any stack's toolchain is missing instead of skipping it
```

## Status and limitations

- **Early.** The refactor skill's procedure has been exercised on the bundled example, but not yet
  on a large production repo. Expect the phase playbooks to evolve with real use.
- **Four stacks so far** (Python, TypeScript, .NET, Java). Others need an overlay that follows
  the [stack contract](templates/scalable-service/stacks/README.md).
- **The readiness score is a heuristic.** It measures structure, not truth: a repo can score well
  and still have a wrong glossary. Pair it with the qualitative review in the skill's
  `analyze.md`.
- **The Stop hook and permissions are Claude Code-specific**; everything else is tool-neutral.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The kit holds itself to its own rules: everything must
pass `make check`, and any rule it recommends should be enforced by a check in the kit where
possible.

## Where the ideas come from

The principles were distilled from two production codebases that use agents daily: a
greenfield microservices monorepo with a full agent harness (task sizing, run-state,
independent verifiers, doc-staleness hooks), and a large legacy monolith that adopted agents
incrementally (path-scoped rules, a skills catalog, a "new code uses X, not legacy Y"
declaration). The kit generalizes what worked in both and leaves out anything specific to either.
