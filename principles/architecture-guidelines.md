# Architecture guidelines for AI-first codebases

> **When to read:** designing a new project or module, or deciding the target shape for a
> refactor.
>
> **When to stop:** once you know the module shape, the dependency rule, and how the boundary is
> enforced. The sizing table and seam catalogue are reference material.
>
> **Adjacent docs:** [ai-first-engineering.md](ai-first-engineering.md),
> [scaling-guidelines.md](scaling-guidelines.md).

---

The architecture that works best for agents is the one a newcomer could understand from the
folder tree alone. Agents explore by listing directories and reading whole files, so **structure
is documentation**.

## The module is the unit of understanding

A module is one folder that owns one domain concept end to end:

```text
modules/<name>/
├── README.md        # what this module owns, its public API, its invariants
├── <public api>     # the ONLY thing other modules may import
├── domain/          # pure logic: no I/O, no framework, no clock, no randomness
├── adapters/        # I/O: database, HTTP, queues, third-party SDKs
└── tests/           # or co-located *_test files, per stack convention
```

The exact file names are per-stack (`index.ts`, `__init__.py`, a Go package, a .NET project). The
**shape** is not.

### Why this shape works for agents

- **Bounded reading.** To change pricing, read `modules/pricing/`, and nothing else.
- **Predictable side effects.** Domain code is pure, so its behavior is fully visible in its inputs
  and outputs.
- **Cheap, deterministic tests.** Adapters sit behind interfaces, so tests use in-memory fakes and
  never need the network or secrets.
- **Safe parallel work.** Two agents on two modules don't touch the same files.

## The dependency rule

```text
api/entrypoints ─▶ module public API ─▶ domain ◀─ adapters
                                        (adapters implement ports the domain declares)
```

1. Modules import other modules **only through their public API**. Never reach into
   another module's `domain/` or `adapters/`.
2. `domain/` imports nothing with side effects.
3. No import cycles between modules.

**Enforce it with a test**, not a sentence. Every stack in this kit ships an architecture test that
fails when a module imports another module's internals. A rule an agent can break without a red
check will be broken.

## Contracts are the source of truth

Cross-boundary shapes (API schemas, events, protobuf, OpenAPI, DB schemas) are defined **once**,
in a contract file, and code is generated from them. Agents must never hand-edit generated code;
say so in `AGENTS.md` and mark generated files with a header.

Breaking-change rules for contracts (never renumber fields, never remove without deprecation,
expand-then-contract for schemas) belong in a hot-path fact *and* a CI check.

## Files an agent can read whole

| Size | Guidance |
|---|---|
| < 300 lines | ideal: one concept, readable in one pass |
| 300–500 | acceptable for cohesive logic |
| 500–1,000 | split when you next touch it |
| > 1,000 | hotspot: plan a split before adding features |

Split along **domain seams** (by concept), not by technical layer for its own sake. Three
200-line files named after domain concepts beat one 600-line `utils`.

## Names come from the glossary

Code names, doc names and the glossary use the same words. If the business says "settlement",
the code says `settlement`, not `txn2` or `finalizeThing`. When a term is overloaded (a word that
means something different here than in the wider industry), the glossary entry says so in its first
line.

## Seams for testability

| Dependency | Seam | Test double |
|---|---|---|
| Database / storage | repository interface | in-memory repository |
| Third-party HTTP API | client interface | fake client with canned responses |
| Clock | injected `now()` | fixed clock |
| Randomness / IDs | injected generator | deterministic sequence |
| Config | typed settings object | constructed in the test |
| Feature flags | flag provider interface | static map |

No module reads environment variables or global singletons from inside `domain/`. Wire
dependencies at the entrypoint (composition root).

## Errors and money

- **Errors are typed at the domain level** and mapped to transport errors (HTTP status,
  RPC code) only at the edge. Never classify an unknown error as a known one; fail closed.
- **Money and rates never use binary floating point.** Use a decimal type or integer minor units
  at every layer (code, wire format, database). Put this in the hot-path facts.

## Configuration homes

Every setting has exactly one home, and the home is documented: defaults in code or a
checked-in file, per-environment overrides in environment config, secrets only in a secret
store, with placeholders in the repo. An agent should be able to answer "where does this
value come from?" from one doc.

## Legacy and new coexisting

During migration two patterns *will* coexist. Make that explicit:

```markdown
## Architectural direction for new code
- Use <new pattern>, NOT <legacy pattern>.
- Reference implementation: `modules/<best-example>/`.
- Legacy code is migrated when touched for a feature, not in drive-by refactors.
```

## Decision records

Any decision an agent might otherwise "fix" (a deliberate denormalization, a pinned dependency,
an unusual retry policy) gets a short ADR in `docs/decisions/`: context, decision,
consequences, and what would make us revisit it.
