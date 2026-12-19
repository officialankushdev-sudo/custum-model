"""Web search.

Uses an official search API when a key is set (more reliable), otherwise the
free DuckDuckGo HTML endpoint, then Bing HTML as a last resort.

  SERPER_API_KEY            https://serper.dev           (Google results)
  BRAVE_API_KEY             https://brave.com/search/api
  GOOGLE_API_KEY + GOOGLE_CSE_ID   Google Programmable Search JSON API
"""
import base64
import os
import re
import threading
import time
from urllib.parse import parse_qs, quote_plus, unquote, urlparse

import requests
from bs4 import BeautifulSoup

from .net import fetch


def _serper(query, count):
    r = requests.post(
        "https://google.serper.dev/search",
        headers={"X-API-KEY": os.environ["SERPER_API_KEY"], "Content-Type": "application/json"},
        json={"q": query, "gl": "in", "num": count},
        timeout=20,
    )
    r.raise_for_status()
    return [{"url": o.get("link", ""), "title": o.get("title", ""), "snippet": o.get("snippet", "")}
            for o in r.json().get("organic", [])]


def _brave(query, count):
    r = requests.get(
        "https://api.search.brave.com/res/v1/web/search",
        headers={"X-Subscription-Token": os.environ["BRAVE_API_KEY"], "Accept": "application/json"},
        params={"q": query, "country": "IN", "count": min(count, 20)},
        timeout=20,
    )
    r.raise_for_status()
    return [{"url": o.get("url", ""), "title": o.get("title", ""), "snippet": o.get("description", "")}
            for o in r.json().get("web", {}).get("results", [])]


def _google_cse(query, count):
    r = requests.get(
        "https://www.googleapis.com/customsearch/v1",
        params={"key": os.environ["GOOGLE_API_KEY"], "cx": os.environ["GOOGLE_CSE_ID"], "q": query,
                "num": min(count, 10), "gl": "in"},
        timeout=20,
    )
    r.raise_for_status()
    return [{"url": o.get("link", ""), "title": o.get("title", ""), "snippet": o.get("snippet", "")}
            for o in r.json().get("items", [])]


_ddg_lock = threading.Lock()
_ddg_last = [0.0]


def _duckduckgo(query, count):
    with _ddg_lock:  # DuckDuckGo rate-limits bursts: keep ~2s between queries
        html = ""
        for attempt in range(3):
            wait = 3.0 + attempt * 4 - (time.time() - _ddg_last[0])
            if wait > 0:
                time.sleep(wait)
            status, _, html = fetch(f"https://lite.duckduckgo.com/lite/?q={quote_plus(query)}&kl=in-en", retries=0)
            _ddg_last[0] = time.time()
            if status == 200 and "result-link" in html:
                break
    soup = BeautifulSoup(html or "", "lxml")
    out = []
    for a in soup.select("a.result-link"):
        href = a.get("href", "")
        if "uddg=" in href:
            href = unquote(parse_qs(urlparse(href).query).get("uddg", [href])[0])
        if href.startswith("//"):
            href = "https:" + href
        snippet = ""
        row = a.find_parent("tr")
        if row:
            nxt = row.find_next_sibling("tr")
            td = nxt.select_one("td.result-snippet") if nxt else None
            snippet = td.get_text(" ", strip=True) if td else ""
        if href.startswith("http"):
            out.append({"url": href, "title": a.get_text(" ", strip=True), "snippet": snippet})
    return out[:count]


def _bing_real_url(href):
    if "bing.com/ck/a" not in href:
        return href
    u = parse_qs(urlparse(href).query).get("u", [""])[0]
    if u.startswith("a1"):
        b = u[2:] + "=" * (-len(u[2:]) % 4)
        try:
            return base64.urlsafe_b64decode(b).decode("utf-8", "ignore")
        except ValueError:
            pass
    return href


def _bing(query, count):
    _, _, html = fetch(f"https://www.bing.com/search?q={quote_plus(query)}&count={count}&cc=IN", retries=0)
    soup = BeautifulSoup(html or "", "lxml")
    out = []
    for li in soup.select("li.b_algo"):
        a = li.select_one("h2 a")
        if a and a.get("href"):
            p = li.select_one("p")
            out.append({"url": _bing_real_url(a["href"]), "title": a.get_text(" ", strip=True),
                        "snippet": p.get_text(" ", strip=True) if p else ""})
    return out


def providers():
    p = []
    if os.environ.get("SERPER_API_KEY"):
        p.append(("serper", _serper))
    if os.environ.get("BRAVE_API_KEY"):
        p.append(("brave", _brave))
    if os.environ.get("GOOGLE_API_KEY") and os.environ.get("GOOGLE_CSE_ID"):
        p.append(("google", _google_cse))
    p += [("duckduckgo", _duckduckgo), ("bing", _bing)]
    return p


def _relevant(results, query):
    """Free HTML endpoints sometimes return unrelated pages to bots: check the
    quoted phrase actually shows up in at least one result."""
    m = re.search(r'"([^"]+)"', query)
    if not m:
        return True
    words = [w for w in re.findall(r"[a-z0-9]+", m.group(1).lower()) if len(w) >= 3]
    squashed = re.sub(r"[^a-z0-9]", "", m.group(1).lower())
    for r in results:
        blob = (r["title"] + " " + r["snippet"] + " " + r["url"]).lower()
        if all(w in blob for w in words) or squashed in re.sub(r"[^a-z0-9]", "", blob):
            return True
    return False


def search(query, count=10):
    """Return list of {url,title,snippet}. Tries providers in order until one answers."""
    for name, fn in providers():
        try:
            res = fn(query, count)
        except Exception:  # noqa: BLE001 - provider down / quota / bad key: try next one
            res = []
        if res and _relevant(res, query):
            seen, out = set(), []
            for r in res:
                if r["url"].startswith("http") and r["url"] not in seen:
                    seen.add(r["url"])
                    r["provider"] = name
                    out.append(r)
            return out
        time.sleep(0.5)
    return []
