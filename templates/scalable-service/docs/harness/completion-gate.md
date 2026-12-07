# Completion gate

> **When to read:** before declaring any task done, or at the start, to know what evidence close-out
> will need.
>
> **When to stop:** once you can answer the five questions below with evidence.
>
> **Adjacent docs:** [operating-model.md](operating-model.md), [../TEST_STRATEGY.md](../TEST_STRATEGY.md).

---

A diff and green tests are not the same as "done". Before stopping, answer:

1. **Outcome:** did we deliver what the user asked for, not just change plausible files?
2. **Scope:** is the diff in scope, with no drive-by changes?
3. **Verification:** did the checks this task needed **actually run**? (`make check` output, not
   an assumption.) A check that scanned zero files didn't run.
4. **Gaps:** what is still missing, unproven or risky? Name it.
5. **Decision:** is the right next action to stop, or to do one more slice, review or check?

Any "not yet" means the task isn't done.

## Minimum evidence by mode

| Mode | Evidence |
|---|---|
| `fast` | change complete; smallest meaningful check ran; residual risk named if any |
| `structured` | every milestone `sealed` or `deferred` with a reason; checks cover all changed surfaces |
| `orchestrated` | the above + a passing independent verifier result recorded in the run-state file |

## Gap-finding prompts

- What would a careful reviewer say is missing?
- Which assumption is least proven?
- Which user-visible path could still be wrong even though it compiles?
- Which docs or generated files could now be stale?
- If a fresh session reopened this task, what would it check first?

## Reporting

Say what you ran and what it returned. Say what you skipped and why. Never describe a check as
passing if it didn't run.
