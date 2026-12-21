from collections import defaultdict, deque
import os
import threading
import time
from typing import Deque, Dict

from fastapi import HTTPException, Request, status


class SlidingWindowRateLimiter:
    def __init__(self) -> None:
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def check(self, key: str, max_requests: int, window_seconds: int) -> None:
        if os.getenv("DISABLE_RATE_LIMIT_FOR_TESTS") == "1":
            return
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= max_requests:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please wait a moment and try again.",
                )
            q.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


rate_limiter = SlidingWindowRateLimiter()


def rate_limit_dependency(bucket: str, max_requests: int, window_seconds: int):
    def _dep(request: Request) -> None:
        client_host = request.client.host if request.client else "unknown"
        rate_limiter.check(f"{bucket}:{client_host}", max_requests, window_seconds)

    return _dep
