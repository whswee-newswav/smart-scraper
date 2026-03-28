"""Browser-based scraping engine using Playwright for JS-rendered pages."""

from __future__ import annotations

import logging
import time
from typing import Any

from smart_scraper.core.config import ScraperConfig
from smart_scraper.core.exceptions import EngineError
from smart_scraper.core.models import ScrapeResult
from smart_scraper.engines.base import BaseEngine

logger = logging.getLogger(__name__)


class PlaywrightEngine(BaseEngine):
    """Engine using Playwright for scraping JavaScript-rendered pages."""

    def __init__(self, config: ScraperConfig):
        super().__init__(config)
        self._playwright: Any = None
        self._browser: Any = None

    async def setup(self) -> None:
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            raise EngineError(
                "Playwright is not installed. Install with: pip install playwright && playwright install"
            )

        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(headless=True)
        logger.info("Playwright browser launched")

    async def teardown(self) -> None:
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        logger.info("Playwright browser closed")

    async def fetch(self, url: str, **kwargs: Any) -> ScrapeResult:
        if not self._browser:
            await self.setup()

        wait_until = kwargs.pop("wait_until", "networkidle")
        wait_for_selector = kwargs.pop("wait_for_selector", None)

        start = time.monotonic()
        page = await self._browser.new_page()
        try:
            response = await page.goto(
                url,
                wait_until=wait_until,
                timeout=int(self.timeout * 1000),
            )

            if wait_for_selector:
                await page.wait_for_selector(
                    wait_for_selector,
                    timeout=int(self.timeout * 1000),
                )

            content = await page.content()
            elapsed = (time.monotonic() - start) * 1000

            return ScrapeResult(
                url=url,
                status_code=response.status if response else 0,
                content=content,
                headers=dict(response.headers) if response else {},
                elapsed_ms=elapsed,
                engine="playwright",
            )
        except Exception as e:
            raise EngineError(f"Playwright fetch failed for {url}: {e}") from e
        finally:
            await page.close()
