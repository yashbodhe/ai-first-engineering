---
name: teach-harness
description: Turn a recurring agent mistake into a durable fix in the repo harness (AGENTS.md hot-path fact, a routed doc, a path-scoped rule, a skill, or an automated check) so it doesn't happen again. Use when the user corrects an output in a way that implies a recurring rule ("next time", "you always", "in this repo we"), or types /teach-harness. Not for one-off tweaks.
---

# Teach the harness

Fixing a mistake in the output only fixes it once. If the mistake will come back, the fix
belongs in the repo, where every future agent session reads it.

## Steps

1. **Fix the immediate output first.** The user's task comes before the harness.
2. **Diagnose why it happened.** Pick one:
   - *missing knowledge*: the fact wasn't written anywhere
   - *unreachable knowledge*: it was written, but no router led to it
   - *ignored knowledge*: it was routed, but prose wasn't enough
   - *wrong knowledge*: a doc said the wrong thing
3. **Choose the cheapest durable fix that matches the cause:**

   | Cause | Fix |
   |---|---|
   | missing, applies everywhere | one line in `AGENTS.md` hot-path facts (with a why) |
   | missing, applies to some paths | a rule in `.claude/rules/` scoped to those paths |
   | missing, a multi-step procedure | a skill in `.claude/skills/` |
   | unreachable | a router entry in `AGENTS.md` or `docs/index.md` |
   | ignored, and the damage is real | an automated check: test, lint, CI step or hook |
   | wrong | correct the doc; if code is the truth, the doc follows the code |

4. **Propose the exact diff to the user** and apply it only after they agree.
5. **Run `make ai-check`.**

## Stop when

The fix is applied and `make ai-check` passes, or the user decides it was a one-off.
