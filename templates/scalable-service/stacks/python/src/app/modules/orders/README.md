# orders module

**Owns:** placing orders and computing their totals.
**Depends on:** `catalog` (public API only) for unit prices.
**Never:** stores product data or prices of its own; the catalog is the source of truth.

## Public API (`__init__.py`)

| Name | Purpose |
|---|---|
| `OrdersService.place_order(lines)` | prices, validates, and stores an order; returns `Order` |
| `OrderLine(sku, quantity)` | one requested line |
| `Order` | `id`, priced `lines`, `total_minor` |
| `InvalidOrder` | raised for empty orders or non-positive quantities |
| `InMemoryOrderRepository` | adapter for tests and local runs |

## Invariants

- An order has at least one line; every quantity is > 0.
- `total_minor` = sum of `quantity × unit_price_minor` at the moment of ordering.
- Order IDs come from an injected generator, never from the clock or randomness inside the domain.
