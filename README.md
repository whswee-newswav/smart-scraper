# 🕷️ Smart Scraper

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Playwright](https://img.shields.io/badge/Playwright-Supported-green.svg)](https://playwright.dev)
[![aiohttp](https://img.shields.io/badge/aiohttp-Async-orange.svg)](https://aiohttp.readthedocs.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A **production-grade Python web scraping framework** with multiple scraping engines, built-in middleware (rate limiting, retries, proxy rotation), and export to CSV/JSON/SQLite. Designed for large-scale data extraction from any website.

## ✨ Features

- 🔄 **Multiple Scraping Engines** — requests + BeautifulSoup, Playwright (JS-rendered), Selenium, aiohttp (async)
- ⚡ **Async Support** — High-performance concurrent scraping with aiohttp
- 🛡️ **Smart Middleware** — Rate limiting, automatic retries with exponential backoff, proxy rotation
- 🤖 **robots.txt Compliance** — Built-in respect for site crawling rules
- 📊 **Flexible Export** — CSV, JSON, and SQLite output formats
- 🎯 **Multiple Parsers** — CSS selectors, XPath, JSON API parsing
- 📋 **YAML Configuration** — Define scraping jobs in simple config files
- 🔌 **Extensible** — Easy to add custom engines, parsers, and exporters

## 🏗️ Architecture

```
┌────────────────────────────────────────────────┐
│                  CLI / API                      │
├────────────────────────────────────────────────┤
│              Scraping Pipeline                  │
│  ┌──────────┐  ┌──────────┐  ┌──────────────┐ │
│  │ Engine   │─▶│ Parser   │─▶│  Exporter    │ │
│  │(requests,│  │(CSS,     │  │(CSV, JSON,   │ │
│  │ Playwright│  │ XPath,   │  │ SQLite)      │ │
│  │ Selenium,│  │ JSON API)│  └──────────────┘ │
│  │ aiohttp) │  └──────────┘                    │
│  └──────────┘                                  │
│         ▲                                      │
│  ┌──────┴──────────────────────────┐           │
│  │         Middleware Stack         │           │
│  │  Rate Limiter → Retry → Proxy   │           │
│  │  → Headers → Robots.txt         │           │
│  └─────────────────────────────────┘           │
└────────────────────────────────────────────────┘
```

## 🚀 Quick Start

```bash
# Clone
git clone https://github.com/whswee-newswav/smart-scraper.git
cd smart-scraper

# Install
pip install -r requirements.txt

# For Playwright support (JS-rendered pages)
playwright install chromium
```

### CLI Usage

```bash
# Scrape with a config file
python -m smart_scraper run config/ecommerce.yaml

# Quick scrape with inline options
python -m smart_scraper scrape \
  --url "https://example.com/products" \
  --selector ".product-card" \
  --fields "name:.title,price:.price,url:a@href" \
  --output products.csv

# Async scrape (multiple URLs)
python -m smart_scraper async-scrape \
  --urls urls.txt \
  --engine aiohttp \
  --concurrency 10 \
  --output results.json
```

### YAML Configuration

```yaml
# config/ecommerce.yaml
name: product_scraper
engine: playwright  # requests | playwright | selenium | aiohttp
base_url: https://example.com

middleware:
  rate_limit:
    requests_per_second: 2
  retry:
    max_retries: 3
    backoff_factor: 2
  proxy:
    enabled: false
    rotate: true
    proxies:
      - http://proxy1:8080
      - http://proxy2:8080

pages:
  - url: /products?page={page}
    paginate:
      start: 1
      end: 50
    parser:
      type: css
      container: ".product-card"
      fields:
        name: ".product-title::text"
        price: ".price::text"
        rating: ".stars@data-rating"
        url: "a.product-link@href"

export:
  format: csv  # csv | json | sqlite
  output: output/products.csv
```

## 📦 Export Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| **CSV** | Flat tabular data | Spreadsheets, quick analysis |
| **JSON** | Structured with nested data | APIs, further processing |
| **SQLite** | Local database file | Large datasets, SQL queries |

## 🛡️ Middleware

| Middleware | Description |
|-----------|-------------|
| **Rate Limiter** | Configurable requests/second with token bucket |
| **Retry** | Automatic retry with exponential backoff (3 attempts default) |
| **Proxy Rotation** | Round-robin proxy rotation with health checks |
| **Headers** | Random User-Agent rotation, custom headers |
| **Robots.txt** | Automatic compliance checking |

## 🛠️ Tech Stack

- **Python 3.11+** — Core language
- **BeautifulSoup4** — HTML parsing
- **Playwright** — JavaScript-rendered page scraping
- **Selenium** — Browser automation fallback
- **aiohttp** — Async HTTP for high-concurrency
- **Typer** — CLI interface
- **SQLite3** — Local database export

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
