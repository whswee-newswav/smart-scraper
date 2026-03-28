"""Abstract base parser."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class BaseParser(ABC):
    """Base class for content parsers."""

    def __init__(self, selectors: dict[str, str]):
        self.selectors = selectors

    @abstractmethod
    def parse(self, content: str, url: str = "") -> list[dict[str, Any]]:
        """Parse content into a list of item dictionaries."""
        ...

    @abstractmethod
    def parse_single(self, content: str, url: str = "") -> dict[str, Any] | None:
        """Parse content expecting a single item."""
        ...
