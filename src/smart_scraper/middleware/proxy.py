"""Proxy pool manager with rotation strategies."""

from __future__ import annotations

import logging
import random
from collections import Counter

from smart_scraper.core.config import ProxyConfig
from smart_scraper.core.exceptions import ProxyError

logger = logging.getLogger(__name__)


class ProxyRotator:
    """Manages a pool of proxies with configurable rotation strategies."""

    def __init__(self, config: ProxyConfig):
        self.config = config
        self._proxies = list(config.proxies)
        self._index = 0
        self._usage_count: Counter[str] = Counter()
        self._failed: set[str] = set()

        if config.enabled and not self._proxies:
            raise ProxyError("Proxy rotation enabled but no proxies configured")

    @property
    def available_proxies(self) -> list[str]:
        return [p for p in self._proxies if p not in self._failed]

    def get_next(self) -> str | None:
        """Get the next proxy URL based on the rotation strategy."""
        if not self.config.enabled:
            return None

        available = self.available_proxies
        if not available:
            raise ProxyError("No available proxies remaining")

        strategy = self.config.rotation_strategy

        if strategy == "round_robin":
            proxy = available[self._index % len(available)]
            self._index += 1
        elif strategy == "random":
            proxy = random.choice(available)
        elif strategy == "least_used":
            proxy = min(available, key=lambda p: self._usage_count[p])
        else:
            raise ProxyError(f"Unknown rotation strategy: {strategy}")

        self._usage_count[proxy] += 1
        logger.debug("Using proxy: %s (strategy: %s)", proxy, strategy)
        return proxy

    def mark_failed(self, proxy: str) -> None:
        """Mark a proxy as failed and remove it from rotation."""
        self._failed.add(proxy)
        logger.warning("Proxy marked as failed: %s (%d remaining)", proxy, len(self.available_proxies))

    def reset(self) -> None:
        """Reset all proxy states."""
        self._failed.clear()
        self._usage_count.clear()
        self._index = 0
