# Contributing

The kit is held to its own standard: everything here must pass `make check`, and every rule it
recommends should, where possible, be enforced by a check in the kit itself.

## Before you open a PR

```sh
make check                   # docs, script tests, every stack, parity, example
make verify-templates-full   # if you touched a stack's tooling (adds lint)
STRICT=1 make check          # what CI runs: a stack whose toolchain is missing fails instead of skipping
```

## What goes where

| Change | Location | Also update |
|---|---|---|
| A principle | `principles/` | the anti-pattern table, if it adds one |
| Refactor skill behavior | `skills/ai-first-refactor/*.md` | `docs/migration-guide.md` if the phases change |
| A script | `scripts/` (stdlib-only Python or POSIX-ish bash) | `tests/test_scripts.py` |
| Language-agnostic template content | `templates/scalable-service/` (outside `stacks/`) | nothing language-specific in it |
| A new language | `templates/scalable-service/stacks/<lang>/` | follow [the stack contract](templates/scalable-service/stacks/README.md); add it to `STACKS` in the `Makefile` |
| The worked example | `examples/` | keep `make parity` green and non-vacuous |

## Rules

1. **Generic only.** No company names, internal URLs, hostnames, or proprietary domain
   details.
2. **Every doc under `docs/` or `principles/`** opens with *When to read / When to stop /
   Adjacent docs*, and the `AGENTS.md` router reaches it.
3. **Checks fail on zero inputs.** Add a test proving the check can fail.
4. **New logic ships with tests.**
5. **Template placeholders** are `{{UPPER_SNAKE}}`, are filled by `scripts/new_project.sh`, and the
   generator fails if any survive.
6. **Skills** follow the template conventions: kebab-case name equal to the directory name, and a
   description that says when to use the skill; each skill states its inputs, steps, outputs, when
   it stops, and what it must never do.
