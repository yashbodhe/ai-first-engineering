import itertools
import unittest

from orders_app.api import handle
from orders_app.orders import InMemoryOrderStore, OrderService

ITEMS = [{"q": 1, "p": 10}]


def service() -> OrderService:
    ticks = itertools.count(1)
    return OrderService(InMemoryOrderStore(), clock=lambda: float(next(ticks)))


class HandleTest(unittest.TestCase):
    def test_place_then_get(self) -> None:
        svc = service()
        placed = handle(svc, {"t": "o", "items": ITEMS, "cust": "c-1", "persist": False})
        self.assertEqual(placed, {"ok": True, "id": "o1", "total": 10.5})
        fetched = handle(svc, {"t": "g", "id": "o1", "items": ITEMS})
        self.assertEqual(fetched["order"], {"items": ITEMS, "total": 10.5, "ts": 1.0, "cust": "c-1"})

    def test_errors_keep_legacy_codes(self) -> None:
        cases = [
            ({"t": "q"}, "no items"),
            ({"t": "q", "items": [{"q": 0, "p": 1}]}, "bad item"),
            ({"t": "q", "items": ITEMS, "region": "CAL"}, "bad region"),
            ({"t": "g", "id": "o9", "items": ITEMS}, "nf"),
            ({"t": "x", "items": ITEMS}, "?"),
        ]
        for request, code in cases:
            with self.subTest(code):
                self.assertEqual(handle(service(), request), {"ok": False, "e": code})


if __name__ == "__main__":
    unittest.main()
