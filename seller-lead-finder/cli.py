#!/usr/bin/env python3
"""Command line: find seller leads from product links.

  python cli.py "https://www.flipkart.com/.../p/itm..."
  python cli.py --seller "Jaidev Mal And Sons"
  python cli.py -f links.txt -o leads.csv
"""
import argparse
import json
import sys

from leadfinder import find_lead
from leadfinder.export import leads_to_csv


def main():
    ap = argparse.ArgumentParser(description="Find public contact details of marketplace sellers.")
    ap.add_argument("urls", nargs="*", help="product links (Amazon, Flipkart, Meesho, Myntra, ...)")
    ap.add_argument("-f", "--file", help="text file with one product link per line")
    ap.add_argument("-s", "--seller", help="seller / brand name (use when the page blocks reading)")
    ap.add_argument("-o", "--output", help="write results to .csv or .json")
    ap.add_argument("--quick", action="store_true", help="skip reading websites (faster)")
    args = ap.parse_args()

    urls = list(args.urls)
    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            urls += [l.strip() for l in fh if l.strip() and not l.startswith("#")]
    if not urls and not args.seller:
        ap.error("give at least one product link or --seller")

    log = lambda m: print("  ..", m, file=sys.stderr)  # noqa: E731
    leads = []
    for u in urls or [None]:
        leads.append(find_lead(u, seller_name=args.seller, deep=not args.quick, log=log))
        print_lead(leads[-1])

    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="") as fh:
            if args.output.lower().endswith(".json"):
                json.dump(leads, fh, indent=2, ensure_ascii=False)
            else:
                fh.write(leads_to_csv(leads))
        print(f"\nSaved {len(leads)} lead(s) to {args.output}")


def print_lead(l):
    print("\n" + "=" * 70)
    print(f"Product : {l.get('product_title') or '-'}  [{l.get('platform') or 'manual'}]")
    print(f"Seller  : {l.get('seller_name') or '-'}   Brand: {l.get('brand') or '-'}")
    if l.get("seller_page"):
        print(f"Seller page: {l['seller_page']}")
    for k, v in l.get("business_details", {}).items():
        print(f"  {k}: {v}")
    if l.get("gstin"):
        print(f"GSTIN   : {', '.join(l['gstin'])}")
    print(f"Website : {l.get('website') or '-'}")
    print("Phones  : " + (", ".join(f"{p['value']} ({p['source']})" for p in l["phones"]) or "-"))
    print("Emails  : " + (", ".join(f"{e['value']} ({e['source']})" for e in l["emails"]) or "-"))
    for net, urls in l.get("socials", {}).items():
        print(f"{net.title():8}: {', '.join(urls)}")
    for d in l.get("directory_listings", []):
        print(f"Listing : {d['url']}")
    for n in l.get("notes", []):
        print(f"Note    : {n}")


if __name__ == "__main__":
    main()
