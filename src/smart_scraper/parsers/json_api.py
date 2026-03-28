"""JSON API response parser for REST endpoints."""

from __future__ import annotations

import json
from typing import Any

from smart_scraper.core.exceptions import ParseError
from smart_scraper.parsers.base import BaseParser


class JsonApiParser(BaseParser):
    """Parses JSON API responses using dot-notation field mappings."""

    def parse(self, content: str, url: str = "") -> list[dict[str, Any]]:
        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            raise ParseError(f"Invalid JSON response: {e}") from e

        # Navigate to the items array using the "item" path
        items_path = self.selectors.get("item", "")
        if items_path:
            data = self._navigate(data, items_path)

        if isinstance(data, list):
            return [self._extract_fields(item, url) for item in data]
        elif isinstance(data, dict):
            return [self._extract_fields(data, url)]
        return []

    def parse_single(self, content: str, url: str = "") -> dict[str, Any] | None:
        items = self.parse(content, url)
        return items[0] if items else None

    def _navigate(self, data: Any, path: str) -> Any:
        """Navigate a nested dict/list using dot notation."""
        for key in path.split("."):
            if isinstance(data, dict):
                data = data.get(key)
            elif isinstance(data, list) and key.isdigit():
                data = data[int(key)]
            else:
                return None
            if data is None:
                return None
        return data

    def _extract_fields(self, data: Any, url: str) -> dict[str, Any]:
        if not isinstance(data, dict):
            return {"value": data, "url": url} if url else {"value": data}

        item: dict[str, Any] = {}
        for field_name, path in self.selectors.items():
            if field_name == "item":
                continue
            item[field_name] = self._navigate(data, path)

        if url:
            item["url"] = url

        return item
