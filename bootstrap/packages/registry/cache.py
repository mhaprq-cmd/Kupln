"""In-memory cache for Kupln registry metadata."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass
from typing import Generic, TypeVar


T = TypeVar("T")


@dataclass(frozen=True)
class _CacheEntry(Generic[T]):
    value: T
    expires_at: float


class RegistryCache(Generic[T]):
    """Thread-safe, in-memory cache with a configurable TTL."""

    def __init__(self, ttl_seconds: float = 300.0) -> None:
        if ttl_seconds <= 0:
            raise ValueError("Cache TTL must be greater than zero.")

        self._ttl_seconds = ttl_seconds
        self._entries: dict[str, _CacheEntry[T]] = {}
        self._lock = threading.RLock()

    def get(self, key: str) -> T | None:
        """Return a cached value, or None if it is missing or expired."""
        with self._lock:
            entry = self._entries.get(key)

            if entry is None:
                return None

            if time.monotonic() >= entry.expires_at:
                del self._entries[key]
                return None

            return entry.value

    def set(self, key: str, value: T) -> None:
        """Store a value until its TTL expires."""
        if not isinstance(key, str) or not key:
            raise ValueError("Cache key must not be empty.")

        with self._lock:
            self._entries[key] = _CacheEntry(
                value=value,
                expires_at=time.monotonic() + self._ttl_seconds,
            )

    def invalidate(self, key: str) -> bool:
        """Remove one cached entry; return whether it existed."""
        with self._lock:
            return self._entries.pop(key, None) is not None

    def clear(self) -> None:
        """Remove all cached entries."""
        with self._lock:
            self._entries.clear()

    def __len__(self) -> int:
        """Return the number of currently unexpired entries."""
        with self._lock:
            now = time.monotonic()
            expired = [
                key
                for key, entry in self._entries.items()
                if now >= entry.expires_at
            ]

            for key in expired:
                del self._entries[key]

            return len(self._entries)
      
