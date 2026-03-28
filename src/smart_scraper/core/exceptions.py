"""Custom exception hierarchy for Smart Scraper."""


class ScraperError(Exception):
    """Base exception for all scraper errors."""


class ConfigError(ScraperError):
    """Invalid or missing configuration."""


class EngineError(ScraperError):
    """Error within a scraping engine."""


class RateLimitError(ScraperError):
    """Request was rate-limited by the target server."""

    def __init__(self, message: str = "Rate limited", retry_after: float | None = None):
        super().__init__(message)
        self.retry_after = retry_after


class ProxyError(ScraperError):
    """Proxy connection or authentication failure."""


class ParseError(ScraperError):
    """Failed to parse response content."""


class ExportError(ScraperError):
    """Failed to export scraped data."""


class RetryExhaustedError(ScraperError):
    """All retry attempts have been exhausted."""

    def __init__(self, message: str, attempts: int, last_error: Exception | None = None):
        super().__init__(message)
        self.attempts = attempts
        self.last_error = last_error
