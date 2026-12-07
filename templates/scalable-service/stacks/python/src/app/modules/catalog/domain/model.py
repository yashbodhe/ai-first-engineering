from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class CatalogError(Exception):
    """Base class for catalog domain errors."""


class ProductNotFound(CatalogError):
    def __init__(self, sku: str) -> None:
        super().__init__(f"product not found: {sku}")
        self.sku = sku


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    unit_price_minor: int

    def __post_init__(self) -> None:
        if self.unit_price_minor < 0:
            raise ValueError(f"unit_price_minor must be >= 0, got {self.unit_price_minor}")


class ProductRepository(Protocol):
    def get(self, sku: str) -> Product | None: ...
