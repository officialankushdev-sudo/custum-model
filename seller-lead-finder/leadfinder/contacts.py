"""Pull emails, phone numbers, social profiles and GSTINs out of text / HTML."""
import re
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,10}")
# Indian mobiles (+91 / 0 / bare 10-digit starting 6-9) and 1800 toll free numbers.
PHONE_RE = re.compile(
    r"(?<![\d])(?:(?:\+|00)?91[\s\-.]?|0)?([6-9]\d{2}[\s\-.]?\d{3}[\s\-.]?\d{4}|[6-9]\d{4}[\s\-.]?\d{5})(?![\d])"
)
TOLLFREE_RE = re.compile(r"(?<![\d])(1800[\s\-]?\d{3}[\s\-]?\d{3,4})(?![\d])")
GSTIN_RE = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b")

BAD_EMAIL_PARTS = (
    "example.", "sentry", "wixpress", "@2x", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg",
    "domain.com", "email.com", "yourname", "u003e", "flipkart.com", "amazon.", "meesho.com",
    "myntra.com", "snapdeal.com", "bing.com", "duckduckgo", "w3.org", "schema.org", "godaddy",
    "shopify.com", "cloudflare", "noreply", "no-reply", "@sentry", "jquery", "bootstrap",
)

SOCIAL_HOSTS = {
    "instagram": ("instagram.com",),
    "facebook": ("facebook.com", "fb.com", "fb.me"),
    "linkedin": ("linkedin.com",),
    "youtube": ("youtube.com", "youtu.be"),
    "twitter": ("twitter.com", "x.com"),
    "whatsapp": ("wa.me", "whatsapp.com", "api.whatsapp.com"),
    "pinterest": ("pinterest.com", "pinterest.in"),
    "telegram": ("t.me", "telegram.me"),
}
# Paths that are never a business profile.
SOCIAL_JUNK = (
    "/sharer", "/share", "/intent", "/plugins", "/dialog", "/hashtag", "/explore", "/login",
    "/policies", "/legal", "/help", "/watch?", "/embed", "/p/", "/reel/", "/status/", "/tr?",
    "/privacy", "/terms", "/about/", "/home.php", "/search", "/results", "/channel/UC-lHJZR3Gqxm24_Vd_AJ5Yw",
)
SOCIAL_SELF = ("flipkart", "amazon", "meesho", "myntra", "snapdeal", "ajio", "nykaa", "shopify", "wix")


def clean_email(e):
    e = e.strip(".,;:()[]<>\"'").lower()
    if any(p in e for p in BAD_EMAIL_PARTS):
        return None
    local, _, domain = e.partition("@")
    if not local or "." not in domain or len(e) > 80:
        return None
    return e


def normalize_phone(raw):
    digits = re.sub(r"\D", "", raw)
    if digits.startswith("1800"):
        return digits
    if len(digits) > 10 and digits.endswith(digits[-10:]):
        digits = digits[-10:]
    if len(digits) == 10 and digits[0] in "6789":
        if len(set(digits)) <= 2:  # 9999999999 style placeholders
            return None
        return "+91" + digits
    return None


def emails_in(text):
    out = []
    for m in EMAIL_RE.findall(text or ""):
        e = clean_email(m)
        if e and e not in out:
            out.append(e)
    return out


def phones_in(text):
    out = []
    for m in PHONE_RE.finditer(text or ""):
        p = normalize_phone(m.group(0))
        if p and p not in out:
            out.append(p)
    for m in TOLLFREE_RE.finditer(text or ""):
        p = normalize_phone(m.group(1))
        if p and p not in out:
            out.append(p)
    return out


def gstins_in(text):
    return sorted(set(GSTIN_RE.findall(text or "")))


def classify_social(url):
    """Return social network name for a profile URL, or None."""
    try:
        u = urlparse(url)
    except ValueError:
        return None
    host = (u.netloc or "").lower().removeprefix("www.").removeprefix("m.").removeprefix("in.")
    for name, hosts in SOCIAL_HOSTS.items():
        if any(host == h or host.endswith("." + h) for h in hosts):
            path = u.path or "/"
            full = path + ("?" + u.query if u.query else "")
            if name != "whatsapp":
                if path in ("", "/") or any(j in full for j in SOCIAL_JUNK):
                    return None
                first = path.strip("/").split("/")[0].lower()
                if first in SOCIAL_SELF:
                    return None
            return name
    return None


def canonical_social(url):
    u = urlparse(url)
    host = u.netloc.lower().removeprefix("m.")
    path = u.path.rstrip("/")
    if classify_social(url) == "whatsapp":
        return url
    return f"https://{host}{path}"


def extract_from_html(html, base_url=""):
    """Return dict(emails, phones, socials{name:[urls]}, links[(text,href)], text)."""
    soup = BeautifulSoup(html or "", "lxml")
    for t in soup(["script", "style", "noscript"]):
        # keep JSON-LD, it often carries telephone/email
        if t.name == "script" and t.get("type") == "application/ld+json":
            continue
        t.decompose()
    text = soup.get_text(" ", strip=True)
    emails, phones = emails_in(text), phones_in(text)
    socials, links = {}, []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.lower().startswith("mailto:"):
            e = clean_email(href[7:].split("?")[0])
            if e and e not in emails:
                emails.append(e)
            continue
        if href.lower().startswith("tel:"):
            p = normalize_phone(href[4:])
            if p and p not in phones:
                phones.append(p)
            continue
        full = urljoin(base_url, href)
        net = classify_social(full)
        if net:
            c = canonical_social(full)
            if net == "whatsapp":
                m = re.search(r"(?:phone=|wa\.me/)(\+?\d{10,13})", full)
                if m:
                    p = normalize_phone(m.group(1))
                    if p and p not in phones:
                        phones.append(p)
            socials.setdefault(net, [])
            if c not in socials[net]:
                socials[net].append(c)
        links.append((a.get_text(" ", strip=True)[:60], full))
    return {"emails": emails, "phones": phones, "socials": socials, "links": links, "text": text}
