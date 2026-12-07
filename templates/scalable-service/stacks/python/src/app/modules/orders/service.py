from __future__ import annotations

from collections.abc import Callable, Sequence

from app.modules.catalog import CatalogService
from app.modules.orders.domain.model import Order, OrderLine, OrderRepository
from app.modules.orders.domain.pricing import price_lines


class OrdersService:
    def __init__(self, catalog: CatalogService, orders: OrderRepository, next_id: Callable[[], str]) -> None:
        self._catalog = catalog
        self._orders = orders
        self._next_id = next_id

    def place_order(self, lines: Sequence[OrderLine]) -> Order:
        priced = price_lines(lines, lambda sku: self._catalog.get_product(sku).unit_price_minor)
        order = Order(id=self._next_id(), lines=priced)
        self._orders.save(order)
        return order

    def get_order(self, order_id: str) -> Order | None:
        return self._orders.get(order_id)
