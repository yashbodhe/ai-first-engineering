import unittest

from app.modules.catalog import CatalogService, InMemoryProductRepository, Product, ProductNotFound


class CatalogServiceTest(unittest.TestCase):
    def setUp(self) -> None:
        self.catalog = CatalogService(InMemoryProductRepository([Product("TEA-001", "Green tea", 450)]))

    def test_returns_known_product(self) -> None:
        self.assertEqual(self.catalog.get_product("TEA-001").unit_price_minor, 450)

    def test_unknown_sku_raises_product_not_found(self) -> None:
        with self.assertRaises(ProductNotFound) as ctx:
            self.catalog.get_product("NOPE")
        self.assertEqual(ctx.exception.sku, "NOPE")

    def test_negative_price_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            Product("BAD", "Bad", -1)


if __name__ == "__main__":
    unittest.main()
