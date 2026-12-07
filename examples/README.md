# Examples: before → after

> **When to read:** you want to see what an AI-first refactor actually changes, on code small
> enough to read in five minutes.
>
> **When to stop:** after the score table. Then open `before/app.py` and `after/AGENTS.md` side
> by side.
>
> **Adjacent docs:** [../docs/migration-guide.md](../docs/migration-guide.md),
> [../skills/ai-first-refactor/SKILL.md](../skills/ai-first-refactor/SKILL.md).

---

The same small order-pricing service, twice. The language (Python) is incidental. The moves
are the same in any stack.

| | [before/](before/app.py) | [after/](after/AGENTS.md) |
|---|---|---|
| AI-readiness score | **17 / 100** (L0 AI-opaque) | **86 / 100** (L4 AI-native) |
| Agent entrypoint | none | `AGENTS.md` router + hot-path facts |
| Tests | none | unit + architecture + **parity with legacy** |
| Structure | one file, globals, magic numbers | `pricing` (pure) / `orders` / `api` edge |
| Hidden state | `DB`, `cnt`, env read at import, `time.time()` in logic | injected store and clock |
| Domain knowledge | in people's heads | glossary, known quirks, ADR |
| Behavior | — | **identical**, proven by [parity_test.py](parity_test.py) |

Scores come from `python3 scripts/ai_readiness.py examples/<dir>`.

## What the refactor deliberately did NOT do

This is the most important part of the example:

- **It didn't fix float money.** The fix changes totals, and finance depends on them, so it's
  recorded as [ADR 0001](after/docs/decisions/0001-keep-float-money-during-refactor.md) and left
  for a separate, approved change.
- **It didn't fix the quirks it found** (for example, a `get` request is rejected without
  `items`). They're pinned by the parity test and listed in
  [KNOWN_QUIRKS.md](after/docs/KNOWN_QUIRKS.md) as open questions.
- **It didn't change the wire protocol.** Existing clients still get `{"ok": ..., "e": ...}`.

Refactor and behavior change never share a step. That rule is what makes the result
provable.

## The parity test

[parity_test.py](parity_test.py) sends the same requests through both implementations and asserts
identical responses **and** identical persisted files:

- 13 pinned edge cases, quirks included
- 400 seeded random request sequences (3,200 requests). The generator is biased toward valid
  requests, so the success paths get most of the coverage.
- resuming from an existing orders file
- a guard that changes one pricing rule and asserts the parity test **fails**, proving it isn't
  vacuous

```sh
make parity            # from examples/after/
python3 -m unittest examples/parity_test.py -v   # from the kit root
```
