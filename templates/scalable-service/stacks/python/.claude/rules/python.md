---
paths:
  - "**/*.py"
---

# Python conventions (loaded when touching .py files)

- Module public API = `src/app/modules/<name>/__init__.py`. Never import another module's
  `domain/` or `adapters/`; the architecture test fails if you do.
- `domain/` imports no I/O, clock, randomness, or env (`os`, `time`, `random`, `socket`, `requests`,
  `subprocess`, `pathlib`, ...). Inject them via a Protocol.
- Money is `int` minor units or `Decimal`, never `float`.
- Tests: `unittest`, table-driven via `subTest`, through the public API. Run `make test`.
- Before finishing: `make check`.
