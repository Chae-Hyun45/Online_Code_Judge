"""Thread-safe in-memory TTL read cache protecting RDS MySQL during read spikes."""

import json
import threading
import time
from typing import Any, Dict, Optional, Tuple


class TTLCache:
    """Bounded in-memory cache-aside store for problem lists, leaderboards, and scoreboards."""

    def __init__(self, max_items: int = 256) -> None:
        self._max_items = int(max_items)
        self._lock = threading.Lock()
        self._items: Dict[str, Tuple[float, str]] = {}
        self._hits = 0
        self._misses = 0

    def get_json(self, key: str) -> Optional[Any]:
        now = time.monotonic()
        with self._lock:
            entry = self._items.get(key)
            if entry is not None:
                exp, raw = entry
                if exp > now:
                    self._hits += 1
                    return json.loads(raw)
                self._items.pop(key, None)
            self._misses += 1
            return None

    def set_json(self, key: str, value: Any, ttl_sec: float = 10.0) -> None:
        raw = json.dumps(value, ensure_ascii=False)
        now = time.monotonic()
        with self._lock:
            if len(self._items) >= self._max_items and key not in self._items:
                expired = [k for k, (exp, _) in self._items.items() if exp <= now]
                for k in expired:
                    self._items.pop(k, None)
                if len(self._items) >= self._max_items:
                    self._items.pop(next(iter(self._items)), None)
            self._items[key] = (now + float(ttl_sec), raw)

    def invalidate_prefix(self, prefix: str = "") -> None:
        with self._lock:
            if not prefix:
                self._items.clear()
            else:
                for k in [k for k in self._items if k.startswith(prefix)]:
                    self._items.pop(k, None)

    def clear(self) -> None:
        self.invalidate_prefix("")

    def snapshot(self) -> Dict[str, Any]:
        with self._lock:
            total = self._hits + self._misses
            now = time.monotonic()
            live = sum(1 for exp, _ in self._items.values() if exp > now)
            return {
                "mode": "memory",
                "entries": live,
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate_pct": round((self._hits / total) * 100.0, 1) if total > 0 else 0.0,
            }
