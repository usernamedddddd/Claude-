"""Server-rendered storefront pages (SEO-friendly HTML; cart and checkout via small JS)."""
from __future__ import annotations

import json
from html import escape as e


def _money(c: int) -> str:
    return f"${c/100:,.2f}"


def layout(store: dict, title: str, description: str, body: str, canonical: str = "", jsonld: dict | None = None) -> str:
    pal = json.loads(store["palette"] or "{}")
    safe_ld = json.dumps(jsonld).replace("</", "<\\/") if jsonld else ""
    ld = f'<script type="application/ld+json">{safe_ld}</script>' if jsonld else ""
    s = e(store["slug"])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}">
{f'<link rel="canonical" href="{e(canonical)}">' if canonical else ''}
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}">
<link rel="icon" href="/logo/{s}.svg"><link rel="stylesheet" href="/static/store/store.css">
<style>:root{{--primary:{e(pal.get('primary', '#1f6f5c'))};--accent:{e(pal.get('accent', '#f2a541'))};
--bg:{e(pal.get('bg', '#fbfaf7'))};--ink:{e(pal.get('ink', '#1d1d1b'))}}}</style>{ld}</head>
<body data-store="{s}"><header class="top"><a class="brand" href="/s/{s}"><img src="/logo/{s}.svg" alt="" width="36" height="36">
<span>{e(store['name'])}</span></a><nav><a href="/s/{s}/track">Track order</a><a href="/s/{s}/contact">Help</a>
<a href="/s/{s}/cart" class="cart-link">Cart <span id="cart-count">0</span></a></nav></header>
<main>{body}</main>
<footer><p>{e(store['name'])} · {e(store.get('tagline') or '')}</p>
<p>Questions? <a href="/s/{s}/contact">Contact us</a>{f" or email {e(store['support_email'])}" if store.get('support_email') else ''}</p></footer>
<script src="/static/store/store.js" defer></script></body></html>"""


def home(store: dict, listings: list[dict], base_url: str) -> str:
    cols: dict[str, list] = {}
    for l in listings:
        cols.setdefault(l["collection"], []).append(l)
    sections = []
    for name, ls in cols.items():
        cards = "".join(card(store, l) for l in ls)
        sections.append(f'<section><h2>{e(name)}</h2><div class="grid">{cards}</div></section>')
    body = (f'<section class="hero"><h1>{e(store["name"])}</h1><p>{e(store.get("tagline") or "")}</p></section>'
            + ("".join(sections) or '<p class="empty">New products are on the way. Check back soon.</p>'))
    return layout(store, store.get("seo_title") or store["name"], store.get("seo_description") or "", body,
                  f"{base_url}/s/{store['slug']}",
                  {"@context": "https://schema.org", "@type": "Store", "name": store["name"],
                   "description": store.get("tagline") or ""})


def card(store: dict, l: dict) -> str:
    img = f'<img src="{e(l["image_url"])}" alt="{e(l["title"])}" loading="lazy">' if l.get("image_url") else '<div class="ph"></div>'
    was = f' <s>{_money(l["compare_at_cents"])}</s>' if l.get("compare_at_cents") else ""
    return (f'<a class="card" href="/s/{e(store["slug"])}/p/{e(l["slug"])}">{img}<h3>{e(l["title"])}</h3>'
            f'<p class="price">{_money(l["price_cents"])}{was}</p></a>')


def product(store: dict, l: dict, base_url: str) -> str:
    bullets = "".join(f"<li>{e(b)}</li>" for b in json.loads(l.get("bullets") or "[]"))
    img = f'<img src="{e(l["image_url"])}" alt="{e(l["title"])}">' if l.get("image_url") else '<div class="ph big"></div>'
    paras = "".join(f"<p>{e(p)}</p>" for p in l["description"].split("\n") if p.strip())
    was = f' <s>{_money(l["compare_at_cents"])}</s>' if l.get("compare_at_cents") else ""
    body = f"""<article class="product">{img}<div><h1>{e(l['title'])}</h1>
<p class="price big">{_money(l['price_cents'])}{was}</p><ul>{bullets}</ul>
<label>Qty <input id="qty" type="number" min="1" max="10" value="1"></label>
<button class="btn" data-add="{l['id']}" data-title="{e(l['title'])}" data-price="{l['price_cents']}">Add to cart</button>
<p class="note">Ships in about {int(l.get('shipping_days') or 12)} days with tracking.</p>{paras}</div></article>"""
    url = f"{base_url}/s/{store['slug']}/p/{l['slug']}"
    ld = {"@context": "https://schema.org", "@type": "Product", "name": l["title"], "description": l["seo_description"] or "",
          "offers": {"@type": "Offer", "price": f"{l['price_cents']/100:.2f}", "priceCurrency": store["currency"].upper(),
                     "availability": "https://schema.org/InStock", "url": url}}
    if l.get("image_url"):
        ld["image"] = l["image_url"]
    return layout(store, l["seo_title"] or l["title"], l["seo_description"] or "", body, url, ld)


def cart(store: dict, payment_mode: str) -> str:
    warn = ('<p class="banner">TEST MODE: no real payment is taken. Orders are marked paid for testing only.</p>'
            if payment_mode == "test" else
            '<p class="banner">Checkout is not available yet (no payment provider configured).</p>' if payment_mode == "none" else "")
    body = f"""<h1>Your cart</h1>{warn}<div id="cart"></div>
<form id="checkout" class="form" hidden><h2>Shipping</h2>
<input name="email" type="email" placeholder="Email" required autocomplete="email">
<input name="name" placeholder="Full name" required autocomplete="name">
<input name="line1" placeholder="Address" required autocomplete="address-line1">
<input name="line2" placeholder="Apt, suite (optional)" autocomplete="address-line2">
<div class="row"><input name="city" placeholder="City" required autocomplete="address-level2">
<input name="region" placeholder="State / region" autocomplete="address-level1"></div>
<div class="row"><input name="postal" placeholder="Postal code" required autocomplete="postal-code">
<input name="country" placeholder="Country (US)" value="US" maxlength="2" required autocomplete="country"></div>
<input name="phone" placeholder="Phone (for delivery)" autocomplete="tel">
<button class="btn" {'disabled' if payment_mode == 'none' else ''}>Continue to payment</button><p id="err" class="err" role="alert"></p></form>"""
    return layout(store, f"Cart | {store['name']}", "Your cart", body)


def track(store: dict, number: str = "") -> str:
    body = f"""<h1>Track your order</h1><form id="track" class="form">
<input name="number" placeholder="Order number (e.g. D241201ABC123)" value="{e(number)}" required>
<input name="email" type="email" placeholder="Email used at checkout" required>
<button class="btn">Look up</button></form><div id="result" aria-live="polite"></div>"""
    return layout(store, f"Track order | {store['name']}", "Track your order", body)


def contact(store: dict) -> str:
    body = """<h1>Contact us</h1><form id="contact" class="form">
<input name="email" type="email" placeholder="Your email" required>
<input name="order_number" placeholder="Order number (optional)">
<input name="subject" placeholder="Subject" required>
<textarea name="body" rows="6" placeholder="How can we help?" required></textarea>
<button class="btn">Send</button></form><div id="result" aria-live="polite"></div>"""
    return layout(store, f"Contact | {store['name']}", "Contact customer support", body)
