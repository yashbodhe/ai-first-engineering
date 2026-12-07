"""pricing public API. Pure: no I/O, clock, or global state."""

from orders_app.pricing.calculator import quote_total

__all__ = ["quote_total"]
