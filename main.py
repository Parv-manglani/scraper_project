import requests
import time
import random
import json
import csv

from utils.robots import is_allowed
from utils.parser import extract_data, detect_block, needs_browser
from utils.browser import fetch_with_playwright
from utils.logger import setup_logger, log_info, log_warning, log_error

URLS = [
    "https://theresanaiforthat.com/", 
    "http://books.toscrape.com/",
    "https://www.indiehackers.com",
    "https://www.bbc.com/news"

]

MAX_RETRIES = 3


def fetch_with_retry(url):
    delay = 1

    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(url, timeout=10)

            if response.status_code == 200:
                return response.text

            log_warning(f"{url} returned status {response.status_code}")

        except Exception as e:
            log_warning(f"Attempt {attempt+1} failed for {url}: {str(e)}")

        time.sleep(delay)
        delay *= 2  # exponential backoff

    return None


def write_outputs(results):
    with open("output/results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    with open("output/results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "url", "title", "h1", "meta_description",
            "rating", "review_count", "pricing", "status"
        ])

        for r in results:
            writer.writerow([
                r.get("url"),
                r.get("title"),
                r.get("h1"),
                r.get("meta_description"),
                r.get("rating"),
                r.get("review_count"),
                r.get("pricing"),
                r.get("status")
            ])


def main():
    setup_logger()
    results = []

    for url in URLS:
        log_info(f"Processing {url}")

        allowed, reason = is_allowed(url)

        if not allowed:
            log_warning(f"Skipping {url}: {reason}")
            results.append({
                "url": url,
                "status": "skipped",
                "reason": reason
            })
            continue

        html = fetch_with_retry(url)

        if not html:
            log_warning(f"Requests failed → Playwright fallback for {url}")
            html = fetch_with_playwright(url)

        if not html:
            log_error(f"Blocked or unreachable: {url}")
            results.append({"url": url, "status": "blocked"})
            continue

        if detect_block(html):
            log_warning(f"CAPTCHA / Block detected at {url}")
            results.append({"url": url, "status": "blocked"})
            continue

        if needs_browser(html):
            log_info(f"JS-heavy page detected → Using Playwright for {url}")
            html = fetch_with_playwright(url)

            if not html or detect_block(html):
                results.append({"url": url, "status": "blocked"})
                continue

        data = extract_data(html, url)
        results.append(data)

        sleep_time = random.uniform(2, 5)
        time.sleep(sleep_time)

    write_outputs(results)
    log_info("Scraping completed successfully")


if __name__ == "__main__":
    main()