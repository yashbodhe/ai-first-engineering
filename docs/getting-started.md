# Getting started

> **When to read:** first time using the kit, whether you're starting a new project or improving
> an existing one.
>
> **When to stop:** once you've run either path A or path B end to end.
>
> **Adjacent docs:** [migration-guide.md](migration-guide.md),
> [../principles/ai-first-engineering.md](../principles/ai-first-engineering.md).

---

**Prerequisites:** `bash`, `make`, `git`, Python 3.11+ (for the harness scripts), plus your
stack's toolchain: Node 22.18+ (TypeScript), .NET 10 SDK (dotnet), or JDK 21 + Maven (Java).

## Path A: refactor an existing project

### 1. Measure (2 minutes, read-only)

```sh
python3 scripts/ai_readiness.py /path/to/your/repo
```

You get a 0–100 score, a maturity level (L0–L4), per-dimension findings, the largest files, and
an ordered action list.

### 2. Install the skill into the repo

```sh
scripts/install_skill.sh /path/to/your/repo
```

This writes only `.claude/skills/ai-first-refactor/`. The helper scripts and the `AGENTS.md`
template are copied in, so the skill is self-contained.

### 3. Run it

In Claude Code, from the target repo:

```text
/ai-first-refactor
```

It writes `ai-first/ASSESSMENT.md`, proposes `ai-first/PLAN.md`, and **stops for your
approval**. Then apply one step at a time:

```text
/ai-first-refactor apply
```

Each step is one reviewable PR, validated (tests, `check_docs.py`, score delta, scope, and an
independent verifier for risky steps) and logged in `ai-first/LOG.md`.

Using another agent (Cursor, Codex, Copilot)? The skill is plain Markdown. Point the agent at
`.claude/skills/ai-first-refactor/SKILL.md` and ask it to follow the steps.

See [migration-guide.md](migration-guide.md) for what each phase involves.

## Path B: start a new AI-first project

```sh
scripts/new_project.sh ~/code/my-service --stack python --name "My Service" --git
cd ~/code/my-service
make setup
make check
```

Available stacks: `python`, `typescript`, `dotnet`, `java`. Each is a language overlay on a
language-agnostic core. See [the stack contract](../templates/scalable-service/stacks/README.md)
to add Go, Rust, or anything else.

### What you get

```text
AGENTS.md            entrypoint: commands, task router, hot-path facts (≤ 200 lines, checked)
CLAUDE.md            imports AGENTS.md; never forks it
docs/                every doc opens with When to read / When to stop; router coverage checked
docs/decisions/      ADRs
docs/harness/        operating model (fast / structured / orchestrated) + completion gate
ai-runs/             run-state files for multi-session agent work
.claude/settings.json  allow-list for safe verbs, deny-list for destructive commands and secrets,
                     and a Stop hook that blocks a turn that broke the docs
.claude/agents/      verifier (read-only, independent)
.claude/skills/      verify-change, teach-harness, _template
.claude/rules/       path-scoped language conventions
src/ + tests/        two sample modules, a composition root, and an architecture test
Makefile + stack.mk  setup / build / test / lint / fmt / ai-check / check
```

### First things to edit

1. `AGENTS.md`: the *What this is* paragraph, and replace the example hot-path facts with your
   real ones.
2. `docs/GLOSSARY.md`: the terms that mean something unusual in your domain.
3. Replace the sample `catalog` / `orders` modules with your own, keeping the shape and the
   architecture test.

## Verifying the kit itself

```sh
make check
```

This runs the kit's own docs check, generates a project for **every** stack and runs
`make setup test ai-check` inside it, and runs the before/after parity test. A stack whose
toolchain isn't installed on your machine is reported as `SKIPPED`; CI should run
`STRICT=1 make check` so that every stack is exercised.
