---
name: verify-change
description: Run an independent verification pass on the current change by spawning a fresh read-only verifier agent with the original goal, the diff, and the commands to run. Use after implementing orchestrated or risky work (money, auth, migrations, public contracts), when the user types /verify-change, or before closing a run in ai-runs/.
---

# Verify change

Verification by the agent that wrote the change tends to inherit its blind spots. This skill hands
the change to a **fresh** verifier that has never seen the implementation reasoning.

## Steps

1. **Collect the original goal.** Use the user's request or the active `ai-runs/` file's goal
   and acceptance criteria, quoted as written. Don't use your own summary of what you did.
2. **Identify the diff.** Run `git diff --stat <base>...HEAD` plus any uncommitted changes.
3. **Spawn the `verifier` agent** with exactly these three things:
   - the goal and acceptance criteria (verbatim)
   - the base ref and branch to diff
   - the commands that prove the change (at minimum `make check`)

   Don't include your reasoning, your summary, or your opinion of the change.
4. **Record the result.** Add the verifier's verdict to the active run-state file (or report it
   to the user if there isn't one).
5. **On `fail`:** fix the findings, then run this skill again with a **new** verifier. Don't reuse
   the old one; it has now seen the fix's reasoning.

## Stop when

The verifier returns `pass`, or you've reported a `fail` the user decided to accept, with that
decision recorded.
