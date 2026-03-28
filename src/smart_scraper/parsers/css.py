"""CSS selector-based parser using BeautifulSoup."""

from __future__ import annotations

from typing import Any

from bs4 import BeautifulSoup

from smart_scraper.parsers.base import BaseParser


class CSSParser(BaseParser):
    """Extracts data using CSS selectors with BeautifulSoup."""

    def parse(self, content: str, url: str = "") -> list[dict[str, Any]]:
        soup = BeautifulSoup(content, "html.parser")
        items: list[dict[str, Any]] = []

        # The "item" selector identifies repeating elements
        item_selector = self.selectors.get("item", "")
        if not item_selector:
            # If no item selector, parse as single item
            result = self._extract_fields(soup, url)
            return [result] if result else []

        elements = soup.select(item_selector)
        for element in elements:
            item = self._extract_fields(element, url)
            if item:
                items.append(item)

        return items

    def parse_single(self, content: str, url: str = "") -> dict[str, Any] | None:
        soup = BeautifulSoup(content, "html.parser")
        return self._extract_fields(soup, url)

    def _extract_fields(self, element: Any, url: str) -> dict[str, Any]:
        """Extract fields from an element using field selectors."""
        item: dict[str, Any] = {}

        for field_name, selector in self.selectors.items():
            if field_name == "item":
                continue

            # Support attribute extraction with @attr syntax
            attr = None
            if "::" in selector:
                selector, attr = selector.rsplit("::", 1)

            found = element.select_one(selector)
            if found:
                if attr:
                    item[field_name] = found.get(attr, "")
                else:
                    item[field_name] = found.get_text(strip=True)
            else:
                item[field_name] = None

        if url:
            item["url"] = url

        return item
