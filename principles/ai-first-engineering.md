# AI-first engineering: the principles

> **When to read:** before setting up or reviewing any repo for agent work, or when deciding whether a
> convention belongs in prose, in a check, or nowhere.
>
> **When to stop:** once you can name which principle a proposed change serves. The anti-patterns at
> the end are a review checklist, not required reading.
>
> **Adjacent docs:** [architecture-guidelines.md](architecture-guidelines.md),
> [scaling-guidelines.md](scaling-guidelines.md), [../docs/migration-guide.md](../docs/migration-guide.md).

---

An AI-first codebase is one where an agent with **no memory of yesterday** can find its way in,
make a change, prove the change is safe, and stop at the right time. Human-friendly is necessary
but not sufficient: humans carry context between sessions and agents do not.

The principles below were distilled from production monorepos that run agents daily, one of them
greenfield and one of them a large legacy codebase. Each principle comes with the failure it prevents.

## 1. The repo is the agent's only memory

Whatever lives only in someone's head does not exist for an agent. Domain terms that mean
something unusual, the reason a strange-looking line exists, the one query pattern that crashes in
production: write them down **in the repo**, next to where they matter.

*Prevents:* the agent confidently "fixing" something that was deliberate, or misreading a domain
term (an "account" that means a linked third-party login rather than a customer, a "catalog" that is a configuration bundle rather than a product list).

## 2. Thin entrypoint, routed depth

One small file every agent reads first (`AGENTS.md`): what the repo is, how to build and test it, a
**task router** ("doing X → read Y"), and the handful of non-negotiable facts. Everything else
lives in routed docs. Tool-specific files (`CLAUDE.md`, `.cursorrules`, Copilot instructions)
**import or point at** `AGENTS.md`; they never fork it.

*Prevents:* a 1,000-line instructions file the agent skims, and three tool-specific copies drifting
apart.

## 3. Progressive disclosure: every doc says when to stop

Each routed doc opens with **When to read / When to stop / Adjacent docs**. Agents read the header,
read the nearest summary, and stop unless the task needs more. Context is a budget, and reading
the whole history of a subsystem to change one line spends it badly.

*Prevents:* context exhaustion, and decisions anchored on stale historical docs.

## 4. One source of truth, with a declared precedence

When sources disagree, the agent needs a tie-breaker, written down:

1. Code and config (what actually runs)
2. Generated references (from schemas or contracts)
3. Canonical docs
4. Tool adapters (`CLAUDE.md`, agent definitions), which are pointers only
5. Historical or analysis docs, which are context and never current truth

If a conflict can't be settled by that order, the agent **surfaces it** instead of picking silently.

## 5. Rules that matter become checks

Prose is a request; a check is a gate. Agents that were told to run a step in a prominent doc have
been observed skipping it and saying so in their own report. If breaking a rule causes real
damage, enforce it with a test, a linter, a CI job or an agent hook. Keep the prose to explain
*why* the check exists.

Corollary: **a green check that never executed is worse than a red one.** Every check must fail
loudly when it finds nothing to check (zero files scanned, a wrong root directory, a skipped
step).

## 6. Fail open on tooling, fail closed on the business

Harness tooling (doc checks, hooks, scope detectors) must never trap a developer because the
toolchain is broken. A missing binary, a shallow clone or a non-repo directory should let the
work continue. Business logic is the opposite: unknown states, unknown errors and unknown
inputs are rejected, never guessed.

## 7. One command per verb

`make setup`, `make build`, `make test`, `make lint`, `make check`. The same verbs work in every
module and every language. An agent should never need to discover how this particular project
runs its tests.

## 8. Size the work, then plan to that size

Not every task needs a plan, and some tasks need much more than one. Classify first:

| Mode | When | Expected rigor |
|---|---|---|
| `fast` | one surface, obvious path, small blast radius | execute, smallest meaningful check |
| `structured` | several files, behavior risk, some ambiguity | milestone plan, run-state file, proportional verification |
| `orchestrated` | cross-cutting, high risk, or partitionable | milestones, independent verifier, possibly parallel workers |

When unsure, pick `structured`. Reclassify upward the moment the blast radius grows.

## 9. The implementer does not grade its own homework

For risky work, verification is done by a **fresh agent** that did not write the change, has
read-only tools, and checks the result against the *original goal*, not against the
implementer's summary. A verifier that has seen the reasoning tends to inherit its blind spots.

## 10. "Done" is a decision, not a diff

Before stopping, answer five questions: Did we deliver the outcome that was asked for? Is the diff in scope?
Did the verification this task needed actually run? What is still missing or unproven? Is the right
next action to stop, or to do one more slice? If any answer is "not yet", the task is not done.

## 11. Stay in scope

No drive-by refactors. Every extra change widens the review, hides the real change, and makes
reverts dangerous. If you notice something worth fixing, record it as a follow-up.

## 12. Name the footguns

Every mature codebase has a few patterns that compile, pass tests, and fail in production (an ORM
query shape, a numeric type for money, a config default that turns `0` into "unset"). List them as
**hot-path facts** in `AGENTS.md`, each with a one-line why and a link, and back each one with a
check wherever possible.

## 13. Conventions live next to the code they govern

Area-specific rules go in **path-scoped rule files** that load only when an agent touches matching
paths (for example "test conventions" scoped to `**/tests/**`). The root entrypoint stays small,
and the rule is in view at the moment it matters.

## 14. One blessed way, with a reference implementation

Where legacy and new patterns coexist, say so explicitly: "New code uses X, not legacy Y. Copy
`path/to/reference`." Agents imitate what they see, so point them at the code you want imitated.

## 15. Guardrails by permission, not by hope

Deny destructive commands (`rm -rf`, force-push, hard reset) and secret files at the agent
permission layer. Allow the safe, frequent commands so the agent is not trained to click through
prompts.

## 16. Close the correction loop

When an agent gets something wrong in a way that will recur, fix the **harness**, not just the
output. Add or adjust the rule, doc, check or skill that would have prevented the mistake. A one-off
correction stays in the conversation; a recurring one becomes repo knowledge.

## 17. Encode repeated workflows as skills

If you have explained the same multi-step procedure twice ("scaffold an integration", "add a
migration", "promote a release"), make it a skill with explicit steps, inputs, outputs and stop
conditions. A skill is tested, reviewed and versioned like code.

---

## Anti-patterns (review checklist)

| Anti-pattern | Why it hurts agents | Fix |
|---|---|---|
| Giant root instructions file | skimmed, contradicts itself, eats context | router + routed docs |
| Tool-specific instruction forks | drift between Claude/Cursor/Copilot copies | one `AGENTS.md`, thin adapters |
| "Remember to run X" in prose only | gets skipped | a hook, test or CI gate |
| Orphan docs | unreachable from the router = invisible | router coverage check |
| God files (1,000+ lines) | can't be read whole; edits collide | split along domain seams |
| Hidden global state | agent can't predict side effects | inject dependencies at seams |
| Undocumented legacy/new pattern split | agent copies the legacy one | declare the blessed pattern + reference impl |
| Tests that need the network or real secrets | agent can't run them, so it can't prove safety | fakes at adapter boundaries |
| A check that passes when it scans nothing | false confidence | fail on zero inputs |
| Refactor + behavior change in one step | can't tell which broke what | separate, flagged steps |
