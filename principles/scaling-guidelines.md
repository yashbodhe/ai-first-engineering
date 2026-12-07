# Scaling guidelines: keeping a growing codebase legible to agents

> **When to read:** when a project outgrows one router file, one team, or one agent session;
> or when adding skills, agents, or parallel work.
>
> **When to stop:** once you've found the growth stage you are in. Later stages are not
> prescriptions for today.
>
> **Adjacent docs:** [ai-first-engineering.md](ai-first-engineering.md),
> [architecture-guidelines.md](architecture-guidelines.md).

---

The harness should grow **with** the codebase, never ahead of it. A five-file project with seven
agent roles and a milestone state machine is as bad as a 5,000-file monorepo with one README.

## Growth stages

| Stage | Signals | Add |
|---|---|---|
| **1. Single module** | one team, < ~50 source files | `AGENTS.md`, `docs/index.md`, glossary, `make` verbs, tests, deny-list |
| **2. Modular** | several modules, several contributors | module READMEs, architecture test, path-scoped rules, ADRs, CI `ai-check` |
| **3. Multi-area** | several teams or services | nested routers per area, domain map (who owns what), skills catalog, verifier agent |
| **4. Fleet** | many services, parallel agents daily | run-state files, scope-drift checks, risk-level PR policy, doc-staleness checks, worktree-based parallel work |

## Stage 2: routers that scale

The root router stays small by **delegating**:

```text
AGENTS.md                → "payments work? read services/payments/AGENTS.md"
services/payments/AGENTS.md → module-level router + local hot-path facts
```

Each nested router follows the same rules: short, routes, states its own facts, and links up to
its parent rather than restating the parent's facts.

## Stage 3: domain map and ownership

When ownership questions arise ("which service should own this?"), write a **domain map**: each
domain, what it owns, what it must never do, and the allowed dependency directions between
domains. Agents use it to place new code; reviewers use it to reject misplaced code.

Pair it with `CODEOWNERS` so the map and the review routing agree.

## Stage 3: skills catalog

Once there are more than a handful of skills, organize them:

| Tier | Naming | Owner | Review |
|---|---|---|---|
| Shared | `build`, `test` | everyone | two reviewers from different teams |
| Domain | `migration-add`, `adapter-scaffold` | most relevant team | owner + one other |
| Team | `<team>--<skill>` (double dash) | one team | owning team |

Rules: kebab-case, ≤ 48 characters, a `_template/` to copy, a catalog table in
`skills/README.md`, and every skill states its inputs, outputs and stop conditions.

## Stage 3: agent roster

Add specialist agents only when a role has **different tools or a different stance**, not just a
different topic:

- **verifier**: read-only, fresh context, checks the change against the original goal.
- **reviewer**: read-only, adversarial, returns a verdict.
- **worker**: scoped write access for one slice of a partitioned task.
- Domain specialists (architect, data, security) when their reading list differs materially.

Each agent definition opens with what it must read first and what it must refuse.

## Stage 4: run state for multi-session work

Work that spans sessions keeps a run-state file (`ai-runs/<date>-<slug>.md`): goal, acceptance
criteria, milestones with state (`planned → in_progress → verifying → sealed | deferred`), a
replan log with the *why*, and the verification evidence. A new session resumes from the file,
not from memory.

## Stage 4: parallel agents

Parallel work is safe only with **disjoint file ownership**:

1. Partition by module, never by layer across modules.
2. One git worktree and branch per worker.
3. Shared contracts are changed first, by one worker, and merged before the others start.
4. A composer merges slices and runs the full check suite once.

If the task does not partition cleanly, do not parallelize it.

## Stage 4: keeping docs true at scale

Docs rot fastest where agents read most. Three automated defenses, in order of value:

1. **Link and router integrity** (`check_docs.py`): no broken links, no orphan docs, every doc has
   its reading header. Cheap; run on every commit.
2. **Doc-staleness detection**: on each change, list docs that *cite* a changed file and were not
   updated. Flag them for review. Blocking only when a doc names the exact file.
3. **Pinned facts**: a number or claim in prose ("10 services start locally") is pinned to a
   command that verifies it, so the doc fails when reality drifts.

## Stage 4: risk-proportional review

Label every change with a risk level (for example `low` / `medium` / `high`) chosen by asking
"would a revert fully undo this?". The level sets the review bar: automated review for low,
human + verifier for high. Derive a floor from changed paths (money flow, auth, migrations)
so the label can raise the bar but never lower it.

## Measuring test quality, not just coverage

At scale, coverage percentages lie. Mutation testing (deliberately breaking code and checking
that a test fails) tells you whether tests actually constrain behavior. It is too slow for every
PR, but run it per module on a schedule and on any module about to be refactored by an agent.

## Context budget rules of thumb

| Artifact | Budget |
|---|---|
| Root `AGENTS.md` | ≤ 200 lines (aim for ~120) |
| Nested router | ≤ 100 lines |
| Routed doc before its first summary | ≤ 15 lines |
| Skill `SKILL.md` | ≤ 250 lines; split long procedures into sibling files |
| Path-scoped rule file | ≤ 80 lines |
