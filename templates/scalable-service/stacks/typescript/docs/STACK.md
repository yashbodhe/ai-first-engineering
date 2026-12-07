# Stack: TypeScript

> **When to read:** you need TypeScript-specific layout, tooling, or idioms for this repo.
>
> **When to stop:** after the layout and tooling tables, unless you're adding a dependency or a
> new kind of test.
>
> **Adjacent docs:** [ARCHITECTURE.md](ARCHITECTURE.md), [CODING_STANDARDS.md](CODING_STANDARDS.md),
> [TEST_STRATEGY.md](TEST_STRATEGY.md).

---

## Layout

| Concept (from ARCHITECTURE.md) | TypeScript location |
|---|---|
| Modules root | `src/modules/` |
| Module public API | `src/modules/<name>/index.ts`, the only importable surface |
| Domain | `src/modules/<name>/domain/` |
| Adapters | `src/modules/<name>/adapters/` |
| Composition root | `src/main.ts` |
| Tests | co-located `*.test.ts`; architecture test: `tests/architecture.test.ts` |

Import other modules as `import { CatalogService } from "../catalog/index.ts"`. Importing
`../catalog/domain/...` from outside `catalog` fails the architecture test.

## Tooling

| Verb | Tool |
|---|---|
| run | Node ≥ 22.18 runs `.ts` directly (type stripping), with no build step |
| test | `node:test` + `node:assert/strict` (built in) |
| build / lint | `tsc --noEmit` in strict mode (installed by `make setup`) |
| fmt | not configured yet; add prettier or biome and wire `make fmt` |
| mutation testing | StrykerJS |

## Idioms

- Type stripping means **erasable syntax only**: no `enum`, `namespace`, or constructor parameter
  properties. Use union types and `as const` objects. `tsconfig` enforces this
  (`erasableSyntaxOnly`).
- Relative imports include the `.ts` extension; type-only imports use `import type`.
- Money: integer minor units (`number` within safe-integer range, or `bigint`), never fractional
  floats.
- Domain errors extend a module-level base `Error` class; map them to transport errors at the edge.
- Ports are `interface`s; adapters are classes implementing them; wiring happens in `main.ts`.
