"""catalog public API. Other modules import from here only."""

from app.modules.catalog.adapters.memory import InMemoryProductRepository
from app.modules.catalog.domain.model import Product, ProductNotFound, ProductRepository
from app.modules.catalog.service import CatalogService

__all__ = [
    "CatalogService",
    "InMemoryProductRepository",
    "Product",
    "ProductNotFound",
    "ProductRepository",
]
