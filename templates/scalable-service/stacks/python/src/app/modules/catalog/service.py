from __future__ import annotations

from app.modules.catalog.domain.model import Product, ProductNotFound, ProductRepository


class CatalogService:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def get_product(self, sku: str) -> Product:
        product = self._products.get(sku)
        if product is None:
            raise ProductNotFound(sku)
        return product
