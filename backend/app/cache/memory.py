from __future__ import annotations

import time
from dataclasses import dataclass
from threading import Lock
from typing import Any


@dataclass
class CacheEntry:
    value: Any
    stored_at: float
    ttl: float

    @property
    def age(self) -> float:
        return time.time() - self.stored_at

    @property
    def expired(self) -> bool:
        return self.age > self.ttl


class MemoryCache:
    def __init__(self) -> None:
        self._data: dict[str, CacheEntry] = {}
        self._lock = Lock()

    def get(self, key: str) -> CacheEntry | None:
        with self._lock:
            entry = self._data.get(key)
            if not entry:
                return None
            if entry.expired:
                del self._data[key]
                return None
            return entry

    def set(self, key: str, value: Any, ttl: float) -> CacheEntry:
        entry = CacheEntry(value=value, stored_at=time.time(), ttl=ttl)
        with self._lock:
            self._data[key] = entry
        return entry

    def clear(self) -> None:
        with self._lock:
            self._data.clear()
