"""Configuration management with YAML loading and validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from smart_scraper.core.exceptions import ConfigError
from smart_scraper.core.models import ScrapeJob


@dataclass
class RateLimitConfig:
    requests_per_second: float = 2.0
    burst_size: int = 5
    per_domain: bool = True


@dataclass
class RetryConfig:
    max_retries: int = 3
    backoff_base: float = 1.0
    backoff_max: float = 60.0
    retry_on_status: list[int] = field(default_factory=lambda: [429, 500, 502, 503, 504])


@dataclass
class ProxyConfig:
    enabled: bool = False
    rotation_strategy: str = "round_robin"  # round_robin, random, least_used
    proxies: list[str] = field(default_factory=list)


@dataclass
class HeadersConfig:
    rotate_user_agent: bool = True
    custom_headers: dict[str, str] = field(default_factory=dict)


@dataclass
class CacheConfig:
    enabled: bool = False
    ttl_seconds: int = 3600
    directory: str = ".cache/smart_scraper"


@dataclass
class ScraperConfig:
    """Top-level configuration for a scraping job."""

    job: ScrapeJob
    rate_limit: RateLimitConfig = field(default_factory=RateLimitConfig)
    retry: RetryConfig = field(default_factory=RetryConfig)
    proxy: ProxyConfig = field(default_factory=ProxyConfig)
    headers: HeadersConfig = field(default_factory=HeadersConfig)
    cache: CacheConfig = field(default_factory=CacheConfig)
    log_level: str = "INFO"
    respect_robots_txt: bool = True
    concurrent_requests: int = 5
    request_timeout: float = 30.0

    @classmethod
    def from_yaml(cls, path: str | Path) -> ScraperConfig:
        """Load configuration from a YAML file, merged with defaults."""
        path = Path(path)
        if not path.exists():
            raise ConfigError(f"Config file not found: {path}")

        with open(path) as f:
            raw = yaml.safe_load(f)

        if not isinstance(raw, dict):
            raise ConfigError(f"Config file must be a YAML mapping: {path}")

        return cls._from_dict(raw)

    @classmethod
    def _from_dict(cls, data: dict[str, Any]) -> ScraperConfig:
        job_data = data.get("job")
        if not job_data:
            raise ConfigError("Config must include a 'job' section")

        if not job_data.get("urls") and not job_data.get("name"):
            raise ConfigError("Job must include 'name' and 'urls'")

        job = ScrapeJob(
            name=job_data.get("name", "unnamed"),
            urls=job_data.get("urls", []),
            engine=job_data.get("engine", "requests"),
            parser=job_data.get("parser", "css"),
            export_format=job_data.get("export_format", "json"),
            output_path=job_data.get("output_path", "output"),
            selectors=job_data.get("selectors", {}),
            pagination=job_data.get("pagination"),
            max_pages=job_data.get("max_pages", 10),
            headers=job_data.get("headers", {}),
        )

        rate_data = data.get("rate_limit", {})
        rate_limit = RateLimitConfig(
            requests_per_second=rate_data.get("requests_per_second", 2.0),
            burst_size=rate_data.get("burst_size", 5),
            per_domain=rate_data.get("per_domain", True),
        )

        retry_data = data.get("retry", {})
        retry = RetryConfig(
            max_retries=retry_data.get("max_retries", 3),
            backoff_base=retry_data.get("backoff_base", 1.0),
            backoff_max=retry_data.get("backoff_max", 60.0),
            retry_on_status=retry_data.get("retry_on_status", [429, 500, 502, 503, 504]),
        )

        proxy_data = data.get("proxy", {})
        proxy = ProxyConfig(
            enabled=proxy_data.get("enabled", False),
            rotation_strategy=proxy_data.get("rotation_strategy", "round_robin"),
            proxies=proxy_data.get("proxies", []),
        )

        headers_data = data.get("headers", {})
        headers = HeadersConfig(
            rotate_user_agent=headers_data.get("rotate_user_agent", True),
            custom_headers=headers_data.get("custom_headers", {}),
        )

        cache_data = data.get("cache", {})
        cache = CacheConfig(
            enabled=cache_data.get("enabled", False),
            ttl_seconds=cache_data.get("ttl_seconds", 3600),
            directory=cache_data.get("directory", ".cache/smart_scraper"),
        )

        return cls(
            job=job,
            rate_limit=rate_limit,
            retry=retry,
            proxy=proxy,
            headers=headers,
            cache=cache,
            log_level=data.get("log_level", "INFO"),
            respect_robots_txt=data.get("respect_robots_txt", True),
            concurrent_requests=data.get("concurrent_requests", 5),
            request_timeout=data.get("request_timeout", 30.0),
        )

    def validate(self) -> list[str]:
        """Validate configuration and return list of warnings."""
        warnings: list[str] = []

        if not self.job.urls:
            warnings.append("No URLs specified in job configuration")

        if self.job.engine not in ("requests", "playwright", "selenium", "aiohttp"):
            warnings.append(f"Unknown engine: {self.job.engine}")

        if self.job.export_format not in ("csv", "json", "sqlite"):
            warnings.append(f"Unknown export format: {self.job.export_format}")

        if self.rate_limit.requests_per_second <= 0:
            warnings.append("rate_limit.requests_per_second must be positive")

        if self.concurrent_requests < 1:
            warnings.append("concurrent_requests must be >= 1")

        if self.proxy.enabled and not self.proxy.proxies:
            warnings.append("Proxy enabled but no proxy URLs configured")

        return warnings
