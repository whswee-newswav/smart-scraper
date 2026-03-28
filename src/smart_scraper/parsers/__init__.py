"""Parser registry for extracting structured data from HTML/JSON responses."""

from __future__ import annotations

from smart_scraper.parsers.base import BaseParser
from smart_scraper.parsers.css import CSSParser
from smart_scraper.parsers.xpath import XPathParser
from smart_scraper.parsers.json_api import JsonApiParser

_PARSER_REGISTRY: dict[str, type[BaseParser]] = {
    "css": CSSParser,
    "xpath": XPathParser,
    "json": JsonApiParser,
}


def get_parser(name: str, selectors: dict[str, str]) -> BaseParser:
    if name not in _PARSER_REGISTRY:
        available = ", ".join(sorted(_PARSER_REGISTRY.keys()))
        raise ValueError(f"Unknown parser '{name}'. Available: {available}")
    return _PARSER_REGISTRY[name](selectors)


__all__ = ["BaseParser", "CSSParser", "XPathParser", "JsonApiParser", "get_parser"]
