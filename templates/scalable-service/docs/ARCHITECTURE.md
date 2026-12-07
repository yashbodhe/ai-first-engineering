# Architecture

> **When to read:** placing new code, adding a module, or importing across module boundaries.
>
> **When to stop:** once you know which module owns your change and what it may import. Read
> "Adding a module" only if you're adding one.
>
> **Adjacent docs:** [STACK.md](STACK.md) (where modules live in this language),
> [CODING_STANDARDS.md](CODING_STANDARDS.md), [decisions/README.md](decisions/README.md).

---

## Summary

{{PROJECT_NAME}} is a **modular monolith**: one deployable, split into modules that each own one
domain concept. Modules can later be extracted into services without changing their public APIs.

```text
entrypoint (composition root: wires adapters, config, clock)
   │
   ▼
module public API  ──imports only──▶  other modules' public APIs
   │
   ▼
domain (pure)  ◀── adapters (I/O) implement ports declared by the domain
```

## Module map

<!-- Keep this table current. One row per module. It is the agent's map of the system. -->

| Module | Owns | Public API | Depends on |
|---|---|---|---|
| `catalog` | products and their prices | `get_product(sku)` / `getProduct(sku)` | nothing |
| `orders` | placing and pricing orders | `place_order(...)` / `placeOrder(...)` | `catalog` (public API only) |

Each module's `README.md` documents its invariants.

## The dependency rule

1. A module imports another module **only through its public API** (the module's index or
   package entry; see [STACK.md](STACK.md)).
2. `domain/` has no side effects: no I/O, no clock, no randomness, no environment reads.
3. `adapters/` implement interfaces (ports) declared by the domain, and are wired at the
   entrypoint.
4. No cycles between modules.

**Enforced by** the architecture test that runs in `make test`. If it fails, fix the import.
Don't weaken the test.

## Module shape

```text
<modules-root>/<name>/
├── README.md        # owns / invariants / public API
├── <public entry>   # the only importable surface
├── domain/          # pure logic + port interfaces
└── adapters/        # implementations of ports (storage, HTTP, ...)
```

## Adding a module

1. Copy the reference module's shape (named in [../AGENTS.md](../AGENTS.md) under *Working agreements*).
2. Write the module `README.md` first: what it owns and what it must never do.
3. Expose only what callers need from the public entry.
4. Add a row to the module map above.
5. Add tests, including at least one through the public API.
6. `make check`.

## When to extract a module into a service

Only when at least one of these holds: it needs to scale or deploy independently, a separate team
owns it, or it has a materially different reliability or security profile. Record the decision as
an ADR. The module's public API becomes the service contract.
