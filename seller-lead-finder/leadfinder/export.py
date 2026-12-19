"""Flatten lead records to CSV rows."""
import csv
import io

COLUMNS = [
    "input_url", "platform", "product_title", "seller_name", "brand", "seller_id", "seller_page",
    "website", "emails", "phones", "instagram", "facebook", "linkedin", "youtube", "twitter",
    "whatsapp", "other_social", "gstin", "business_details", "directory_listings", "notes",
]


def lead_to_row(lead):
    soc = lead.get("socials", {})
    main = ("instagram", "facebook", "linkedin", "youtube", "twitter", "whatsapp")
    return {
        "input_url": lead.get("input_url") or "",
        "platform": lead.get("platform") or "",
        "product_title": lead.get("product_title") or "",
        "seller_name": lead.get("seller_name") or "",
        "brand": lead.get("brand") or "",
        "seller_id": lead.get("seller_id") or "",
        "seller_page": lead.get("seller_page") or "",
        "website": lead.get("website") or "",
        "emails": "; ".join(e["value"] for e in lead.get("emails", [])),
        "phones": "; ".join(p["value"] for p in lead.get("phones", [])),
        **{k: "; ".join(soc.get(k, [])) for k in main},
        "other_social": "; ".join(u for k, v in soc.items() if k not in main for u in v),
        "gstin": "; ".join(lead.get("gstin", [])),
        "business_details": " | ".join(f"{k}: {v}" for k, v in lead.get("business_details", {}).items()),
        "directory_listings": "; ".join(d["url"] for d in lead.get("directory_listings", [])),
        "notes": " ".join(lead.get("notes", [])),
    }


def leads_to_csv(leads):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=COLUMNS)
    w.writeheader()
    for lead in leads:
        w.writerow(lead_to_row(lead))
    return buf.getvalue()
