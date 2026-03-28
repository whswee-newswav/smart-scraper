"""Smart Scraper - A production-ready Python web scraping framework."""

__version__ = "1.0.0"
__author__ = "Smart Scraper Contributors"

from smart_scraper.core.base import BaseScraper
from smart_scraper.core.config import ScraperConfig
from smart_scraper.core.models import ScrapedItem, ScrapeResult
from smart_scraper.core.pipeline import ScrapePipeline

__all__ = [
    "BaseScraper",
    "ScraperConfig",
    "ScrapedItem",
    "ScrapeResult",
    "ScrapePipeline",
]
