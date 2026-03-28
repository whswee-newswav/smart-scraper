"""JSON exporter supporting both JSON array and JSON Lines formats."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import IO, Any

from smart_scraper.exporters.base import BaseExporter

logger = logging.getLogger(__name__)


class JSONExporter(BaseExporter):
    """Exports scraped data to JSON format."""

    def __init__(self, output_path: str, **kwargs: str):
        super().__init__(output_path)
        self.jsonlines = kwargs.get("jsonlines", "false").lower() == "true"
        self._file: IO[str] | None = None
        self._items: list[dict[str, Any]] = []
        self._count = 0

    def open(self) -> None:
        Path(self.output_path).parent.mkdir(parents=True, exist_ok=True)
        self._file = open(self.output_path, "w", encoding="utf-8")
        self._items = []
        self._count = 0
        logger.info("JSON export opened: %s", self.output_path)

    def write_item(self, item: dict[str, Any]) -> None:
        if not self._file:
            raise RuntimeError("Exporter not opened")

        if self.jsonlines:
            self._file.write(json.dumps(item, ensure_ascii=False, default=str) + "\n")
        else:
            self._items.append(item)
        self._count += 1

    def close(self) -> None:
        if self._file:
            if not self.jsonlines:
                json.dump(self._items, self._file, indent=2, ensure_ascii=False, default=str)
            self._file.close()
            self._file = None
            logger.info("JSON export closed: %d items written to %s", self._count, self.output_path)

    @property
    def item_count(self) -> int:
        return self._count
