"""Pure pricing logic: no I/O, no clock, no randomness."""

from __future__ import annotations

from collections.abc import Callable, Sequence

from app.modules.orders.domain.model import InvalidOrder, OrderLine, PricedLine


def price_lines(lines: Sequence[OrderLine], unit_price_of: Callable[[str], int]) -> tuple[PricedLine, ...]:
    if not lines:
        raise InvalidOrder("an order needs at least one line")
    priced = []
    for line in lines:
        if line.quantity <= 0:
            raise InvalidOrder(f"quantity must be > 0 for {line.sku}, got {line.quantity}")
        priced.append(PricedLine(line.sku, line.quantity, unit_price_of(line.sku)))
    return tuple(priced)
