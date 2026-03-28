"""Domain models for Smart Scraper."""

from __future__ import annotations

import time
from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class ScrapedItem:
    """Base class for all scraped data items."""

    url: str = ""
    scraped_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def fields(self) -> list[str]:
        return list(self.to_dict().keys())


@dataclass
class ScrapeResult:
    """Result of a single page scrape."""

    url: str
    status_code: int
    content: str
    headers: dict[str, str] = field(default_factory=dict)
    elapsed_ms: float = 0.0
    engine: str = ""
    from_cache: bool = False

    @property
    def ok(self) -> bool:
        return 200 <= self.status_code < 400


@dataclass
class ProxyInfo:
    """Proxy server configuration."""

    host: str
    port: int
    protocol: str = "http"
    username: str | None = None
    password: str | None = None

    @property
    def url(self) -> str:
        auth = f"{self.username}:{self.password}@" if self.username else ""
        return f"{self.protocol}://{auth}{self.host}:{self.port}"


@dataclass
class ScrapeJob:
    """A complete scraping job definition."""

    name: str
    urls: list[str]
    engine: str = "requests"
    parser: str = "css"
    export_format: str = "json"
    output_path: str = "output"
    selectors: dict[str, str] = field(default_factory=dict)
    pagination: dict[str, Any] | None = None
    max_pages: int = 10
    headers: dict[str, str] = field(default_factory=dict)


@dataclass
class ScrapeStats:
    """Statistics for a completed scrape job."""

    total_urls: int = 0
    successful: int = 0
    failed: int = 0
    items_scraped: int = 0
    total_time_ms: float = 0.0
    avg_response_ms: float = 0.0
    retries: int = 0
    cache_hits: int = 0

    @property
    def success_rate(self) -> float:
        if self.total_urls == 0:
            return 0.0
        return (self.successful / self.total_urls) * 100
