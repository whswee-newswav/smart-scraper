"""Async scraping engine using aiohttp for high-throughput concurrent fetching."""

from __future__ import annotations

import logging
import time
from typing import Any

import aiohttp

from smart_scraper.core.config import ScraperConfig
from smart_scraper.core.exceptions import EngineError
from smart_scraper.core.models import ScrapeResult
from smart_scraper.engines.base import BaseEngine

logger = logging.getLogger(__name__)


class AiohttpEngine(BaseEngine):
    """High-performance async engine using aiohttp."""

    def __init__(self, config: ScraperConfig):
        super().__init__(config)
        self.session: aiohttp.ClientSession | None = None

    async def setup(self) -> None:
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        connector = aiohttp.TCPConnector(
            limit=self.config.concurrent_requests,
            limit_per_host=max(1, self.config.concurrent_requests // 2),
        )
        self.session = aiohttp.ClientSession(
            timeout=timeout,
            connector=connector,
            headers=self.config.job.headers,
        )

    async def teardown(self) -> None:
        if self.session:
            await self.session.close()
            self.session = None

    async def fetch(self, url: str, **kwargs: Any) -> ScrapeResult:
        if not self.session:
            await self.setup()
            assert self.session is not None

        start = time.monotonic()
        try:
            async with self.session.get(url, **kwargs) as response:
                content = await response.text()
                elapsed = (time.monotonic() - start) * 1000

                return ScrapeResult(
                    url=url,
                    status_code=response.status,
                    content=content,
                    headers=dict(response.headers),
                    elapsed_ms=elapsed,
                    engine="aiohttp",
                )
        except aiohttp.ClientError as e:
            raise EngineError(f"aiohttp request failed for {url}: {e}") from e
