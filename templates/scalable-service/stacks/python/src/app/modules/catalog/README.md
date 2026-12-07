# catalog module

**Owns:** products and their unit prices.
**Never:** knows about orders, carts, or customers.

## Public API (`__init__.py`)

| Name | Purpose |
|---|---|
| `CatalogService.get_product(sku)` | returns a `Product`, or raises `ProductNotFound` |
| `Product` | `sku`, `name`, `unit_price_minor` (int, minor units) |
| `InMemoryProductRepository` | adapter for tests and local runs |

## Invariants

- `unit_price_minor` is a non-negative integer. Money is never a float.
