
import math
import time

from collections import defaultdict, deque
from threading import Lock

from fastapi import HTTPException, status

from app.config import settings


class RateLimiter:
    def __init__(self, limit: int, window: int = 60):
        self.limit = limit
        self.window = window

        self.requests: dict[str, deque[float]] = defaultdict(deque)
        self.lock = Lock()

    def check(self, key: str) -> None:
        with self.lock:
            now = time.monotonic()
            timestamps = self.requests[key]

            while (
                timestamps
                and now - timestamps[0] >= self.window
            ):
                timestamps.popleft()

            if len(timestamps) >= self.limit:
                retry_after = max(
                    1,
                    math.ceil(
                        self.window - (now - timestamps[0])
                    ),
                )

                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded",
                    headers={
                        "Retry-After": str(retry_after)
                    },
                )

            timestamps.append(now)


rate_limiter = RateLimiter(
    limit=settings.rate_limit_per_minute,
    window=60,
)
