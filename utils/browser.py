from playwright.sync_api import sync_playwright


def fetch_with_playwright(url):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)  # NON-STEALTH
            page = browser.new_page()

            page.goto(url, timeout=60000)

            content = page.content()

            browser.close()
            return content

    except:
        return None