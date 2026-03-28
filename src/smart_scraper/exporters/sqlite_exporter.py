"""SQLite exporter with auto-schema generation."""

from __future__ import annotations

import logging
import sqlite3
from pathlib import Path
from typing import Any

from smart_scraper.exporters.base import BaseExporter

logger = logging.getLogger(__name__)


class SQLiteExporter(BaseExporter):
    """Exports scraped data to a SQLite database with auto-generated schema."""

    def __init__(self, output_path: str, **kwargs: str):
        super().__init__(output_path)
        self.table_name = kwargs.get("table_name", "scraped_items")
        self._conn: sqlite3.Connection | None = None
        self._columns: list[str] | None = None
        self._count = 0

    def open(self) -> None:
        Path(self.output_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.output_path)
        self._count = 0
        logger.info("SQLite export opened: %s", self.output_path)

    def _ensure_table(self, item: dict[str, Any]) -> None:
        """Create the table if it doesn't exist, inferring schema from the first item."""
        if self._columns is not None:
            return

        assert self._conn is not None
        self._columns = list(item.keys())
        col_defs = ", ".join(f'"{col}" TEXT' for col in self._columns)
        create_sql = f'CREATE TABLE IF NOT EXISTS "{self.table_name}" (id INTEGER PRIMARY KEY AUTOINCREMENT, {col_defs})'
        self._conn.execute(create_sql)
        self._conn.commit()
        logger.debug("Created table '%s' with columns: %s", self.table_name, self._columns)

    def write_item(self, item: dict[str, Any]) -> None:
        if not self._conn:
            raise RuntimeError("Exporter not opened")

        self._ensure_table(item)
        assert self._columns is not None

        placeholders = ", ".join("?" for _ in self._columns)
        col_names = ", ".join(f'"{c}"' for c in self._columns)
        values = [str(item.get(col, "")) for col in self._columns]

        self._conn.execute(
            f'INSERT INTO "{self.table_name}" ({col_names}) VALUES ({placeholders})',
            values,
        )
        self._count += 1

        if self._count % 100 == 0:
            self._conn.commit()

    def close(self) -> None:
        if self._conn:
            self._conn.commit()
            self._conn.close()
            self._conn = None
            logger.info("SQLite export closed: %d items written to %s", self._count, self.output_path)

    @property
    def item_count(self) -> int:
        return self._count
