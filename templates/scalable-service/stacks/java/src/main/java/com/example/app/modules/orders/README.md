# orders module

**Owns:** placing orders and computing their totals.
**Depends on:** `catalog` (public API package only) for unit prices.
**Never:** stores product data or prices of its own; the catalog is the source of truth.

## Public API (package `com.example.app.modules.orders`)

| Name | Purpose |
|---|---|
| `OrdersService.placeOrder(lines)` | prices, validates, and stores an order; returns `Order` |
| `OrderLine(sku, quantity)` | one requested line |
| `Order` | `id`, priced `lines`, `totalMinor()` |
| `InvalidOrderException` | thrown for empty orders or non-positive quantities |
| `OrderRepository` | port for order storage |
| `OrdersModule.inMemory(catalog, nextId)` | builds an `OrdersService` over the in-memory adapter |

## Invariants

- An order has at least one line; every quantity is > 0.
- `totalMinor()` = sum of `quantity × unitPriceMinor` at the moment of ordering.
- Order IDs come from an injected supplier, never from the clock or randomness inside the domain.
