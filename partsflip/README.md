# PartsFlip GY

Phone-friendly web app for reselling Alibaba car parts on Facebook Marketplace in Guyana.

- **Landed cost per unit in GYD:** Alibaba price, supplier shipping, forwarder freight per lb, customs duty and 14% VAT.
- **Price converter (USD → GYD):** enter an Alibaba price and get landed cost plus three asking prices (quick sale 20%, your target, premium 50%). Enter a price seen on FB and it works backwards to the most you can pay on Alibaba.
- **Buy ideas:** 17 fast-wearing parts for cars common in Guyana, ranked by demand and how much of the cost goes to freight at your rates. Prices are rough estimates; check real quotes.
- **Asking price:** suggested from your target margin, rounded up (default: nearest $500 GYD). Tap a price tier to use it.
- **FB listing text:** title (100-character limit) and description with fitment, part #, price, pickup and WhatsApp, copied with one tap.
- **Stock tracking:** status (sourcing, ordered, in stock, listed, sold), "Sold 1" button, totals for invested, stock, sales and profit, ROI per part, and top sellers.
- **Backup:** JSON export and import. Data is stored only in this browser (localStorage).

Duty is charged on cost + freight; VAT on cost + freight + duty. Defaults (rate 210, freight US$4.50/lb, duty 20%) are placeholders: set your real rates in Settings. Duty differs by part type, so check the GRA tariff.

## Run

Serve the folder over HTTP (ES modules don't load from `file://`):

    python3 -m http.server -d partsflip 8000

Then open http://localhost:8000. Any static host (GitHub Pages, Netlify) works too.

## Test

    node --test partsflip/tests/*.test.mjs
