# catalog module

**Owns:** products and their unit prices.
**Never:** knows about orders, carts, or customers.

## Public API (`index.ts`)

| Name | Purpose |
|---|---|
| `CatalogService.getProduct(sku)` | returns a `Product`, or throws `ProductNotFound` |
| `Product` | `sku`, `name`, `unitPriceMinor` (integer minor units) |
| `InMemoryProductRepository` | adapter for tests and local runs |

## Invariants

- `unitPriceMinor` is a non-negative safe integer. Money is never a fractional float.
