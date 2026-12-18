# PartsFlip GY

Phone-friendly web app for reselling car parts bought from China (Alibaba, AliExpress, 1688...) on FB Marketplace, WhatsApp, eBay, Amazon or any online channel, in Guyana and worldwide. Installs to the home screen and works offline.

**Parts**
- Landed cost per unit in GYD: Alibaba price, supplier shipping, freight (air or sea per lb), customs duty (default or per part) and 14% VAT.
- Suggested asking price from your target margin, with quick-sale / target / premium tiers. Tap a tier to use it.
- Photos per part (stored on the phone in IndexedDB), shared with the listing through the phone's share sheet.
- Copy listing, Share, or send to WhatsApp. Turn on "I ship abroad" to add a worldwide-shipping line. Condition: Brand New, Foreign Used or Used.
- Log FB prices you see; the card shows the average of the last 5.
- Reorder alert for parts that sell and have few left, with a link back to the supplier.
- Reorder makes a new batch of the part with its own price, quantity and shipment, so stock you already have keeps its cost and past profit doesn't change. Cards show "batch 2 of 2".
- Lowest price to accept when haggling (your minimum margin), with a warning in the sale form.
- Sort by newest, profit, ROI, fewest left or slowest to sell.

**Automatic**
- USD rate updates daily from open.er-api.com (free, no key), plus an optional % for cambio rates. Turn it off to set the rate by hand. Offline, the last rate is kept.
- Slow-to-sell alert: a listing with no sale or repost for 14 days gets a suggested 10% price cut (never under your lowest price) and a "Reposted" button.
- Customers waiting: when a part matches an open request, the app shows it with a ready WhatsApp message.
- Marking a shipment "Arrived" moves its ordered parts to "in stock".

**Price**: USD to GYD converter. Enter an FB price to get the most you can pay on Alibaba.

**Ship**
- Incoming (from suppliers): each China order with supplier, order #, forwarder, tracking and expected arrival, moved step by step: ordered, paid, shipped, at forwarder, to Guyana, customs, arrived. Late orders are flagged. Arrived moves its parts to "in stock". The forwarder's real bill and fees are split across the shipment's parts by weight.
- Outgoing (to buyers abroad): sales shipped to other countries with courier, tracking, shipping paid vs charged, buyer-paid status and stage (packed, shipped, in transit, delivered). Shows the total in USD and a WhatsApp update with the tracking link. Shipping profit counts in your profit.
- Tracking links open 17track, which covers China Post, Cainiao, DHL, FedEx and EMS.

**Sales**
- Sales log: date, units, price, buyer, WhatsApp, delivered status, and the channel it sold on (FB, WhatsApp, Instagram, eBay, Amazon, own site...). Platform fee % per sale comes off profit; the app remembers each channel's fee.
- Sales by channel: units, sales and fees.
- Sales and profit by month, and fastest sellers (days from listed to sold).
- Orders with several parts: add more parts to one sale; they share one receipt and one overseas shipment.
- Deposits: enter "Paid so far" when a buyer pays part now. "Owed to you" lists what is still due, with a WhatsApp reminder and a Payment button; receipts show paid and balance due.
- Returns: units back, refund, and whether the part goes back in stock (otherwise it is written off at cost).
- Receipts: send by WhatsApp, copy, or print / save as PDF. Set your business name under Your rates.
- Business expenses (ads, data, gas, packaging...): they come off profit, by month and overall.
- Buyers: everyone you sold to, with orders, spend, last purchase and a WhatsApp link. Repeat buyers are marked.
- Download sales and expenses as CSV for Excel or Google Sheets.
- Customer requests: what people ask for, with a WhatsApp link when you have it.

**More**
- Where to buy in China: Alibaba, AliExpress, 1688 (with an agent), Made-in-China, DHgate, Global Sources and Superbuy, with tips. Each buy idea has search links.
- Most popular parts to resell, with a Guyana / Global switch: 17 parts for cars common in Guyana (FB, WhatsApp) and 16 for online sales worldwide (eBay, Amazon), ranked for your rates. Prices and demand are rough estimates, not live data.
- Your rates, and a backup (JSON with photos) to export and import. The Parts tab reminds you when you haven't backed up for 7 days; on phones that allow it, the backup opens the share sheet so you can save it to Google Drive or WhatsApp. The backup and the CSV files hold buyer names and phone numbers: keep them private.

Duty is charged on cost + freight; VAT on cost + freight + duty. Default rates are placeholders: set your real ones. Duty differs by part type, so check the GRA tariff.

## Run

Serve the folder over HTTP (ES modules don't load from `file://`):

    python3 -m http.server -d partsflip 8000

Then open http://localhost:8000. To install on a phone, open it over HTTPS and use "Add to Home Screen".

The workflow `.github/workflows/dealbot-pages.yml` publishes it to GitHub Pages at `https://<user>.github.io/<repo>/partsflip/` from the default branch (one-time setup: repo Settings → Pages → Source: "GitHub Actions"). Each phone keeps its own data: nothing is sent to the site.

## Test

    node --test partsflip/tests/*.test.mjs          # logic
    node --test partsflip/tests/browser.e2e.mjs     # whole app in Chromium (needs Playwright)

CI runs both on pull requests and before each deploy.
