# catalog module

**Owns:** products and their unit prices.
**Never:** knows about orders, carts, or customers.

## Public API (package `com.example.app.modules.catalog`)

| Name | Purpose |
|---|---|
| `CatalogService.getProduct(sku)` | returns a `Product`, or throws `ProductNotFoundException` |
| `Product` | `sku`, `name`, `unitPriceMinor` (`long`, minor units) |
| `ProductRepository` | port for product storage |
| `CatalogModule.inMemory(products)` | builds a `CatalogService` over the in-memory adapter |

The `domain` and `adapters` subpackages are internal: other modules must not import them
(enforced by `ArchitectureTest`).

## Invariants

- `unitPriceMinor` is a non-negative integer. Money is never `double` or `float`.
