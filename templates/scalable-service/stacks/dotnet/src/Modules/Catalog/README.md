# Catalog module

**Owns:** products and their unit prices.
**Never:** knows about orders, carts, or customers.

## Public API (`public` types in namespace `App.Modules.Catalog`)

| Name | Purpose |
|---|---|
| `CatalogService.GetProduct(sku)` | returns a `Product`, or throws `ProductNotFoundException` |
| `Product` | `Sku`, `Name`, `UnitPriceMinor` (`long`, minor units) |
| `IProductRepository` | port for product storage |
| `CatalogModule.InMemory(products)` | builds a `CatalogService` over the in-memory adapter |

Everything under `Domain/` and `Adapters/` is `internal`.

## Invariants

- `UnitPriceMinor` is a non-negative integer. Money is never `double` or `float`.
