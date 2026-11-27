"""Price tracker: scrapes book prices from books.toscrape.com (a site built for
scraping practice), saves them to CSV, and reports any price changes since
the last run.

Usage:
    pip install -r requirements.txt
    python tracker.py --pages 3
"""
import argparse
import csv
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://books.toscrape.com/catalogue/"
HEADERS = {"User-Agent": "price-tracker-demo/1.0"}
OUT = Path(__file__).with_name("prices.csv")


def scrape_page(n: int) -> list[dict]:
    url = urljoin(BASE, f"page-{n}.html")
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    rows = []
    for card in soup.select("article.product_pod"):
        link = card.h3.a
        price = card.select_one(".price_color").text.strip().lstrip("Â£")
        rows.append({
            "title": link["title"],
            "url": urljoin(BASE, link["href"]),
            "price_gbp": float(price),
            "in_stock": "In stock" in card.select_one(".availability").text,
        })
    return rows


def load_previous() -> dict[str, float]:
    if not OUT.exists():
        return {}
    with OUT.open(newline="", encoding="utf-8") as f:
        return {r["url"]: float(r["price_gbp"]) for r in csv.DictReader(f)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pages", type=int, default=2, help="catalogue pages to scrape (1-50)")
    args = ap.parse_args()

    previous = load_previous()
    items = []
    for n in range(1, args.pages + 1):
        try:
            items.extend(scrape_page(n))
        except requests.RequestException as e:
            print(f"Page {n} failed: {e}", file=sys.stderr)
    if not items:
        print("Nothing scraped. Check your internet connection.", file=sys.stderr)
        return 1

    stamp = datetime.now().isoformat(timespec="seconds")
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["title", "url", "price_gbp", "in_stock", "checked_at"])
        w.writeheader()
        for it in items:
            w.writerow({**it, "checked_at": stamp})

    changes = [(it, previous[it["url"]]) for it in items
               if it["url"] in previous and previous[it["url"]] != it["price_gbp"]]
    print(f"Saved {len(items)} products to {OUT.name}.")
    for it, old in changes:
        arrow = "dropped" if it["price_gbp"] < old else "rose"
        print(f"  {it['title'][:50]}: price {arrow} £{old:.2f} -> £{it['price_gbp']:.2f}")
    if previous and not changes:
        print("No price changes since last run.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
