"""Browser-based scraping engine using Selenium WebDriver."""

from __future__ import annotations

import asyncio
import logging
import time
from typing import Any

from smart_scraper.core.config import ScraperConfig
from smart_scraper.core.exceptions import EngineError
from smart_scraper.core.models import ScrapeResult
from smart_scraper.engines.base import BaseEngine

logger = logging.getLogger(__name__)


class SeleniumEngine(BaseEngine):
    """Engine using Selenium for browser-based scraping."""

    def __init__(self, config: ScraperConfig):
        super().__init__(config)
        self._driver: Any = None

    async def setup(self) -> None:
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
        except ImportError:
            raise EngineError(
                "Selenium is not installed. Install with: pip install selenium"
            )

        def _create_driver() -> Any:
            options = Options()
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            return webdriver.Chrome(options=options)

        self._driver = await asyncio.to_thread(_create_driver)
        logger.info("Selenium WebDriver initialized")

    async def teardown(self) -> None:
        if self._driver:
            await asyncio.to_thread(self._driver.quit)
            self._driver = None
            logger.info("Selenium WebDriver closed")

    async def fetch(self, url: str, **kwargs: Any) -> ScrapeResult:
        if not self._driver:
            await self.setup()

        def _do_fetch() -> ScrapeResult:
            start = time.monotonic()
            try:
                self._driver.set_page_load_timeout(self.timeout)
                self._driver.get(url)
                content = self._driver.page_source
                elapsed = (time.monotonic() - start) * 1000

                return ScrapeResult(
                    url=url,
                    status_code=200,  # Selenium doesn't expose status codes
                    content=content,
                    headers={},
                    elapsed_ms=elapsed,
                    engine="selenium",
                )
            except Exception as e:
                raise EngineError(f"Selenium fetch failed for {url}: {e}") from e

        return await asyncio.to_thread(_do_fetch)
