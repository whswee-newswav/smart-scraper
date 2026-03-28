"""robots.txt parser and compliance checker."""

from __future__ import annotations

import logging
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

logger = logging.getLogger(__name__)


class RobotsChecker:
    """Checks robots.txt compliance before making requests."""

    def __init__(self, user_agent: str = "*"):
        self.user_agent = user_agent
        self._parsers: dict[str, RobotFileParser] = {}

    def _get_robots_url(self, url: str) -> str:
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    def _get_parser(self, url: str) -> RobotFileParser:
        robots_url = self._get_robots_url(url)
        if robots_url not in self._parsers:
            parser = RobotFileParser()
            parser.set_url(robots_url)
            try:
                parser.read()
            except Exception:
                logger.warning("Could not fetch robots.txt from %s", robots_url)
                parser.allow_all = True
            self._parsers[robots_url] = parser
        return self._parsers[robots_url]

    def is_allowed(self, url: str) -> bool:
        """Check if a URL is allowed by the site's robots.txt."""
        parser = self._get_parser(url)
        allowed = parser.can_fetch(self.user_agent, url)
        if not allowed:
            logger.info("Blocked by robots.txt: %s", url)
        return allowed

    def get_crawl_delay(self, url: str) -> float | None:
        """Get the crawl delay specified in robots.txt."""
        parser = self._get_parser(url)
        delay = parser.crawl_delay(self.user_agent)
        return float(delay) if delay is not None else None
