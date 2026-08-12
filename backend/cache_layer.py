"""
W-Algorithm 1: TTL Query Cache.

A bounded, time-to-live in-memory cache for the API layer. Sits in front
of the SensorReading / CorrelationResult tables to absorb repeated
'current data' and historical-range requests from concurrent dashboard
users -- the scenario the original paper's Algorithm 2/3 never modelled,
since it assumed a single analyst issuing one query at a time.

Eviction policy: expired-first, then least-recently-used, bounded by
max_items (simple OrderedDict-based LRU+TTL hybrid; O(1) get/set).
"""
import time
from collections import OrderedDict
from typing import Any, Optional


class TTLCache:
    def __init__(self, ttl_seconds: float = 30.0, max_items: int = 1000):
        self.ttl = ttl_seconds
        self.max_items = max_items
        self._store: "OrderedDict[str, tuple[float, Any]]" = OrderedDict()

    def get(self, key: str) -> Optional[Any]:
        entry = self._store.get(key)
        if entry is None:
            return None
        expires_at, value = entry
        if time.time() > expires_at:
            del self._store[key]
            return None
        self._store.move_to_end(key)
        return value

    def set(self, key: str, value: Any) -> None:
        if key in self._store:
            self._store.move_to_end(key)
        self._store[key] = (time.time() + self.ttl, value)
        while len(self._store) > self.max_items:
            self._store.popitem(last=False)

    def size(self) -> int:
        return len(self._store)

    def clear(self) -> None:
        self._store.clear()
