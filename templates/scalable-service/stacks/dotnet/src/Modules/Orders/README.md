# Orders module

**Owns:** placing orders and computing their totals.
**Depends on:** `Catalog` (public API only) for unit prices.
**Never:** stores product data or prices of its own; the catalog is the source of truth.

## Public API (`public` types in namespace `App.Modules.Orders`)

| Name | Purpose |
|---|---|
| `OrdersService.PlaceOrder(lines)` | prices, validates, and stores an order; returns `Order` |
| `OrderLine(Sku, Quantity)` | one requested line |
| `Order` | `Id`, priced `Lines`, `TotalMinor` |
| `InvalidOrderException` | thrown for empty orders or non-positive quantities |
| `IOrderRepository` | port for order storage |
| `OrdersModule.InMemory(catalog, nextId)` | builds an `OrdersService` over the in-memory adapter |

## Invariants

- An order has at least one line; every quantity is > 0.
- `TotalMinor` = sum of `Quantity × UnitPriceMinor` at the moment of ordering.
- Order IDs come from an injected generator, never from the clock or randomness inside the domain.
