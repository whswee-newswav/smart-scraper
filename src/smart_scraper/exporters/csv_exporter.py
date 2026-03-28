"""CSV exporter with configurable delimiter and quoting."""

from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import IO, Any

from smart_scraper.exporters.base import BaseExporter

logger = logging.getLogger(__name__)


class CSVExporter(BaseExporter):
    """Exports scraped data to CSV format."""

    def __init__(self, output_path: str, **kwargs: str):
        super().__init__(output_path)
        self.delimiter = kwargs.get("delimiter", ",")
        self._file: IO[str] | None = None
        self._writer: csv.DictWriter | None = None  # type: ignore[type-arg]
        self._fields: list[str] | None = None
        self._count = 0

    def open(self) -> None:
        Path(self.output_path).parent.mkdir(parents=True, exist_ok=True)
        self._file = open(self.output_path, "w", newline="", encoding="utf-8")
        self._count = 0
        logger.info("CSV export opened: %s", self.output_path)

    def write_item(self, item: dict[str, Any]) -> None:
        if not self._file:
            raise RuntimeError("Exporter not opened")

        if self._writer is None:
            self._fields = list(item.keys())
            self._writer = csv.DictWriter(
                self._file,
                fieldnames=self._fields,
                delimiter=self.delimiter,
                extrasaction="ignore",
            )
            self._writer.writeheader()

        self._writer.writerow(item)
        self._count += 1

    def close(self) -> None:
        if self._file:
            self._file.close()
            self._file = None
            logger.info("CSV export closed: %d items written to %s", self._count, self.output_path)

    @property
    def item_count(self) -> int:
        return self._count
