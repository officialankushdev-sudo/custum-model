"""HTTP helper with browser-like headers, retries and a small cache."""
import random
import time

import requests

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/130.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:133.0) Gecko/20100101 Firefox/133.0",
]
MOBILE_UA = (
    "Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Mobile Safari/537.36"
)

_session = requests.Session()
_cache = {}


def fetch(url, timeout=20, mobile=False, retries=2):
    """Return (status_code, final_url, html). status 0 means network error."""
    key = (url, mobile)
    if key in _cache:
        return _cache[key]
    last = (0, url, "")
    for attempt in range(retries + 1):
        headers = {
            "User-Agent": MOBILE_UA if mobile else random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-IN,en;q=0.9",
        }
        try:
            r = _session.get(url, headers=headers, timeout=timeout, allow_redirects=True)
            last = (r.status_code, r.url, r.text if "html" in r.headers.get("content-type", "html") else "")
            if r.status_code == 200 and last[2]:
                break
            if r.status_code in (404, 410):
                break
        except requests.RequestException:
            last = (0, url, "")
        time.sleep(1.0 + attempt)
    if last[0] == 200:
        _cache[key] = last
    return last
