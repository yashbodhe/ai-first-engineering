"""Order total calculation.

The operation order below is load-bearing: float arithmetic is not associative, and finance
reports depend on these exact numbers. Keep each step's expression as it is; the parity test
(examples/parity_test.py) fails on any drift.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping

from orders_app.pricing import rules


def _items_subtotal(items: Iterable[Mapping]) -> float:
    subtotal = 0
    for item in items:
        line = item["q"] * item["p"]
        if item["q"] >= rules.BULK_MIN_QUANTITY:
            line = line * rules.BULK_LINE_FACTOR
        subtotal += line
    return subtotal


def _apply_tier(subtotal: float, tier: str | None) -> float:
    if tier == rules.GOLD_TIER and subtotal > rules.GOLD_MIN_SUBTOTAL_EXCLUSIVE:
        return subtotal - subtotal * rules.GOLD_DISCOUNT_RATE
    if tier == rules.SILVER_TIER:
        return subtotal - subtotal * rules.SILVER_DISCOUNT_RATE
    return subtotal


def _apply_coupon(subtotal: float, coupon: str | None) -> float:
    if coupon and coupon in rules.COUPON_AMOUNTS and subtotal >= rules.COUPON_MIN_SUBTOTAL:
        return subtotal - rules.COUPON_AMOUNTS[coupon]
    return subtotal


def _apply_tax(subtotal: float, region: str | None) -> float:
    rate = rules.TAX_RATES.get(region, rules.DEFAULT_TAX_RATE)
    return subtotal + subtotal * rate


def quote_total(
    items: Iterable[Mapping], tier: str | None = None, coupon: str | None = None, region: str | None = None
) -> float:
    """Total for the given line items, rounded to 2 decimals. Never negative."""
    amount = _apply_coupon(_apply_tier(_items_subtotal(items), tier), coupon)
    if amount < 0:
        amount = 0
    return round(_apply_tax(amount, region), 2)
