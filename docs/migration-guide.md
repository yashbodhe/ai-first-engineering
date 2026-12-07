# Migration guide: legacy → AI-first

> **When to read:** planning or running the migration of an existing codebase, with or
> without the `ai-first-refactor` skill.
>
> **When to stop:** once you know your current level and the next phase. Later phases can wait.
>
> **Adjacent docs:** [getting-started.md](getting-started.md),
> [../skills/ai-first-refactor/refactor.md](../skills/ai-first-refactor/refactor.md),
> [../examples/README.md](../examples/README.md).

---

## Maturity levels

| Level | Score | What agents can do | Typical next phase |
|---|---|---|---|
| L0 AI-opaque | < 30 | local edits, heavily steered; every change is a gamble | 0 + 1 |
| L1 AI-tolerant | 30–49 | small changes when a human supplies the context | 0, then 2 |
| L2 AI-assisted | 50–69 | routine tasks; humans carry the context | 2 + 3 on hotspots |
| L3 AI-guided | 70–84 | most tasks; the repo carries the context | 4 |
| L4 AI-native | 85+ | multi-step work end to end, independently verified | 5 as you grow |

Measure with `python3 scripts/ai_readiness.py <repo>`. The score points you to the next phase;
it isn't a target in itself. A repo can score well and still have a wrong glossary.

## The phases

The order matters: each phase creates the safety the next one relies on.

### Phase 0: harness layer (no runtime code touched)

Highest value, lowest risk. Typically worth a full level on its own.

- `AGENTS.md`: what the repo is, the exact build/test commands (ones you **ran**), a task router,
  and hot-path facts.
- `CLAUDE.md` (and Cursor/Copilot files) reduced to an import of or pointer to `AGENTS.md`.
- `docs/index.md` router; `When to read / When to stop` headers on docs agents should use.
- Glossary, overloaded terms first.
- ADRs for deliberate oddities, so agents stop "fixing" them.
- Agent permission deny-list.

Existing docs: link the accurate ones and mark stale ones as historical. Don't rewrite history in
this phase.

### Phase 1: one-command workflows

Wrap the existing tooling in fixed verbs (`make setup/build/test/lint/check`). Wrap it; don't
replace it. Add `check_docs.py` to `make check` and run `make check` in CI.

### Phase 2: safety net

- Make the suite run **offline and green** on a clean checkout. A suite that needs a VPN or a
  shared database isn't a safety net for an agent.
- Characterization tests around each hotspot (high churn × large file). Pin current behavior,
  **bugs included**, and record suspicious behavior as open questions.
- Parity tests for anything phase 3 will move: the same inputs through old and new code, asserting
  equal outputs. See [the worked example](../examples/parity_test.py).

### Phase 3: boundaries (behavior-preserving)

Strangler pattern, one hotspot at a time:

1. Create the module and its public API, initially delegating to the legacy code.
2. Move callers onto the API, keeping tests green after each move.
3. Move logic behind the API: pure logic into the domain, I/O into adapters behind interfaces.
4. Replace globals with dependencies injected at the composition root.
5. Delete the legacy path when nothing references it and parity holds.

Commit order inside a step: **moves, then renames, then logic changes** (if approved).

### Phase 4: enforcement

Turn every rule into a check: an architecture test for the dependency rule, path-scoped rules,
hooks for known footguns, and file-size warnings. Each check must fail when it scans nothing.

### Phase 5: scale (when you need it)

Nested routers per area, a domain map, a skills catalog, a verifier agent, run-state files, and
risk-level review. See [scaling-guidelines.md](../principles/scaling-guidelines.md). Add these only
when the signals in that doc appear.

## Rules that keep a migration safe

1. **Refactor and behavior change never share a step.** If you find a bug, pin it, record it,
   and fix it later as its own approved change.
2. **No surgery without a safety net.** If a hotspot can't be tested yet, the step is blocked;
   don't skip the tests.
3. **One step = one PR** that a reviewer can read in under 20 minutes and that a revert fully undoes.
4. **Every command written in a doc was actually run.**
5. **Measure after each step.** The score may stay flat; it must never drop without a recorded
   reason.

## Legacy and new patterns side by side

Until migration finishes, say so plainly in `AGENTS.md`:

```markdown
## Architectural direction for new code
- New code uses <pattern>, NOT <legacy pattern>.
- Reference implementation: `<path>`, so copy its shape.
- Legacy code migrates when a feature touches it, never in drive-by refactors.
```

Agents copy what they see. Without this, they'll copy the legacy pattern, because there's more of
it.
