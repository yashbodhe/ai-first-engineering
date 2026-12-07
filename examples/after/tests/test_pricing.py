import unittest

from orders_app.pricing import quote_total


class QuoteTotalTest(unittest.TestCase):
    def test_rules(self) -> None:
        cases = [
            ("plain, default 5% tax", [{"q": 2, "p": 10}], {}, 21.0),
            ("CA tax", [{"q": 1, "p": 100}], {"region": "CA"}, 107.25),
            ("bulk 3% off at q=10", [{"q": 10, "p": 10}], {"region": "NY"}, 100.88),
            ("gold not applied at exactly 100", [{"q": 1, "p": 100}], {"tier": "g", "region": "NY"}, 104.0),
            ("gold applied above 100", [{"q": 1, "p": 200}], {"tier": "g", "region": "NY"}, 187.2),
            ("silver always applies", [{"q": 1, "p": 20}], {"tier": "s", "region": "NY"}, 19.76),
            ("coupon at 50", [{"q": 1, "p": 50}], {"coupon": "SAVE10", "region": "NY"}, 41.6),
            ("coupon below 50 ignored", [{"q": 1, "p": 49}], {"coupon": "SAVE10", "region": "NY"}, 50.96),
            ("unknown coupon ignored", [{"q": 1, "p": 80}], {"coupon": "NOPE", "region": "NY"}, 83.2),
        ]
        for name, items, kwargs, expected in cases:
            with self.subTest(name):
                self.assertEqual(quote_total(items, **kwargs), expected)


if __name__ == "__main__":
    unittest.main()
