"""XPath-based parser using lxml."""

from __future__ import annotations

from typing import Any

from smart_scraper.parsers.base import BaseParser


class XPathParser(BaseParser):
    """Extracts data using XPath expressions with lxml."""

    def parse(self, content: str, url: str = "") -> list[dict[str, Any]]:
        from lxml import html

        tree = html.fromstring(content)
        items: list[dict[str, Any]] = []

        item_xpath = self.selectors.get("item", "")
        if not item_xpath:
            result = self._extract_fields(tree, url)
            return [result] if result else []

        elements = tree.xpath(item_xpath)
        for element in elements:
            item = self._extract_fields(element, url)
            if item:
                items.append(item)

        return items

    def parse_single(self, content: str, url: str = "") -> dict[str, Any] | None:
        from lxml import html

        tree = html.fromstring(content)
        return self._extract_fields(tree, url)

    def _extract_fields(self, element: Any, url: str) -> dict[str, Any]:
        item: dict[str, Any] = {}

        for field_name, xpath in self.selectors.items():
            if field_name == "item":
                continue

            results = element.xpath(xpath)
            if results:
                if isinstance(results[0], str):
                    item[field_name] = results[0].strip()
                else:
                    item[field_name] = results[0].text_content().strip() if hasattr(results[0], "text_content") else str(results[0])
            else:
                item[field_name] = None

        if url:
            item["url"] = url

        return item
