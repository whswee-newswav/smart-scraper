"""Token-bucket rate limiter with per-domain tracking."""

from __future__ import annotations

import asyncio
import logging
import time
from urllib.parse import urlparse

from smart_scraper.core.config import RateLimitConfig

logger = logging.getLogger(__name__)


class TokenBucket:
    """A token bucket for rate limiting."""

    def __init__(self, rate: float, burst: int):
        self.rate = rate
        self.burst = burst
        self.tokens = float(burst)
        self.last_refill = time.monotonic()
        self._lock = asyncio.Lock()

    async def acquire(self) -> float:
        """Acquire a token, returning the wait time in seconds."""
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self.last_refill
            self.tokens = min(self.burst, self.tokens + elapsed * self.rate)
            self.last_refill = now

            if self.tokens >= 1.0:
                self.tokens -= 1.0
                return 0.0

            wait_time = (1.0 - self.tokens) / self.rate
            self.tokens = 0.0
            return wait_time


class RateLimiter:
    """Rate limiter with optional per-domain tracking."""

    def __init__(self, config: RateLimitConfig):
        self.config = config
        self._global_bucket = TokenBucket(config.requests_per_second, config.burst_size)
        self._domain_buckets: dict[str, TokenBucket] = {}

    def _get_domain(self, url: str) -> str:
        return urlparse(url).netloc

    def _get_bucket(self, url: str) -> TokenBucket:
        if not self.config.per_domain:
            return self._global_bucket

        domain = self._get_domain(url)
        if domain not in self._domain_buckets:
            self._domain_buckets[domain] = TokenBucket(
                self.config.requests_per_second,
                self.config.burst_size,
            )
        return self._domain_buckets[domain]

    async def acquire(self, url: str) -> None:
        """Wait until a request to this URL is allowed."""
        bucket = self._get_bucket(url)
        wait_time = await bucket.acquire()
        if wait_time > 0:
            logger.debug("Rate limited: waiting %.2fs for %s", wait_time, url)
            await asyncio.sleep(wait_time)
