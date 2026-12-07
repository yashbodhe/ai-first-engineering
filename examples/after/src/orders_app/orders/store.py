"""Order storage adapters. Records keep the legacy JSON shape."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol


class OrderStore(Protocol):
    def count(self) -> int: ...

    def put(self, order_id: str, record: dict) -> None: ...

    def get(self, order_id: str) -> dict | None: ...

    def flush(self) -> None: ...


class InMemoryOrderStore:
    def __init__(self, records: dict[str, dict] | None = None) -> None:
        self._records: dict[str, dict] = dict(records or {})

    def count(self) -> int:
        return len(self._records)

    def put(self, order_id: str, record: dict) -> None:
        self._records[order_id] = record

    def get(self, order_id: str) -> dict | None:
        return self._records.get(order_id)

    def flush(self) -> None:
        pass

    def snapshot(self) -> dict[str, dict]:
        return dict(self._records)


class JsonFileOrderStore(InMemoryOrderStore):
    """All orders in one JSON file, rewritten on flush (legacy format)."""

    def __init__(self, path: Path) -> None:
        self._path = path
        super().__init__(json.loads(path.read_text()) if path.exists() else None)

    def flush(self) -> None:
        self._path.write_text(json.dumps(self._records))
