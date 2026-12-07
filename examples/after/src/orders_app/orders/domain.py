"""Order validation and errors. Pure."""

from __future__ import annotations

from collections.abc import Mapping


class OrdersError(Exception):
    """Base class. `code` is the legacy wire error string, kept for compatibility."""

    code = "?"


class InvalidRequest(OrdersError):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


class OrderNotFound(OrdersError):
    code = "nf"


def validate(request: Mapping) -> None:
    """Legacy validation rules, unchanged. Runs for EVERY request type; see docs/KNOWN_QUIRKS.md."""
    items = request.get("items")
    if not items:
        raise InvalidRequest("no items")
    for item in items:
        if item.get("q", 0) <= 0 or item.get("p", 0) < 0:
            raise InvalidRequest("bad item")
    region = request.get("region")
    if region and len(region) != 2:
        raise InvalidRequest("bad region")
