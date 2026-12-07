from __future__ import annotations

from collections.abc import Iterable

from app.modules.catalog.domain.model import Product


class InMemoryProductRepository:
    def __init__(self, products: Iterable[Product] = ()) -> None:
        self._by_sku = {p.sku: p for p in products}

    def get(self, sku: str) -> Product | None:
        return self._by_sku.get(sku)
