# Validate: prove the step broke nothing

A step is `done` only when every gate below passes, **with evidence recorded in
`ai-first/LOG.md`**. "Tests pass" with no command output is not evidence.

## Gate 1: behavior preserved

- Run the full test suite with the project's one command. Compare it with the baseline from
  before the step: the same tests pass, none are newly skipped, and the test count did not drop.
- For phase 3 steps, run the parity / characterization tests for the touched hotspot.
- If anything regressed: **revert the step's changes**, set the step to `blocked`, record the
  failure. Do not patch forward inside the same step.

## Gate 2: harness integrity

```sh
python3 <skill-dir>/scripts/check_docs.py --root <repo>
```

Must report `ai-check: OK`. Also confirm that every command written into `AGENTS.md` or docs in
this step was actually run, and that it worked.

## Gate 3: the score moved (or the reason is stated)

```sh
python3 <skill-dir>/scripts/ai_readiness.py <repo>
```

Record the before → after score. A step is allowed to leave the score flat (phase 3 steps often
do); it is never allowed to **lower** it without a recorded reason.

## Gate 4: scope

`git diff --stat` against the step's base. Every changed file must be listed in the step (or
in a recorded plan amendment). Unexpected files mean scope drift: back them out or amend the
plan with a *why*.

## Gate 5: independent verification (risk ≥ medium)

For phase 3 steps, or any step touching money flow, auth, data migrations or public contracts,
spawn a **fresh read-only verifier** (a subagent with no write tools and no access to your
reasoning). Give it:

- the step's text from `PLAN.md` (goal, change, verify, behavior impact)
- the diff
- the commands to run

and ask it to return `pass` / `fail` with findings. It checks the change against the **step's
goal**, not against your summary. A `fail` reopens the step.

## Gate 6: completion questions

Answer in the log, briefly:

1. Did the step deliver what the plan said, not just touch plausible files?
2. What is the least-proven assumption in this change?
3. Which user-visible path could still be wrong even though tests pass?
4. Which docs could now be stale?
5. If a fresh session picked this up, what would it check first?

## `ai-first/LOG.md` entry format

```markdown
## <step-id>: <title> (<date>)
- Branch: <name> · Base: <sha> · Head: <sha>
- Baseline: <test command> → <n passed / m failed>; score <n>
- After: <test command> → <n passed / m failed>; check_docs OK; score <n> (Δ <+k>)
- Scope: <files changed> (matches plan: yes | amended because <why>)
- Verifier: <not required | pass | fail: findings>
- Residual risk: <one line, or "none identified">
- Status: done | blocked (<why>)
```
