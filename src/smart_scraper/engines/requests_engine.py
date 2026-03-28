"""Synchronous scraping engine using requests + BeautifulSoup."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

import requests

from smart_scraper.core.config import ScraperConfig
from smart_scraper.core.exceptions import EngineError
from smart_scraper.core.models import ScrapeResult
from smart_scraper.engines.base import BaseEngine

logger = logging.getLogger(__name__)


class RequestsEngine(BaseEngine):
    """Engine using the requests library for synchronous HTTP fetching."""

    def __init__(self, config: ScraperConfig):
        super().__init__(config)
        self.session: requests.Session | None = None

    async def setup(self) -> None:
        self.session = requests.Session()
        self.session.headers.update(self.config.job.headers)

    async def teardown(self) -> None:
        if self.session:
            self.session.close()
            self.session = None

    async def fetch(self, url: str, **kwargs: Any) -> ScrapeResult:
        if not self.session:
            await self.setup()
            assert self.session is not None

        def _do_fetch() -> ScrapeResult:
            assert self.session is not None
            start = time.monotonic()
            try:
                response = self.session.get(
                    url,
                    timeout=self.timeout,
                    **kwargs,
                )
                elapsed = (time.monotonic() - start) * 1000

                return ScrapeResult(
                    url=url,
                    status_code=response.status_code,
                    content=response.text,
                    headers=dict(response.headers),
                    elapsed_ms=elapsed,
                    engine="requests",
                )
            except requests.RequestException as e:
                raise EngineError(f"Request failed for {url}: {e}") from e

        return await asyncio.to_thread(_do_fetch)
