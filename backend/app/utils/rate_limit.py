"""Rate limit mínimo en memoria para el login.

shortcut: un solo proceso; con varias réplicas cada una lleva su propio contador.
"""
from collections import deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException

WINDOW_SECONDS = 60.0
MAX_ATTEMPTS = 10
MAX_BUCKETS = 1024

_buckets: dict[str, deque[float]] = {}
_lock = Lock()


def _get_bucket(key: str, now: float) -> deque[float]:
    bucket = _buckets.get(key)
    if bucket is None:
        if len(_buckets) >= MAX_BUCKETS:
            oldest = min(
                _buckets,
                key=lambda item: _buckets[item][-1] if _buckets[item] else 0.0,
            )
            _buckets.pop(oldest, None)
        bucket = deque()
        _buckets[key] = bucket
    while bucket and now - bucket[0] > WINDOW_SECONDS:
        bucket.popleft()
    return bucket


def check_login_rate_limit(key: str) -> None:
    now = monotonic()
    with _lock:
        bucket = _get_bucket(key, now)
        if len(bucket) >= MAX_ATTEMPTS:
            raise HTTPException(
                status_code=429,
                detail="Demasiados intentos de inicio de sesión. Esperá un minuto.",
            )


def record_login_failure(key: str) -> None:
    now = monotonic()
    with _lock:
        _get_bucket(key, now).append(now)


def reset_login_rate_limit() -> None:
    with _lock:
        _buckets.clear()
