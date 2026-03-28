"""Abstract base scraper defining the scraping lifecycle."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

from smart_scraper.core.config import ScraperConfig
from smart_scraper.core.models import ScrapedItem, ScrapeResult

logger = logging.getLogger(__name__)


class BaseScraper(ABC):
    """Abstract base class for all scrapers.

    Subclasses implement the scraping lifecycle:
        setup() -> get_urls() -> parse(result) -> transform(items) -> teardown()
    """

    def __init__(self, config: ScraperConfig):
        self.config = config
        self.name = config.job.name

    async def setup(self) -> None:
        """Initialize resources (sessions, browsers, etc.)."""

    async def teardown(self) -> None:
        """Clean up resources."""

    def get_urls(self) -> list[str]:
        """Return the list of URLs to scrape."""
        return self.config.job.urls

    @abstractmethod
    def parse(self, result: ScrapeResult) -> list[ScrapedItem]:
        """Parse a scrape result into structured items."""
        ...

    def transform(self, items: list[ScrapedItem]) -> list[ScrapedItem]:
        """Optional post-processing hook for scraped items."""
        return items

    def get_next_page_url(self, result: ScrapeResult, current_page: int) -> str | None:
        """Return the next page URL for pagination, or None to stop."""
        return None

    def should_follow(self, url: str) -> bool:
        """Filter predicate for discovered URLs."""
        return True

    def get_request_kwargs(self, url: str) -> dict[str, Any]:
        """Return extra kwargs to pass to the engine for a given URL."""
        return {}
