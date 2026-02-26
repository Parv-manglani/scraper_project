from bs4 import BeautifulSoup
import re

BLOCK_KEYWORDS = ["captcha", "blocked", "access denied"]


def detect_block(html):
    lower_html = html.lower()
    return any(keyword in lower_html for keyword in BLOCK_KEYWORDS)


def needs_browser(html):
    soup = BeautifulSoup(html, "html.parser")

    if not soup.find():
        return True

    scripts = soup.find_all("script")

    if len(scripts) > 20:
        return True

    return False


def extract_data(html, url):
    soup = BeautifulSoup(html, "html.parser")

    title = soup.title.string.strip() if soup.title else None
    h1 = soup.find("h1").get_text(strip=True) if soup.find("h1") else None

    meta_description = None
    meta_tag = soup.find("meta", attrs={"name": "description"})
    if meta_tag:
        meta_description = meta_tag.get("content")

    text = soup.get_text(" ", strip=True)

    rating = None
    review_count = None
    pricing = None

    rating_match = re.search(r"(\d+(\.\d+)?)\s*out of\s*5", text, re.I)
    if rating_match:
        rating = rating_match.group(1)

    review_match = re.search(r"(\d+[,\d]*)\s*reviews", text, re.I)
    if review_match:
        review_count = review_match.group(1)

    price_match = re.search(r"(₹\s?\d+[,\d]*)", text)
    if price_match:
        pricing = price_match.group(1)

    ctas = []
    for el in soup.find_all(["a", "button"]):
        txt = el.get_text(strip=True)
        link = el.get("href")

        if txt:
            ctas.append({
                "text": txt,
                "link": link
            })

    return {
        "url": url,
        "title": title,
        "h1": h1,
        "meta_description": meta_description,
        "rating": rating,
        "review_count": review_count,
        "pricing": pricing,
        "ctas": ctas,
        "status": "ok"
    }