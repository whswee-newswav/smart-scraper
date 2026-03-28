"""Abstract base engine defining the fetch protocol."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from smart_scraper.core.config import ScraperConfig
from smart_scraper.core.models import ScrapeResult


class BaseEngine(ABC):
    """Abstract scraping engine.

    All engines implement the same async interface so the pipeline
    can swap engines without changing orchestration logic.
    """

    def __init__(self, config: ScraperConfig):
        self.config = config
        self.timeout = config.request_timeout

    async def setup(self) -> None:
        """Initialize engine resources (sessions, browsers)."""

    async def teardown(self) -> None:
        """Release engine resources."""

    @abstractmethod
    async def fetch(self, url: str, **kwargs: Any) -> ScrapeResult:
        """Fetch a URL and return the result."""
        ...

    async def __aenter__(self) -> BaseEngine:
        await self.setup()
        return self

    async def __aexit__(self, *exc: Any) -> None:
        await self.teardown()
