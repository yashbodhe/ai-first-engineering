"""Parity test: the refactored `after/` must behave exactly like the legacy `before/`.

This is the safety net that makes a behavior-preserving refactor provable. The same request
sequences go through both implementations, and the test asserts identical responses AND
identical persisted files. It keeps running until the legacy code is deleted.

    python3 -m unittest examples/parity_test.py -v      (from the kit root)
"""

from __future__ import annotations

import importlib.util
import itertools
import json
import os
import random
import sys
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "after" / "src"))

from orders_app.api import handle  # noqa: E402
from orders_app.orders import JsonFileOrderStore, OrderService  # noqa: E402

SCENARIOS = 400
STEPS_PER_SCENARIO = 8
SEED = 20261207


def fresh_legacy(orders_file: Path):
    """Import a brand-new copy of before/app.py; it keeps its state in module globals."""
    with mock.patch.dict(os.environ, {"ORD_FILE": str(orders_file)}):
        spec = importlib.util.spec_from_file_location(f"legacy_{id(orders_file)}", HERE / "before" / "app.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    return module


def fake_clock():
    ticks = itertools.count()
    return lambda: 1_800_000_000.0 + next(ticks)


def random_request(rng: random.Random) -> dict:
    request: dict = {"t": rng.choice(["q", "q", "o", "o", "o", "g", "g", None, "z"])}
    # Mostly valid input, so success paths get most of the coverage; invalid values stay in the mix.
    if rng.random() > 0.05:
        request["items"] = [
            {
                "q": rng.choice([-1, 0]) if rng.random() < 0.04 else rng.choice([1, 2, 3, 9, 10, 11, 15]),
                "p": -1 if rng.random() < 0.03 else rng.choice([0, 0.99, 5, 12.5, 30, 49.99, 100, 250]),
            }
            for _ in range(0 if rng.random() < 0.04 else rng.randint(1, 4))
        ]
    for key, choices in {
        "tier": [None, "g", "s", "x"],
        "coupon": [None, "SAVE10", "BIG20", "BOGUS", ""],
        "region": [None, "CA", "NY", "TX", "ZZ", "", "CA", "NY", "CAL"],
        "persist": [None, True, False],
        "cust": [None, "c-1", "c-2"],
        "id": [None, "o1", "o1", "o2", "o2", "o3", "nope"],
    }.items():
        value = rng.choice(choices)
        if value is not None:
            request[key] = value
    return request


# Edge cases worth naming, each pinning one legacy behavior, quirks included.
PINNED = [
    ("gold at threshold gets no discount", {"t": "q", "items": [{"q": 1, "p": 100}], "tier": "g"}),
    ("gold above threshold", {"t": "q", "items": [{"q": 1, "p": 100.01}], "tier": "g", "region": "CA"}),
    ("silver has no threshold", {"t": "q", "items": [{"q": 1, "p": 1}], "tier": "s"}),
    ("bulk discount starts at exactly 10", {"t": "q", "items": [{"q": 10, "p": 3}]}),
    ("coupon below minimum ignored", {"t": "q", "items": [{"q": 1, "p": 49.99}], "coupon": "SAVE10"}),
    ("unknown coupon silently ignored", {"t": "q", "items": [{"q": 1, "p": 80}], "coupon": "BOGUS"}),
    ("unknown 2-letter region uses default tax", {"t": "q", "items": [{"q": 1, "p": 10}], "region": "ZZ"}),
    ("empty region skips validation", {"t": "q", "items": [{"q": 1, "p": 10}], "region": ""}),
    ("3-letter region rejected", {"t": "q", "items": [{"q": 1, "p": 10}], "region": "CAL"}),
    ("QUIRK: get without items is rejected", {"t": "g", "id": "o1"}),
    ("validation error wins over unknown type", {"t": "zzz"}),
    ("unknown type with valid items", {"t": "zzz", "items": [{"q": 1, "p": 1}]}),
    ("zero price allowed", {"t": "q", "items": [{"q": 1, "p": 0}]}),
]


class ParityTest(unittest.TestCase):
    def setUp(self) -> None:
        # The legacy code leaks file handles; that is a known legacy defect, not test noise to chase.
        warnings.simplefilter("ignore", ResourceWarning)

    def run_both(self, requests: list[dict], initial: dict | None = None) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            legacy_file, new_file = Path(tmp, "legacy.json"), Path(tmp, "new.json")
            if initial is not None:
                legacy_file.write_text(json.dumps(initial))
                new_file.write_text(json.dumps(initial))
            legacy = fresh_legacy(legacy_file)
            if initial is not None:
                legacy.ld()
            service = OrderService(JsonFileOrderStore(new_file), clock=fake_clock())
            legacy_clock = fake_clock()
            for step, request in enumerate(requests):
                with mock.patch.object(legacy.time, "time", legacy_clock):
                    expected = legacy.proc(json.loads(json.dumps(request)))
                actual = handle(service, json.loads(json.dumps(request)))
                self.assertEqual(actual, expected, f"step {step}: {request}")
            legacy_saved = json.loads(legacy_file.read_text()) if legacy_file.exists() else None
            new_saved = json.loads(new_file.read_text()) if new_file.exists() else None
            if initial is None or legacy_saved != initial:
                self.assertEqual(new_saved, legacy_saved, "persisted orders differ")

    def test_pinned_edge_cases(self) -> None:
        for name, request in PINNED:
            with self.subTest(name):
                self.run_both([request])

    def test_random_request_sequences(self) -> None:
        rng = random.Random(SEED)
        for scenario in range(SCENARIOS):
            with self.subTest(scenario=scenario):
                self.run_both([random_request(rng) for _ in range(STEPS_PER_SCENARIO)])

    def test_resumes_from_existing_orders_file(self) -> None:
        initial = {"o1": {"items": [{"q": 1, "p": 5}], "total": 5.25, "ts": 1.0, "cust": None}}
        place = {"t": "o", "items": [{"q": 2, "p": 7}], "region": "NY"}
        get = {"t": "g", "id": "o2", "items": [{"q": 1, "p": 1}]}
        self.run_both([place, get, place], initial=initial)

    def test_the_parity_test_can_fail(self) -> None:
        """Guard against a vacuous parity test: a changed rule must be detected."""
        with mock.patch("orders_app.pricing.rules.SILVER_DISCOUNT_RATE", 0.06):
            with self.assertRaises(AssertionError):
                self.run_both([{"t": "q", "items": [{"q": 1, "p": 100}], "tier": "s"}])


if __name__ == "__main__":
    unittest.main()
