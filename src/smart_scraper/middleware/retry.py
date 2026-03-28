"""Configurable retry handler with exponential backoff and jitter."""

from __future__ import annotations

import asyncio
import logging
import random
from collections.abc import Awaitable, Callable
from typing import Any

from smart_scraper.core.config import RetryConfig
from smart_scraper.core.exceptions import EngineError, RateLimitError, RetryExhaustedError
from smart_scraper.core.models import ScrapeResult

logger = logging.getLogger(__name__)

FetchFunc = Callable[..., Awaitable[ScrapeResult]]


class RetryHandler:
    """Retry failed requests with exponential backoff and jitter."""

    def __init__(self, config: RetryConfig):
        self.config = config

    def _should_retry_status(self, status_code: int) -> bool:
        return status_code in self.config.retry_on_status

    def _calculate_delay(self, attempt: int) -> float:
        delay = self.config.backoff_base * (2 ** attempt)
        delay = min(delay, self.config.backoff_max)
        jitter = random.uniform(0, delay * 0.5)
        return delay + jitter

    async def execute(
        self,
        fetch_func: FetchFunc,
        url: str,
        **kwargs: Any,
    ) -> ScrapeResult:
        """Execute a fetch with retry logic."""
        last_error: Exception | None = None

        for attempt in range(self.config.max_retries + 1):
            try:
                result = await fetch_func(url, **kwargs)

                if result.ok or not self._should_retry_status(result.status_code):
                    return result

                last_error = EngineError(
                    f"HTTP {result.status_code} for {url}"
                )
                logger.warning(
                    "Retryable status %d for %s (attempt %d/%d)",
                    result.status_code,
                    url,
                    attempt + 1,
                    self.config.max_retries + 1,
                )

            except RateLimitError as e:
                last_error = e
                if e.retry_after:
                    await asyncio.sleep(e.retry_after)
                    continue

            except EngineError as e:
                last_error = e
                logger.warning(
                    "Engine error for %s (attempt %d/%d): %s",
                    url,
                    attempt + 1,
                    self.config.max_retries + 1,
                    e,
                )

            if attempt < self.config.max_retries:
                delay = self._calculate_delay(attempt)
                logger.info("Retrying in %.1fs...", delay)
                await asyncio.sleep(delay)

        raise RetryExhaustedError(
            f"All {self.config.max_retries + 1} attempts failed for {url}",
            attempts=self.config.max_retries + 1,
            last_error=last_error,
        )
