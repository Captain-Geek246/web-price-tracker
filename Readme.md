# Automated Web Price Tracker & Excel Reporter

A lightweight, containerized Python automation tool that scrapes product prices and stock availability from configurable URLs, evaluates target price thresholds, and exports clean timestamped Excel (`.xlsx`) reports.

## Features
- **Configurable Targets:** Easily manage tracked URLs and alert thresholds via `urls.json`. (Samples included from a demo website for web scraping purposes)
- **Clean Data Extraction:** Parses HTML reliably using `requests` and `BeautifulSoup4` with error handling per item.
- **Automated Excel Export:** Generates formatted `.xlsx` reports using `pandas` and `openpyxl`.
- **Docker Ready:** Runs identically on any Linux/Windows machine or cron schedule via Docker.

## Quick Start

### Docker
```bash
docker build -t price-tracker .
docker run --rm -v $(pwd):/app price-tracker
```

> [!NOTE]
> **Windows PowerShell users:** Replace `$(pwd)` with `${PWD}` when mounting the volume:
> ```powershell
> docker run --rm -v ${PWD}:/app price-tracker
> ```

### Local Python
```bash
pip install -r requirements.txt
python tracker.py
```
