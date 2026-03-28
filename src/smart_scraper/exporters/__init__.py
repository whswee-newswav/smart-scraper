"""Exporter registry for outputting scraped data."""

from __future__ import annotations

from smart_scraper.exporters.base import BaseExporter
from smart_scraper.exporters.csv_exporter import CSVExporter
from smart_scraper.exporters.json_exporter import JSONExporter
from smart_scraper.exporters.sqlite_exporter import SQLiteExporter

_EXPORTER_REGISTRY: dict[str, type[BaseExporter]] = {
    "csv": CSVExporter,
    "json": JSONExporter,
    "sqlite": SQLiteExporter,
}


def get_exporter(name: str, output_path: str, **kwargs: str) -> BaseExporter:
    if name not in _EXPORTER_REGISTRY:
        available = ", ".join(sorted(_EXPORTER_REGISTRY.keys()))
        raise ValueError(f"Unknown exporter '{name}'. Available: {available}")
    return _EXPORTER_REGISTRY[name](output_path, **kwargs)


__all__ = ["BaseExporter", "CSVExporter", "JSONExporter", "SQLiteExporter", "get_exporter"]
