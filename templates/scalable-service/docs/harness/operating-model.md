# Operating model: how agents work here

> **When to read:** at the start of any non-trivial task, to decide how much planning and
> verification it deserves.
>
> **When to stop:** once you've picked a mode and know what verification it requires.
>
> **Adjacent docs:** [completion-gate.md](completion-gate.md), [../../AGENTS.md](../../AGENTS.md).

---

## The loop

**classify → (clarify) → plan → execute → verify → close**

The loop is deliberately small. Its job is to make the next decision obvious, not to put heavy
process on small tasks.

## Pick a mode

| Mode | Choose when | Plan | Verify |
|---|---|---|---|
| `fast` | one surface, obvious path, small blast radius | in your head / one line | smallest meaningful check |
| `structured` | several files, behavior risk, some ambiguity | short milestone list + run-state file | checks covering every changed surface |
| `orchestrated` | cross-cutting, high risk, or cleanly partitionable | milestones + run-state + per-milestone verification | **independent verifier required** |

**Unsure? Pick `structured`.** Move up a mode the moment you find more files, a shared contract,
or a broader verification need than you expected.

## Clarify only when it matters

If the prompt is ambiguous enough that a wrong guess would be expensive, ask the **minimum**
number of questions. Propose a default for each, so the user can just say "yes". Turn the
answers into acceptance criteria the user can see.

## Run-state files (`structured` and `orchestrated`)

Work that might span sessions keeps a file in `ai-runs/` (see [the format](../../ai-runs/README.md)).
A new session **resumes from the file**, not from memory. Before starting fresh on a branch,
check `ai-runs/` for an open run on that branch.

Milestone states: `planned → in_progress → verifying → sealed | deferred`. Every deferral records
*why*.

## Verification independence

For `orchestrated` work, and for any work touching money, auth, data migrations or public
contracts, verification is done by a **fresh `verifier` agent** (read-only tools, no access to
the implementer's reasoning), via `/verify-change`. It checks the change against the original
goal, not against the implementer's summary.

## Parallel work

Parallelize only when the work partitions into **disjoint files** (usually by module). One
worktree and branch per worker. Change shared contracts first, in one place. If the work doesn't
partition cleanly, don't parallelize.
