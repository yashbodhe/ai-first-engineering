# AGENTS.md

Entrypoint for agents working on **orders-app**: a small order-pricing service that quotes,
places, and fetches orders over a legacy dict-based request protocol.

## Commands

| Verb | Command |
|---|---|
| Test (unit + architecture) | `make test` |
| Legacy parity (before ≡ after) | `make parity` |
| Harness check | `make ai-check` |
| Everything | `make check` |

## Task router

| Task | Read first |
|---|---|
| Where does code go; what may import what | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| What do `t`, `g`, `s`, `nf` mean? | [docs/GLOSSARY.md](docs/GLOSSARY.md) |
| Something looks like a bug | [docs/KNOWN_QUIRKS.md](docs/KNOWN_QUIRKS.md) **before** changing it |
| Why is money still a float? | [docs/decisions/](docs/decisions/README.md) |
| Full doc list | [docs/index.md](docs/index.md) |

## Hot-path facts (non-negotiable)

1. **Pricing numbers are frozen.** Finance reports depend on them. Any change to
   `src/orders_app/pricing/` must keep `make parity` green, or be an explicitly approved behavior
   change with its own ADR.
2. **Money is a float on purpose, for now.** Don't "fix" it inside a refactor. See ADR 0001.
3. **Response shapes are a public contract.** `{"ok": ..., "e": <code>}` is parsed by existing
   clients; error codes live on the domain error classes.
4. **Modules import each other only through their package `__init__`.** Enforced by
   `tests/test_architecture.py`.
5. **Only `api.build_default_service()` reads the environment or the real clock.**

## Working agreements

- Pinned quirks stay pinned until a ticket says otherwise; record new ones in KNOWN_QUIRKS.md.
- New logic ships with tests. Finish with `make check`.
