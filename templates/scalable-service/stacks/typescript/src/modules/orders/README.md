# orders module

**Owns:** placing orders and computing their totals.
**Depends on:** `catalog` (public API only) for unit prices.
**Never:** stores product data or prices of its own; the catalog is the source of truth.

## Public API (`index.ts`)

| Name | Purpose |
|---|---|
| `OrdersService.placeOrder(lines)` | prices, validates, and stores an order; returns `Order` |
| `OrderLine` | `{ sku, quantity }` |
| `Order` | `id`, priced `lines`, `totalMinor` |
| `InvalidOrder` | thrown for empty orders or non-positive quantities |
| `InMemoryOrderRepository` | adapter for tests and local runs |

## Invariants

- An order has at least one line; every quantity is a positive integer.
- `totalMinor` = sum of `quantity × unitPriceMinor` at the moment of ordering.
- Order IDs come from an injected generator, never from the clock or randomness inside the domain.
