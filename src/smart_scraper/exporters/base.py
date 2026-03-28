"""Abstract base exporter."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseExporter(ABC):
    """Base class for data exporters."""

    def __init__(self, output_path: str, **kwargs: str):
        self.output_path = output_path

    @abstractmethod
    def open(self) -> None:
        """Initialize the export target."""
        ...

    @abstractmethod
    def write_item(self, item: dict[str, Any]) -> None:
        """Write a single item."""
        ...

    def write_batch(self, items: list[dict[str, Any]]) -> None:
        """Write a batch of items."""
        for item in items:
            self.write_item(item)

    @abstractmethod
    def close(self) -> None:
        """Finalize and close the export target."""
        ...

    @property
    @abstractmethod
    def item_count(self) -> int:
        """Number of items written so far."""
        ...

    def __enter__(self) -> BaseExporter:
        self.open()
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
