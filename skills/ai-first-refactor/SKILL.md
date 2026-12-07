---
name: ai-first-refactor
description: Analyze an existing repository for AI-readiness, produce a staged refactoring plan, and migrate it toward an AI-first structure (thin AGENTS.md router, routed docs, one-command workflows, tests, module boundaries, guardrails) without changing behavior. Use when the user asks to make a codebase AI-friendly or agent-ready, audit AI-readiness, plan an AI-first migration, or types /ai-first-refactor. Supports three modes - analyze, plan, apply - and resumes from the files it writes.
---

# AI-first refactor

Turn an existing codebase into one that agents can understand, change, test, and scale safely,
**without breaking existing functionality**.

## Usage

```text
/ai-first-refactor                 # analyze → plan, then stop for approval
/ai-first-refactor analyze         # assessment only
/ai-first-refactor plan            # (re)build the plan from an existing assessment
/ai-first-refactor apply [step-id] # execute the next approved step (or a named one)
/ai-first-refactor status          # summarize where the migration stands
```

## Ground rules (non-negotiable)

1. **Behavior is frozen.** A refactor step never changes observable behavior. If a step would,
   it is split out and flagged as a separate *behavior change* needing its own approval.
2. **Safety net before surgery.** No code moves before characterization tests pin the behavior of
   the code being moved. If tests can't be written, the step is blocked, not skipped.
3. **One step = one reviewable change.** Each step is independently mergeable and revertable.
4. **Docs-only first.** The harness layer (entrypoint, docs, glossary, commands) changes zero
   runtime code and delivers the most value per unit of risk. It always comes first.
5. **Ask, don't guess, about intent.** Odd-looking code may be deliberate. When unsure, record a
   question in the assessment and ask the user; never "fix" it silently.
6. **Stay in scope.** Record anything else you notice as a follow-up, never as a drive-by change.
7. **Never fabricate verification.** Report checks that were skipped as skipped.

## State files (written in the target repo)

| File | Written by | Purpose |
|---|---|---|
| `ai-first/ASSESSMENT.md` | analyze | audit score, findings, hotspots, open questions |
| `ai-first/PLAN.md` | plan | ordered steps with risk, verification, rollback, status |
| `ai-first/LOG.md` | apply / validate | per-step evidence: commands run, results, score deltas |

On every invocation, **read these first** if they exist and resume from them. Never start over
on a repo that already has a plan unless the user asks you to.

## Procedure

| Mode | Follow | Stop when |
|---|---|---|
| analyze | [analyze.md](analyze.md) | `ASSESSMENT.md` written and summarized to the user |
| plan | [refactor.md § Planning](refactor.md#planning) | `PLAN.md` written; **wait for approval** |
| apply | [refactor.md § Applying a step](refactor.md#applying-a-step), then [validate.md](validate.md) | one step validated and logged |
| status | read state files | summary given |

The default invocation (no argument) runs analyze then plan, presents the plan, and **stops for
approval**. Never start `apply` in the same turn as the first plan.

## Tools

The `scripts/` folder next to this file contains:

- `ai_readiness.py <repo>` prints a language-agnostic readiness score and findings (read-only).
- `check_docs.py --root <repo>` runs a harness integrity check: entrypoint budget, doc headers,
  broken links, orphan docs, skill/agent frontmatter.

Both are stdlib Python 3. If Python is unavailable, perform the same checks by hand from the
criteria in [analyze.md](analyze.md) and say so in the log.

## Output style

Lead with the score, the three biggest risks for agents, and the first recommended step.
Detail goes in the state files, not the chat.
