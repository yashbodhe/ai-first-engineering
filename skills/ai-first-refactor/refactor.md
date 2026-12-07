# Refactor: plan and apply the migration

## Planning

Input: `ai-first/ASSESSMENT.md`, plus the user's answers to its open questions.
Output: `ai-first/PLAN.md`. **Stop for approval after writing it.**

### The phase ladder

Steps are drawn from these phases, **in this order**. Risk rises with each phase, so each one
builds on the safety the previous phase created. Skip a step only if the assessment shows it is
already done.

| Phase | Name | Runtime code touched? | Typical steps |
|---|---|---|---|
| 0 | **Harness layer** | no | `AGENTS.md` router, `CLAUDE.md` → `@AGENTS.md`, `docs/index.md`, glossary, architecture overview, hot-path facts, ADRs for deliberate oddities, agent permission deny-list |
| 1 | **One-command workflows** | build files only | `make setup/build/test/lint/check` wrapping existing commands; `check` target runs `check_docs.py`; CI runs `make check` |
| 2 | **Safety net** | tests only | make the test suite run offline and green; characterization tests around each hotspot; fakes at I/O seams |
| 3 | **Boundaries** | yes, behavior-preserving | extract modules from hotspots (strangler pattern), introduce public APIs, inject dependencies, move globals to the composition root |
| 4 | **Enforcement** | tests / CI | architecture test for the dependency rule, path-scoped rules, hooks for footguns, file-size budget warnings |
| 5 | **Scale** (optional) | no | nested routers, skills for repeated workflows, verifier agent, run-state convention |

Phase 0 alone typically moves a repo up a full readiness level. Ship it first even if later phases
are far away.

### Step design rules

- **Small:** one step is one PR a human can review in under 20 minutes.
- **Independent:** mergeable and revertable on its own.
- **Verifiable:** names the exact commands that prove it, and what "pass" looks like.
- **Behavior-neutral:** if it can't be, it is a separate step marked `behavior-change` and needs
  its own approval.
- **Hotspots first within a phase**, ranked by churn × size × (1 − coverage).

### `ai-first/PLAN.md` format

```markdown
# AI-first migration plan: <repo>
Baseline score: <n>/100 (<level>) · Target: <level> · Approved: <no | yes, by whom, date>

| ID | Phase | Step | Risk | Status |
|---|---|---|---|---|
| P0-1 | 0 | Add AGENTS.md router | low | planned |
| ... | | | | |

## P0-1: Add AGENTS.md router
- **Why:** <finding from the assessment it addresses>
- **Change:** <files to add or modify>
- **Verify:** <commands + expected result>
- **Rollback:** <how to undo, usually "revert the PR">
- **Behavior impact:** none | <description if behavior-change>
```

Statuses: `planned → in_progress → validating → done | blocked | deferred`. A `blocked` or
`deferred` step records *why* in the step body.

## Applying a step

1. **Load state.** Read `PLAN.md` and `LOG.md`. Pick the requested step, or the first `planned`
   one whose predecessors are `done`. Refuse to run a step from an unapproved plan.
2. **Baseline.** Run the step's verification commands *before* changing anything and record
   the results. A red baseline is a finding: stop and report; don't proceed on top of it.
3. **Branch.** One branch per step, named after the step (`refactor/p0-1-agents-router`).
4. **Execute** using the playbook below for the step's phase. Touch only the files listed in
   the step; if more are needed, update the plan first and say why.
5. **Validate** with [validate.md](validate.md).
6. **Record.** Update the step status in `PLAN.md`, append evidence to `LOG.md`, and summarize to the
   user: what changed, the evidence, and the next step.

### Phase 0 playbook: harness layer

- `AGENTS.md`: start from [assets/AGENTS.template.md](assets/AGENTS.template.md) (the kit's template entrypoint).
  Fill it from the assessment, **not from imagination**: every command must be one you ran, and
  every fact must cite a file. Keep it ≤ 200 lines.
- Glossary: the overloaded terms from the assessment, each with "means X here, NOT Y".
- Hot-path facts: each footgun as one line + why + link. Add an enforcement step for it in
  phase 4.
- Every new doc gets the `When to read / When to stop / Adjacent docs` header and a router entry.
- Pre-existing docs: link the accurate ones from the router. Mark stale ones as historical
  instead of rewriting them in this step.

### Phase 1 playbook: one-command workflows

Wrap, don't replace. `make test` calls whatever the project already uses (`dotnet test`, `go test
./...`, `npm test`, `pytest`). The verbs are the contract; the implementation is the stack's.

### Phase 2 playbook: safety net

Characterization tests pin **current** behavior, bugs included:

1. Pick the hotspot's public entrypoints.
2. Generate representative inputs from real usage, fixtures, logs (scrubbed), or a seeded
   generator for broad coverage.
3. Record current outputs and side effects as expected values.
4. If a current behavior looks wrong, **pin it anyway** and add an open question. Fixing it is a
   separate behavior-change step.

The best characterization test is a **parity test**: the same inputs run through the old and the
new code path, asserting identical outputs. Keep it until the old path is deleted.

### Phase 3 playbook: boundaries (strangler pattern)

1. Create the target module with its public API, initially delegating to the legacy code.
2. Point callers at the new API one by one; tests stay green after each move.
3. Move logic behind the API in small slices: pure logic into `domain/`, I/O into `adapters/`
   behind an interface.
4. Replace globals with injected dependencies wired at the composition root.
5. Delete the legacy path only when nothing references it and parity tests pass.

Never combine a move with a rename *and* a logic change in one commit. Moves first, renames
second, and logic changes (if approved) last.

### Phase 4 playbook: enforcement

Turn each rule from phases 0–3 into a check: the architecture test (see the stack templates for
examples), `check_docs.py` in CI, hooks for footguns, and a deny-list for destructive commands.
Each check must **fail on zero inputs** (scanning nothing is a failure, not a pass).
