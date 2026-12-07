import itertools
import unittest

from app.modules.catalog import CatalogService, InMemoryProductRepository, Product, ProductNotFound
from app.modules.orders import InMemoryOrderRepository, InvalidOrder, OrderLine, OrdersService


def build_service() -> OrdersService:
    catalog = CatalogService(
        InMemoryProductRepository([Product("TEA-001", "Green tea", 450), Product("MUG-002", "Mug", 1200)])
    )
    ids = itertools.count(1)
    return OrdersService(catalog, InMemoryOrderRepository(), next_id=lambda: f"ord-{next(ids)}")


class PlaceOrderTest(unittest.TestCase):
    def test_totals(self) -> None:
        cases = [
            ("single line", [OrderLine("TEA-001", 1)], 450),
            ("quantity multiplies", [OrderLine("TEA-001", 3)], 1350),
            ("lines add up", [OrderLine("TEA-001", 2), OrderLine("MUG-002", 1)], 2100),
        ]
        for name, lines, expected in cases:
            with self.subTest(name):
                self.assertEqual(build_service().place_order(lines).total_minor, expected)

    def test_order_is_stored_and_retrievable(self) -> None:
        service = build_service()
        order = service.place_order([OrderLine("TEA-001", 1)])
        self.assertEqual(order.id, "ord-1")
        self.assertEqual(service.get_order("ord-1"), order)

    def test_rejections(self) -> None:
        cases = [
            ("empty order", [], InvalidOrder),
            ("zero quantity", [OrderLine("TEA-001", 0)], InvalidOrder),
            ("negative quantity", [OrderLine("TEA-001", -2)], InvalidOrder),
            ("unknown product", [OrderLine("NOPE", 1)], ProductNotFound),
        ]
        for name, lines, error in cases:
            with self.subTest(name):
                service = build_service()
                with self.assertRaises(error):
                    service.place_order(lines)
                self.assertIsNone(service.get_order("ord-1"), "a rejected order must not be stored")


if __name__ == "__main__":
    unittest.main()
