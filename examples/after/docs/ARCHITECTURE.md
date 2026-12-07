# Architecture

> **When to read:** placing code, or importing across modules.
>
> **When to stop:** after the module table and the dependency rule.
>
> **Adjacent docs:** [GLOSSARY.md](GLOSSARY.md), [KNOWN_QUIRKS.md](KNOWN_QUIRKS.md).

```text
api.py (edge: legacy protocol + composition root)
  └─▶ orders (validation, service, storage adapters)
        └─▶ pricing (pure total calculation)
```

| Module | Owns | Public API | Depends on |
|---|---|---|---|
| `pricing` | the total calculation and its named rules | `quote_total(items, tier, coupon, region)` | nothing |
| `orders` | validation, placing/fetching orders, storage | `OrderService`, `validate`, stores, errors | `pricing` |
| `api` (edge) | request routing, error → wire mapping, wiring | `handle(service, request)`, `build_default_service()` | `orders` |

## Dependency rule

- Import other modules only through their package (`from orders_app.pricing import quote_total`).
- `pricing` is pure: no I/O, clock, env, or global state.
- The clock and the orders file path are injected by `api.build_default_service()`.

Enforced by `tests/test_architecture.py`.

## How this was derived from the legacy code

| Legacy (`before/app.py`) | Now |
|---|---|
| `calc()` + `cfg`/`R` globals with magic numbers | `pricing/calculator.py` + named constants in `pricing/rules.py` |
| validation inline in `proc()` | `orders/domain.py::validate` |
| `DB`, `cnt`, `F` globals, `ld()`/`sv()` | `orders/store.py` adapters, injected into `OrderService` |
| `time.time()` inside logic | injected `clock` |
| `os.environ` read at import time | read only in `api.build_default_service()` |
| `proc()` dispatch + error dicts | `api.handle()` mapping typed errors to legacy codes |
