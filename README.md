# Price Tracker Scraper

Collects product prices into a CSV and reports which prices changed since the last run.
Demo target: books.toscrape.com, a sandbox site made for scraping practice.

```bash
pip install -r requirements.txt
python tracker.py --pages 3
```

Output: `prices.csv` (title, url, price, stock, timestamp). Run it again later to see price drops.

Adapting it to another store takes changing the CSS selectors in `scrape_page()`.
