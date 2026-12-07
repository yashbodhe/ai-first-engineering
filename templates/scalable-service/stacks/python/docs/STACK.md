# Stack: Python

> **When to read:** you need Python-specific layout, tooling, or idioms for this repo.
>
> **When to stop:** after the layout and tooling tables, unless you're adding a dependency or a
> new kind of test.
>
> **Adjacent docs:** [ARCHITECTURE.md](ARCHITECTURE.md), [CODING_STANDARDS.md](CODING_STANDARDS.md),
> [TEST_STRATEGY.md](TEST_STRATEGY.md).

---

## Layout

| Concept (from ARCHITECTURE.md) | Python location |
|---|---|
| Modules root | `src/app/modules/` |
| Module public API | `src/app/modules/<name>/__init__.py`, the only importable surface; `__all__` lists it |
| Domain | `src/app/modules/<name>/domain/` |
| Adapters | `src/app/modules/<name>/adapters/` |
| Composition root | `src/app/main.py` |
| Tests | `tests/test_<module>.py`; architecture test: `tests/test_architecture.py` |

Import other modules as `from app.modules.catalog import CatalogService`. Importing
`app.modules.catalog.domain...` from outside `catalog` fails the architecture test.

## Tooling

| Verb | Tool |
|---|---|
| test | `unittest` (stdlib). Swap in pytest if you want; keep `make test` as the entrypoint |
| lint / fmt | `ruff` (installed into `.venv` by `make setup`) |
| types (recommended next step) | `mypy --strict` or `pyright` |
| mutation testing | `mutmut` |

## Idioms

- Frozen `@dataclass` for domain values; `typing.Protocol` for ports.
- Money: `int` minor units (cents) or `decimal.Decimal`, never `float`.
- Domain errors subclass a module-level base exception; map them to transport errors at the
  edge.
- No module-level mutable state. Construct dependencies in `main.py` and pass them in.
- Type-hint every public function.
