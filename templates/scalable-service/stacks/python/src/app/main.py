"""Composition root: the only place that chooses concrete adapters and wires modules together."""

from __future__ import annotations

import itertools

from app.modules.catalog import CatalogService, InMemoryProductRepository, Product
from app.modules.orders import InMemoryOrderRepository, OrderLine, OrdersService


def build_app() -> OrdersService:
    catalog = CatalogService(
        InMemoryProductRepository(
            [
                Product(sku="TEA-001", name="Green tea", unit_price_minor=450),
                Product(sku="MUG-002", name="Ceramic mug", unit_price_minor=1200),
            ]
        )
    )
    counter = itertools.count(1)
    return OrdersService(
        catalog=catalog,
        orders=InMemoryOrderRepository(),
        next_id=lambda: f"ord-{next(counter)}",
    )


if __name__ == "__main__":
    order = build_app().place_order([OrderLine("TEA-001", 2), OrderLine("MUG-002", 1)])
    print(f"{order.id}: total {order.total_minor} minor units")
