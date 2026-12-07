"""Edge: the legacy request/response protocol, mapped onto the modules.

Request `t`: "q" quote, "o" place order, "g" get order. Responses keep the legacy shapes,
`{"ok": True, ...}` or `{"ok": False, "e": <code>}`, because existing clients parse them.
"""

from __future__ import annotations

import os
import time
from collections.abc import Mapping
from pathlib import Path

from orders_app.orders import JsonFileOrderStore, OrdersError, OrderService, validate

ORDERS_FILE_ENV = "ORD_FILE"
DEFAULT_ORDERS_FILE = "orders.json"


def handle(service: OrderService, request: Mapping) -> dict:
    try:
        kind = request.get("t")
        if kind == "q":
            return {"ok": True, "total": service.quote(request)}
        if kind == "o":
            order_id, total = service.place(request)
            return {"ok": True, "id": order_id, "total": total}
        if kind == "g":
            return {"ok": True, "order": service.get(request)}
        validate(request)  # legacy: validation errors win over the unknown-type error
        return {"ok": False, "e": "?"}
    except OrdersError as err:
        return {"ok": False, "e": err.code}


def build_default_service() -> OrderService:
    """Composition root: the only place that reads the environment and the real clock."""
    path = Path(os.environ.get(ORDERS_FILE_ENV, DEFAULT_ORDERS_FILE))
    return OrderService(JsonFileOrderStore(path), clock=time.time)


if __name__ == "__main__":
    print(handle(build_default_service(), {"t": "q", "items": [{"q": 2, "p": 30}], "tier": "g", "region": "CA"}))
