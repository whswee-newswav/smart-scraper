"""Scraping engine registry."""

from __future__ import annotations

from typing import TYPE_CHECKING

from smart_scraper.engines.base import BaseEngine

if TYPE_CHECKING:
    from smart_scraper.core.config import ScraperConfig

_ENGINE_REGISTRY: dict[str, type[BaseEngine]] = {}


def register_engine(name: str, engine_cls: type[BaseEngine]) -> None:
    _ENGINE_REGISTRY[name] = engine_cls


def get_engine(name: str, config: ScraperConfig) -> BaseEngine:
    """Create an engine instance by name."""
    if name not in _ENGINE_REGISTRY:
        _load_builtin_engines()

    if name not in _ENGINE_REGISTRY:
        available = ", ".join(sorted(_ENGINE_REGISTRY.keys()))
        raise ValueError(f"Unknown engine '{name}'. Available: {available}")

    return _ENGINE_REGISTRY[name](config)


def _load_builtin_engines() -> None:
    from smart_scraper.engines.requests_engine import RequestsEngine
    from smart_scraper.engines.aiohttp_engine import AiohttpEngine

    register_engine("requests", RequestsEngine)
    register_engine("aiohttp", AiohttpEngine)

    try:
        from smart_scraper.engines.playwright_engine import PlaywrightEngine
        register_engine("playwright", PlaywrightEngine)
    except ImportError:
        pass

    try:
        from smart_scraper.engines.selenium_engine import SeleniumEngine
        register_engine("selenium", SeleniumEngine)
    except ImportError:
        pass


__all__ = ["BaseEngine", "get_engine", "register_engine"]
