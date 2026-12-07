# Coding standards

> **When to read:** before writing or reviewing code in this repo.
>
> **When to stop:** after the summary table, unless you are touching errors, config, or logging.
> Language specifics are in [STACK.md](STACK.md).
>
> **Adjacent docs:** [ARCHITECTURE.md](ARCHITECTURE.md), [TEST_STRATEGY.md](TEST_STRATEGY.md),
> [STACK.md](STACK.md).

---

## Summary

| Rule | Why |
|---|---|
| Names come from the [glossary](GLOSSARY.md) | one vocabulary across code, docs, and people |
| Files hold one concept; split at ~500 lines | agents read whole files; large files collide |
| Pure domain, I/O at the edges | behavior is predictable and cheaply testable |
| Dependencies injected at the entrypoint | no hidden global state |
| Typed domain errors, mapped to transport at the edge | callers can handle failures exactly |
| Unknown states fail closed | guessing on unknown input causes silent damage |
| Money in decimal or integer minor units | binary floats lose cents |
| Comments explain *why*, not *what* | the code says what; history belongs in commits or ADRs |
| Match the surrounding pattern | consistency beats local cleverness |

## Errors

- Define a small set of domain error types per module (`NotFound`, `Invalid`, `Conflict`, ...).
- Map to HTTP/RPC status codes **only** at the entrypoint.
- Never catch-and-ignore. Never convert an unknown error into a known, retryable one.
- Classify errors as **permanent** (don't retry) or **transient** (safe to retry) at the
  boundary that knows.

## Configuration

- One typed settings object, built once at the entrypoint.
- Defaults in code; overrides from the environment; secrets only from a secret store.
- Never read the environment from inside a module.

## Logging

- Structured logs with stable message templates, plus fields for variable data.
- `error` = someone must act; `warn` = degraded but handled; `info` = business events.
- Never log secrets, tokens, or personal data.

## Comments

Minimal. A comment earns its place by explaining a non-obvious *why* (a constraint, a footgun,
a deliberate oddity). Long archaeology goes into an ADR or the ticket, not the source.
