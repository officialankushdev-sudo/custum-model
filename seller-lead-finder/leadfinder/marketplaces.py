"""Read seller details that marketplaces show publicly on product / seller pages.

Indian e-commerce rules require marketplaces to display the seller's name and
the manufacturer / packer / importer name and address, so those fields are the
best starting point for a lead.
"""
import json
import re
from urllib.parse import unquote, urlparse

from bs4 import BeautifulSoup

from .contacts import emails_in, gstins_in, phones_in
from .net import fetch

# Spec labels whose value is a business name + address worth keeping.
BUSINESS_LABELS = re.compile(
    r"(manufactur|packer|packed by|importer|marketed by|marketer|customer care|"
    r"seller|sold by|business name|business address|contact|address)",
    re.I,
)
MARKETPLACE_NAMES = {"amazon", "flipkart", "meesho", "myntra", "snapdeal", "ajio", "nykaa", "jiomart"}


def detect_platform(url):
    host = urlparse(url).netloc.lower()
    for name in ("amazon", "flipkart", "meesho", "myntra", "snapdeal", "ajio", "nykaa", "jiomart", "tatacliq", "indiamart"):
        if name in host or (name == "amazon" and host.startswith("amzn.")):
            return name
    return "other"


def _empty(url, platform):
    return {
        "platform": platform,
        "product_url": url,
        "product_title": None,
        "brand": None,
        "seller_name": None,
        "seller_id": None,
        "seller_page": None,
        "business_details": {},  # label -> text (manufacturer, packer, business address...)
        "emails": [],
        "phones": [],
        "gstin": [],
        "notes": [],
    }


def _harvest(info):
    """Collect phones / emails / GSTIN from the business detail texts."""
    blob = " \n ".join(info["business_details"].values())
    for e in emails_in(blob):
        if e not in info["emails"]:
            info["emails"].append(e)
    for p in phones_in(blob):
        if p not in info["phones"]:
            info["phones"].append(p)
    info["gstin"] = sorted(set(info["gstin"]) | set(gstins_in(blob)))
    return info


def _clean(t):
    return re.sub(r"\s+", " ", (t or "").replace("\u200e", "").replace("\u200f", "")).strip(" :|-")


def _slug_title(url):
    parts = [p for p in urlparse(url).path.split("/") if p]
    for p in parts:
        if "-" in p and not re.fullmatch(r"[A-Z0-9]{10}", p):
            return unquote(p).replace("-", " ").strip().title()
    return None


# ---------------------------------------------------------------- Amazon
def amazon(url):
    info = _empty(url, "amazon")
    status, final, html = fetch(url)
    if status != 200 or not html:
        info["notes"].append(f"Amazon page could not be loaded (HTTP {status}).")
        info["product_title"] = _slug_title(url)
        return info
    host = urlparse(final).netloc or "www.amazon.in"
    soup = BeautifulSoup(html, "lxml")
    if soup.select_one("form[action*='validateCaptcha']"):
        info["notes"].append("Amazon showed a captcha; try again in a few minutes.")
    t = soup.select_one("#productTitle")
    info["product_title"] = _clean(t.get_text()) if t else _slug_title(final)
    by = soup.select_one("#bylineInfo")
    if by:
        b = _clean(by.get_text())
        b = re.sub(r"^(Visit the|Brand:)\s*", "", b, flags=re.I)
        info["brand"] = re.sub(r"\s*Store$", "", b).strip() or None
    sel = soup.select_one("#sellerProfileTriggerId") or soup.select_one("#merchant-info a")
    if sel:
        info["seller_name"] = _clean(sel.get_text())
        href = sel.get("href") or ""
        m = re.search(r"seller=([A-Z0-9]+)", href)
        if m:
            info["seller_id"] = m.group(1)
    if not info["seller_id"]:
        m = re.search(r"[?&\"']seller(?:Id)?[=\"':]+([A-Z0-9]{10,16})", html)
        if m:
            info["seller_id"] = m.group(1)
    if not info["seller_name"]:
        m = soup.find(string=re.compile(r"Sold by", re.I))
        if m and m.find_next("a"):
            info["seller_name"] = _clean(m.find_next("a").get_text())

    # Product detail tables: Manufacturer / Packer / Importer
    rows = soup.select(
        "#productDetails_techSpec_section_1 tr, #productDetails_detailBullets_sections1 tr, "
        "#productDetails_techSpec_section_2 tr, table.prodDetTable tr"
    )
    for tr in rows:
        th, td = tr.find("th"), tr.find("td")
        if th and td:
            label, val = _clean(th.get_text()), _clean(td.get_text(" "))
            if BUSINESS_LABELS.search(label) and val and "not applicable" not in val.lower():
                info["business_details"].setdefault(label, val)
    for li in soup.select("#detailBullets_feature_div li"):
        txt = _clean(li.get_text(" "))
        if ":" in txt:
            label, val = [x.strip() for x in txt.split(":", 1)]
            if BUSINESS_LABELS.search(label) and val:
                info["business_details"].setdefault(label, val)

    # Seller profile page: business name + address (shown for most 3P sellers)
    if info["seller_id"]:
        sp = f"https://{host}/sp?seller={info['seller_id']}"
        info["seller_page"] = sp
        s2, _, h2 = fetch(sp)
        if s2 == 200 and h2:
            ss = BeautifulSoup(h2, "lxml")
            n = ss.select_one("#seller-name")
            if n and not info["seller_name"]:
                info["seller_name"] = _clean(n.get_text())
            box = ss.select_one("#page-section-detail-seller-info") or ss
            text = box.get_text("\n", strip=True)
            m = re.search(r"Business Name:\s*\n?(.+)", text)
            if m:
                info["business_details"]["Business Name"] = _clean(m.group(1))
            m = re.search(r"Business Address:\s*\n?((?:.+\n?){1,8}?)(?:\n[A-Z][a-z ]+:|\Z|Shipping|Return)", text)
            if m:
                info["business_details"]["Business Address"] = _clean(m.group(1).replace("\n", ", "))
            for key in ("Phone number", "Customer Services Phone", "Phone"):
                m = re.search(key + r":\s*\n?([+\d][\d\s\-]{7,})", text)
                if m:
                    info["business_details"][key] = _clean(m.group(1))
            info["gstin"] = gstins_in(text)
    return _harvest(info)


# -------------------------------------------------------------- Flipkart
def flipkart(url):
    info = _empty(url, "flipkart")
    status, final, html = fetch(url)
    if status != 200 or not html:
        info["notes"].append(f"Flipkart page could not be loaded (HTTP {status}).")
        info["product_title"] = _slug_title(url)
        return info
    soup = BeautifulSoup(html, "lxml")
    title = soup.find("h1")
    info["product_title"] = re.sub(r"\.{3}\s*more$", "", _clean(title.get_text())) if title else _slug_title(final)
    og = soup.find("meta", property="og:title")
    if not info["product_title"] and og:
        info["product_title"] = og.get("content")

    m = re.search(r">\s*Seller:\s*([^<]{2,80})<", html) or re.search(r'"sellerName"\s*:\s*"([^"]+)"', html)
    if m:
        info["seller_name"] = _clean(m.group(1))
    if not info["seller_name"]:
        s = soup.select_one("#sellerName")
        if s:
            info["seller_name"] = _clean(s.get_text().split("\n")[0])
    m = re.search(r'"sellerId"\s*:\s*"([a-z0-9]{8,})"', html)
    if m:
        info["seller_id"] = m.group(1)
    m = re.search(r'"brand"\s*:\s*"([^"#][^"]{1,60})"', html)
    if m:
        info["brand"] = m.group(1)
    # Spec key/values live in embedded JSON: {"text":[value]}, "label_0":{"value":{"text":label}}
    for mm in re.finditer(r'"text":\[((?:"(?:[^"\\]|\\.)*",?)+)\]\}\},"label_0":\{"value":\{"text":"([^"]+)"', html):
        label = mm.group(2)
        try:
            val = " ".join(json.loads("[" + mm.group(1) + "]"))
        except ValueError:
            val = mm.group(1)
        if label.lower() == "brand" and not info["brand"]:
            info["brand"] = _clean(val)
        if BUSINESS_LABELS.search(label):
            info["business_details"].setdefault(label, _clean(val))
    # Fallback: visible spec table
    for tr in soup.select("table tr"):
        tds = tr.find_all("td")
        if len(tds) >= 2:
            label, val = _clean(tds[0].get_text()), _clean(tds[1].get_text(" "))
            if label.lower() == "brand" and not info["brand"]:
                info["brand"] = val
            if BUSINESS_LABELS.search(label) and val:
                info["business_details"].setdefault(label, val)
    if info["seller_id"]:
        info["seller_page"] = f"https://www.flipkart.com/sellers?sellerId={info['seller_id']}"
    return _harvest(info)


# ---------------------------------------------------------------- Meesho
def meesho(url):
    info = _empty(url, "meesho")
    info["product_title"] = _slug_title(url)
    html = ""
    for mobile in (False, True):
        status, final, html = fetch(url, mobile=mobile)
        if status == 200 and html:
            break
    if not html or status != 200:
        info["notes"].append(
            "Meesho blocks automated requests, so seller name could not be read. "
            "Open the product, copy the 'Sold by' supplier name and enter it in the "
            "'Seller / brand name' box to search for it."
        )
        return info
    soup = BeautifulSoup(html, "lxml")
    nd = soup.find("script", id="__NEXT_DATA__")
    data_txt = nd.string if nd and nd.string else html
    for key in ("supplier_name", "shop_name", "supplierName", "name"):
        m = re.search(r'"%s"\s*:\s*"([^"]{2,80})"' % key, data_txt)
        if m and key != "name":
            info["seller_name"] = m.group(1)
            break
    m = re.search(r'"supplier_id"\s*:\s*"?(\d+)', data_txt)
    if m:
        info["seller_id"] = m.group(1)
    h1 = soup.find("h1") or soup.find("span", string=True)
    if h1:
        info["product_title"] = _clean(h1.get_text()) or info["product_title"]
    for label in ("Manufacturer", "Packer", "Importer", "Marketed By"):
        m = re.search(r'"%s[^"]*"\s*:\s*"([^"]{5,300})"' % label, data_txt, re.I)
        if m:
            info["business_details"][label] = m.group(1)
    return _harvest(info)


# --------------------------------------------------------------- generic
def generic(url, platform="other"):
    """Myntra, Snapdeal, Ajio, JioMart, brand stores...: JSON-LD + 'sold by' heuristics."""
    info = _empty(url, platform)
    status, final, html = fetch(url)
    info["product_title"] = _slug_title(url)
    if status != 200 or not html:
        info["notes"].append(f"Page could not be loaded (HTTP {status}).")
        return info
    soup = BeautifulSoup(html, "lxml")
    for s in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(s.string or "")
        except (ValueError, TypeError):
            continue
        items = data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []
        for d in items:
            if not isinstance(d, dict):
                continue
            if d.get("@type") in ("Product", ["Product"]):
                info["product_title"] = d.get("name") or info["product_title"]
                b = d.get("brand")
                info["brand"] = (b.get("name") if isinstance(b, dict) else b) or info["brand"]
                offers = d.get("offers") or {}
                offers = offers[0] if isinstance(offers, list) and offers else offers
                sel = offers.get("seller") if isinstance(offers, dict) else None
                if isinstance(sel, dict) and sel.get("name"):
                    info["seller_name"] = sel["name"]
                mf = d.get("manufacturer")
                if mf:
                    info["business_details"]["Manufacturer"] = mf.get("name") if isinstance(mf, dict) else str(mf)
    if not info["product_title"]:
        t = soup.find("meta", property="og:title") or soup.find("title")
        info["product_title"] = (t.get("content") if t.name == "meta" else t.get_text()) if t else None
    if not info["seller_name"]:
        m = re.search(r"(?:Sold by|Seller|Supplier)\s*[:\-]?\s*</?[^>]*>?\s*([A-Z][\w&.,' \-]{2,60})", html)
        if m:
            info["seller_name"] = _clean(m.group(1))
    text = soup.get_text("\n", strip=True)
    for label in ("Manufactured by", "Manufacturer", "Packed by", "Marketed by", "Importer", "Customer Care"):
        m = re.search(label + r"\s*[:\-]?\s*\n?(.{8,250})", text, re.I)
        if m:
            info["business_details"].setdefault(label, _clean(m.group(1)))
    return _harvest(info)


def resolve_short_link(url):
    """amzn.in/d/xyz, dl.flipkart.com, fkrt.it -> real product URL."""
    host = urlparse(url).netloc.lower()
    if any(h in host for h in ("amzn.", "dl.flipkart", "fkrt.it", "msho.in", "bit.ly", "myntr.it")):
        _, final, _ = fetch(url)
        return final or url
    return url


def read_marketplace(url):
    url = resolve_short_link(url.strip())
    platform = detect_platform(url)
    if platform == "amazon":
        return amazon(url)
    if platform == "flipkart":
        return flipkart(url)
    if platform == "meesho":
        return meesho(url)
    return generic(url, platform)
