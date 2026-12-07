---
paths:
  - "**/*.ts"
---

# TypeScript conventions (loaded when touching .ts files)

- Module public API = `src/modules/<name>/index.ts`. Never import another module's `domain/` or
  `adapters/`; the architecture test fails if you do.
- `domain/` imports no I/O (`node:fs`, `node:net`, `node:child_process`, `fetch` wrappers, ...)
  and never calls `Date.now()` or `Math.random()`. Inject them.
- Erasable syntax only (no `enum`, `namespace`, parameter properties). Keep `.ts` extensions in
  relative imports.
- Money is integer minor units, never fractional floats.
- Tests: `node:test`, table-driven, through the public API. Run `make test`; finish with `make check`.
