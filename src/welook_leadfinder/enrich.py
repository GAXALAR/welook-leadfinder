import re
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

SOCIAL_PATTERNS = {
    "facebook_url": re.compile(r"(?:https?://)?(?:www\.)?(?:m\.)?facebook\.com/", re.I),
    "instagram_url": re.compile(r"(?:https?://)?(?:www\.)?instagram\.com/", re.I),
    "zalo_url": re.compile(r"(?:https?://)?(?:www\.)?(?:zalo\.me|oa\.zalo\.me)/", re.I),
    "whatsapp_url": re.compile(r"(?:https?://)?(?:wa\.me|api\.whatsapp\.com)/", re.I),
}
HEADERS = {"User-Agent": "WELOOK-LeadFinder/0.1 (+public business contact discovery)"}

def _valid_http_url(url):
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False

def _collect_links(soup, page_url):
    found = {}
    for a in soup.find_all("a", href=True):
        href = urljoin(page_url, a["href"].strip())
        if not _valid_http_url(href):
            continue
        for field, pattern in SOCIAL_PATTERNS.items():
            if pattern.search(href):
                found.setdefault(field, href)
    return found

def enrich_from_official_sites(records, timeout=8):
    session = requests.Session()
    session.headers.update(HEADERS)

    for i, record in enumerate(records, start=1):
        website = record.get("website", "").strip()
        if not website:
            continue
        if not website.startswith(("http://", "https://")):
            website = "https://" + website

        try:
            response = session.get(website, timeout=timeout, allow_redirects=True)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "").lower()
            if "html" not in content_type:
                continue
            soup = BeautifulSoup(response.text[:2_000_000], "html.parser")
            links = _collect_links(soup, response.url)

            # Ограниченно проверяем только ссылки contact/about, ведущие на том же домене.
            base_host = urlparse(response.url).netloc.lower().removeprefix("www.")
            candidates = []
            for a in soup.find_all("a", href=True):
                label = (a.get_text(" ", strip=True) + " " + a["href"]).lower()
                if any(word in label for word in ("contact", "about", "lien-he", "lien he", " liên hệ", "gioi-thieu")):
                    target = urljoin(response.url, a["href"])
                    host = urlparse(target).netloc.lower().removeprefix("www.")
                    if host == base_host and _valid_http_url(target) and target not in candidates:
                        candidates.append(target)

            for page in candidates[:3]:
                try:
                    r = session.get(page, timeout=timeout, allow_redirects=True)
                    r.raise_for_status()
                    if "html" in r.headers.get("content-type", "").lower():
                        page_soup = BeautifulSoup(r.text[:1_000_000], "html.parser")
                        for field, url in _collect_links(page_soup, r.url).items():
                            links.setdefault(field, url)
                except requests.RequestException:
                    pass

            record.update(links)
            record["website_checked"] = "yes"
            sources = [f"website:{response.url}"]
            if links:
                sources.extend(f"{k}:{v}" for k, v in links.items())
            record["contact_sources"] = " | ".join(sources)
        except requests.RequestException as exc:
            record["website_checked"] = f"error: {type(exc).__name__}"

        if i % 20 == 0:
            print(f"  Проверено сайтов: {i}/{len(records)}")

    return records
