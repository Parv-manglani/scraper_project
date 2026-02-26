# Structured Web Data Extraction (Compliant Hybrid Mode)

## Installation
python -m venv venv

venv/Scripts/activate

pip install requests beautifulsoup4 playwright

playwright install

## Run

python main.py

## Compliance & Safety Features

- robots.txt validation before scraping
- No stealth plugins or bypass techniques
- Polite rate limiting (2–5 seconds)
- Retry with exponential backoff (max 3 retries)
- CAPTCHA / block detection via keyword scanning
- Hybrid scraping (requests → Playwright fallback)

## Assumptions

- Data extracted only if visible in HTML
- Ratings / pricing detected via safe heuristics
- Playwright used only when necessary (JS-heavy pages)