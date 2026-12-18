# PartsFlip GY

Phone-friendly web app for reselling Alibaba car parts on Facebook Marketplace in Guyana. Installs to the home screen and works offline.

**Parts**
- Landed cost per unit in GYD: Alibaba price, supplier shipping, freight (air or sea per lb), customs duty (default or per part) and 14% VAT.
- Suggested asking price from your target margin, with quick-sale / target / premium tiers. Tap a tier to use it.
- Photos per part (stored on the phone in IndexedDB), shared with the listing through the phone's share sheet.
- Copy listing, Share, or send to WhatsApp. Condition: Brand New, Foreign Used or Used.
- Log FB prices you see; the card shows the average of the last 5.
- Reorder alert for parts that sell and have few left, with a link back to Alibaba.

**Price**: USD to GYD converter. Enter an FB price to get the most you can pay on Alibaba.

**Sales**
- Sales log: date, units, price, buyer, WhatsApp and delivered status.
- Sales and profit by month, and fastest sellers (days from listed to sold).
- Customer requests: what people ask for, with a WhatsApp link when you have it.

**More**
- Shipments: enter the forwarder's real bill and fees; they are split across the shipment's parts by weight.
- Best parts to buy: 17 fast-wearing parts for cars common in Guyana, ranked for your rates. Prices are rough estimates; check real quotes.
- Your rates, and a backup (JSON with photos) to export and import.

Duty is charged on cost + freight; VAT on cost + freight + duty. Default rates are placeholders: set your real ones. Duty differs by part type, so check the GRA tariff.

## Run

Serve the folder over HTTP (ES modules don't load from `file://`):

    python3 -m http.server -d partsflip 8000

Then open http://localhost:8000. To install on a phone, host it over HTTPS (GitHub Pages, Netlify) and use "Add to Home Screen".

## Test

    node --test partsflip/tests/*.test.mjs
