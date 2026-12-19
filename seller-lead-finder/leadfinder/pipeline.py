"""Product link -> seller -> web search -> website crawl -> one lead record."""
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse

from .contacts import canonical_social, classify_social, emails_in, extract_from_html, phones_in
from .marketplaces import MARKETPLACE_NAMES, read_marketplace
from .net import fetch
from .search import search

# Domains that are never the seller's own website.
NOT_WEBSITE = (
    "amazon.", "amzn.", "flipkart.", "meesho.", "myntra.", "snapdeal.", "ajio.", "nykaa.", "jiomart.",
    "tatacliq.", "google.", "bing.", "wikipedia.", "youtube.", "facebook.", "instagram.", "linkedin.",
    "twitter.", "x.com", "pinterest.", "quora.", "reddit.", "justdial.", "indiamart.", "tradeindia.",
    "zaubacorp.", "tofler.", "thecompanycheck.", "falconebiz.", "knowyourgst.", "mastersindia.",
    "cleartax.", "gstsearch", "glassdoor.", "ambitionbox.", "crunchbase.", "zoominfo.", "trustpilot.",
    "mouthshut.", "sulekha.", "exportersindia.", "dial4trade", "wa.me", "whatsapp.", "t.me", "medium.com",
    "blogspot.", "wordpress.com", "economictimes.", "livemint.", "news", "smartprix.", "91mobiles.",
    "gadgets360", "pricebefore", "pricehistory", "buyhatke", "mysmartprice.", "shopsy.",
)
# Business directories: not the website, but worth reading for phone / email.
DIRECTORIES = (
    "justdial.", "indiamart.", "tradeindia.", "zaubacorp.", "tofler.", "thecompanycheck.",
    "falconebiz.", "exportersindia.", "sulekha.", "knowyourgst.", "dial4trade",
)
CONTACT_WORDS = ("contact", "about", "support", "help", "reach", "connect", "customer-care", "customer care")
STOP = {"works", "engg", "engineering", "mfg", "pvt", "ltd", "private", "limited", "llp", "the", "and", "co", "company", "india", "enterprises",
        "enterprise", "traders", "trading", "store", "shop", "retail", "online", "international", "industries",
        "sons", "group", "official", "inc", "corp", "corporation", "&"}


def _tokens(name):
    return [t for t in re.findall(r"[a-z0-9]+", (name or "").lower()) if t not in STOP and len(t) > 1]


def _host(url):
    return urlparse(url).netloc.lower().removeprefix("www.")


def _squash(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def _name_match(url, names, use_path=False):
    """0..1 score: how well a domain (or a social profile path) matches a seller / brand name."""
    u = urlparse(url)
    host = _host(url).split(":")[0]
    host = re.sub(r"\.(co\.in|com|in|net|org|shop|store|online|co|biz|info|io)$", "", host)
    hay = _squash(u.path if use_path else host)
    if not hay:
        return 0.0
    best = 0.0
    for n in names:
        toks = [t for t in _tokens(n) if len(t) >= 3]
        if not toks:
            continue
        joined = "".join(toks)
        if len(joined) >= 4 and (joined in hay or (len(hay) >= 5 and hay in joined)):
            return 1.0
        hit = sum(len(t) for t in toks if t in hay)
        best = max(best, hit / len(joined))
    return best


def _mentions(text, names):
    """True if the text mentions every distinctive word of one of the names."""
    low = (text or "").lower()
    sq = _squash(text)
    for n in names:
        toks = [t for t in _tokens(n) if len(t) >= 3]
        if toks and (all(t in low for t in toks) or "".join(toks) in sq):
            return True
    return False


def _split_camel(name):
    if name and " " not in name and re.search(r"[a-z][A-Z]", name):
        return re.sub(r"(?<=[a-z])(?=[A-Z])", " ", name)
    return name


def _add(lst, items, source):
    for v in items:
        if v not in [x["value"] for x in lst]:
            lst.append({"value": v, "source": source})


def _crawl_site(url, max_pages=5):
    """Read home page + contact/about pages of a website."""
    home = f"{urlparse(url).scheme or 'https'}://{urlparse(url).netloc}/"
    pages = [home] + [urljoin(home, p) for p in ("contact", "contact-us", "pages/contact", "pages/contact-us", "about-us")]
    result = {"emails": [], "phones": [], "socials": {}, "pages": []}
    visited, extra = set(), []
    for i, page in enumerate(pages + extra):
        if len(result["pages"]) >= max_pages or page in visited:
            continue
        visited.add(page)
        status, final, html = fetch(page, timeout=15, retries=0)
        if status != 200 or not html:
            continue
        data = extract_from_html(html, final)
        result["pages"].append(final)
        for e in data["emails"]:
            if e not in result["emails"]:
                result["emails"].append(e)
        for p in data["phones"]:
            if p not in result["phones"]:
                result["phones"].append(p)
        for net, urls in data["socials"].items():
            for u in urls:
                result["socials"].setdefault(net, [])
                if u not in result["socials"][net]:
                    result["socials"][net].append(u)
        if i == 0:  # discover the real contact page links from the home page
            for text, href in data["links"]:
                if _host(href) == _host(home) and any(w in (text + href).lower() for w in CONTACT_WORDS):
                    if href not in pages and href not in extra:
                        extra.append(href)
            pages.extend(extra[:4])
    return result


def find_lead(product_url=None, seller_name=None, deep=True, log=print):
    """Main entry. product_url and/or seller_name (manual override)."""
    lead = {
        "input_url": product_url,
        "platform": None,
        "product_title": None,
        "brand": None,
        "seller_name": seller_name,
        "seller_id": None,
        "seller_page": None,
        "business_details": {},
        "gstin": [],
        "website": None,
        "website_candidates": [],
        "emails": [],
        "phones": [],
        "socials": {},
        "directory_listings": [],
        "notes": [],
    }
    # 1. marketplace page
    if product_url:
        log(f"Reading product page: {product_url}")
        mp = read_marketplace(product_url)
        for k in ("platform", "product_title", "brand", "seller_id", "seller_page", "business_details", "gstin"):
            lead[k] = mp.get(k) or lead[k]
        lead["seller_name"] = seller_name or mp.get("seller_name")
        lead["notes"] += mp["notes"]
        _add(lead["emails"], mp["emails"], f"{mp['platform']} listing")
        _add(lead["phones"], mp["phones"], f"{mp['platform']} listing")

    names = []

    def add_name(n):
        n = _split_camel((n or "").strip())
        if not n or n.lower() in MARKETPLACE_NAMES or not _tokens(n):
            return
        if any(_squash(n) == _squash(x) for x in names):
            return
        names.append(n)

    add_name(lead["seller_name"])
    add_name(lead["brand"])
    # Company names from Packer / Manufacturer lines ("Jaidev Mal and Sons, 136, ...")
    for pattern in ("business name", "marketed|packer|packed", "importer", "manufactur"):
        for label, val in lead["business_details"].items():
            if re.search(pattern, label, re.I):
                first = re.split(r",|\bAddress\b|\(|\d", val)[0].strip(" .-:")
                if 3 <= len(first) <= 60 and "not applicable" not in first.lower():
                    add_name(first)
    names = names[:3]
    if not names:
        lead["notes"].append("No seller / brand name found to search for. Enter it manually.")
        return lead
    log(f"Searching the web for: {', '.join(names)}")

    # 2. web search
    queries = []
    for i, n in enumerate(names):
        queries += [f'"{n}"', f'"{n}" contact email phone']
        if i < 2:
            queries += [f'"{n}" instagram facebook']
    if lead["gstin"]:
        queries.append(lead["gstin"][0])
    with ThreadPoolExecutor(max_workers=2) as ex:
        results = list(ex.map(lambda q: (q, search(q)), queries))

    site_scores, dir_urls = {}, []
    for q, res in results:
        for r in res:
            url, host = r["url"], _host(r["url"])
            snippet = f"{r['title']} {r['snippet']}"
            mentioned = _mentions(snippet, names)
            net = classify_social(url)
            if net:
                if _name_match(url, names, use_path=True) >= 0.6 or mentioned:
                    c = canonical_social(url)
                    lead["socials"].setdefault(net, [])
                    if c not in lead["socials"][net]:
                        lead["socials"][net].append(c)
                continue
            if any(d in host for d in DIRECTORIES):
                if (mentioned or _name_match(url, names, use_path=True) >= 0.6) and url not in dir_urls:
                    dir_urls.append(url)
                    lead["directory_listings"].append({"url": url, "title": r["title"]})
                    _add(lead["phones"], phones_in(r["snippet"]), f"search snippet ({host})")
                    _add(lead["emails"], emails_in(r["snippet"]), f"search snippet ({host})")
                continue
            if any(b in host for b in NOT_WEBSITE):
                continue
            dm = _name_match(url, names)
            if dm >= 0.6:
                root = f"https://{urlparse(url).netloc}/"
                site_scores[root] = max(site_scores.get(root, 0), dm + (0.2 if "official" in q else 0))
                _add(lead["phones"], phones_in(r["snippet"]), f"search snippet ({host})")
                _add(lead["emails"], emails_in(r["snippet"]), f"search snippet ({host})")

    cands = sorted(site_scores.items(), key=lambda kv: -kv[1])[:3]
    lead["website_candidates"] = [{"url": u, "match": round(s, 2)} for u, s in cands]

    # 3. crawl website(s) + directory pages
    if deep:
        for u, _ in cands[:2]:
            log(f"Reading website: {u}")
            site = _crawl_site(u)
            if not site["pages"]:
                continue
            lead["website"] = lead["website"] or u
            _add(lead["emails"], site["emails"], f"website ({_host(u)})")
            _add(lead["phones"], site["phones"], f"website ({_host(u)})")
            for net, urls in site["socials"].items():
                for s in urls:
                    lead["socials"].setdefault(net, [])
                    if s not in lead["socials"][net]:
                        lead["socials"][net].append(s)
        for u in dir_urls[:3]:
            log(f"Reading directory listing: {u}")
            status, final, html = fetch(u, timeout=15, retries=0)
            if status == 200 and html:
                d = extract_from_html(html, final)
                _add(lead["emails"], d["emails"][:5], f"directory ({_host(u)})")
                _add(lead["phones"], d["phones"][:5], f"directory ({_host(u)})")
    elif cands:
        lead["website"] = cands[0][0]

    # Prefer emails on the seller's own domain first
    if lead["website"]:
        dom = _host(lead["website"])
        lead["emails"].sort(key=lambda e: 0 if e["value"].endswith("@" + dom) else 1)
    if not (lead["emails"] or lead["phones"] or lead["website"]):
        lead["notes"].append("No public contact details found. Try entering the brand name instead of the seller name.")
    return lead
