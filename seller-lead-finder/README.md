# Seller Lead Finder

Paste a product link from **Amazon, Flipkart, Meesho, Myntra, Snapdeal, Ajio, JioMart, Nykaa**
(or any shop). The tool finds who sells it and collects the seller's **public** contact details:

| What | Where it comes from |
|---|---|
| Seller name, seller ID, seller page | The product page |
| Business name and address, GSTIN | Amazon seller profile page (`/sp?seller=…`) |
| Packer, manufacturer, importer name + address + phone | "Manufacturer info" on the listing (required by Indian e-commerce rules) |
| Website | Web search, matched against the seller and brand name |
| Emails and phone numbers | Listing text, the website's home, contact and about pages, search snippets, business directories (JustDial, IndiaMart, …) |
| Instagram, Facebook, LinkedIn, YouTube, X, WhatsApp | Links on the website, and web search |

Every email and phone number shows where it was found, so you can judge how reliable it is.

## Install

```bash
cd seller-lead-finder
pip install -r requirements.txt
```

## Use it in the browser

```bash
python app.py
```

Open http://127.0.0.1:5000, paste one or more links (one per line) and click **Find seller details**.
Click **Download CSV** to save all results.

## Use it from the command line

```bash
python cli.py "https://www.flipkart.com/.../p/itm..."
python cli.py "https://amzn.in/d/xxxx" "https://www.meesho.com/.../p/xxxx"
python cli.py -f links.txt -o leads.csv        # many links, save to CSV (or .json)
python cli.py --seller "Jaidev Mal And Sons"   # search by name only
python cli.py --quick "<link>"                  # skip opening websites (faster)
```

## Better search results (recommended)

Without a key the tool uses free DuckDuckGo search, which limits how often you can search:
after a few links in a row it can return nothing for a few minutes.
For steady results, set **one** search API key before you start the app:

| Service | Free allowance | Setting |
|---|---|---|
| [Serper.dev](https://serper.dev) (Google results) | 2,500 searches | `SERPER_API_KEY` |
| [Brave Search API](https://brave.com/search/api/) | free plan | `BRAVE_API_KEY` |
| [Google Programmable Search](https://developers.google.com/custom-search/v1/overview) | 100 a day | `GOOGLE_API_KEY` and `GOOGLE_CSE_ID` |

```bash
export SERPER_API_KEY=your_key        # Windows: set SERPER_API_KEY=your_key
python app.py
```

## Known limits

- **Meesho** blocks automated page reading, so it usually can't read the seller's name.
  Open the product, copy the name under "Sold by" and type it in the **Seller / brand name** box.
- **Amazon** sometimes shows a captcha to automated requests. The result then says so. Wait a few
  minutes, or type the seller name shown under "Sold by" into the name box.
- Small sellers often have no website. Their phone number usually comes from the packer or
  manufacturer details on the listing, or from directory listings.
- Search matches by name, so a common name can bring up a different business. Check each
  detail before you use it.

## Use responsibly

The tool only reads pages that anyone can open, and it doesn't log in anywhere.
When you contact sellers, follow the marketplaces' terms of use and India's rules on
promotional calls and messages (TRAI DND / TCCCPR) and personal data (DPDP Act 2023):
say who you are, and stop contacting anyone who asks you to.
