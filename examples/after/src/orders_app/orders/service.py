from __future__ import annotations

from collections.abc import Callable, Mapping

from orders_app.orders.domain import OrderNotFound, validate
from orders_app.orders.store import OrderStore
from orders_app.pricing import quote_total


def _total(request: Mapping) -> float:
    return quote_total(request.get("items", []), request.get("tier"), request.get("coupon"), request.get("region"))


class OrderService:
    """Quotes, places, and fetches orders. Clock and storage are injected."""

    def __init__(self, store: OrderStore, clock: Callable[[], float]) -> None:
        self._store = store
        self._clock = clock
        self._placed = store.count()  # legacy: the id counter starts at the loaded order count

    def quote(self, request: Mapping) -> float:
        validate(request)
        return _total(request)

    def place(self, request: Mapping) -> tuple[str, float]:
        validate(request)
        total = _total(request)
        self._placed += 1
        order_id = f"o{self._placed}"
        record = {"items": request["items"], "total": total, "ts": self._clock(), "cust": request.get("cust")}
        self._store.put(order_id, record)
        if request.get("persist", True):
            self._store.flush()
        return order_id, total

    def get(self, request: Mapping) -> dict:
        validate(request)
        record = self._store.get(request.get("id"))
        if not record:
            raise OrderNotFound()
        return record
