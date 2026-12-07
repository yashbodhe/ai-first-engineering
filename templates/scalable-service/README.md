# {{PROJECT_NAME}}

A modular **{{STACK}}** service, set up so that both people and AI agents can understand, change, test,
and scale it safely.

## Quick start

```sh
make setup   # install dependencies
make check   # lint + test + harness check (what CI runs)
make help    # list every verb
```

## Where to go next

- **Agents (and people in a hurry):** [AGENTS.md](AGENTS.md) is the entrypoint and task router.
- Architecture and module map: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- All docs: [docs/index.md](docs/index.md)

## Layout

```text
AGENTS.md            agent entrypoint: commands, task router, hot-path facts
CLAUDE.md            thin Claude Code adapter → AGENTS.md
docs/                routed docs (each opens with When to read / When to stop)
docs/decisions/      architecture decision records
ai-runs/             run-state files for multi-step agent work
.claude/             agent permissions, verifier agent, skills, path-scoped rules
scripts/             harness tooling (check_docs.py, hooks)
Makefile + stack.mk  one command per verb
```

Stack-specific layout: [docs/STACK.md](docs/STACK.md).
