"""Store builder: brand, palette, logo SVG, SEO, and product listings."""
from __future__ import annotations

import hashlib
import html
import json
import re
import sqlite3
import time

from . import db, llm, pricing, shopify

PALETTES = [
    {"primary": "#1f6f5c", "accent": "#f2a541", "bg": "#fbfaf7", "ink": "#1d1d1b"},
    {"primary": "#2d4bd8", "accent": "#ff7a59", "bg": "#f8f9fc", "ink": "#111827"},
    {"primary": "#7a3e9d", "accent": "#f5c542", "bg": "#fcfaff", "ink": "#1f1430"},
    {"primary": "#b4442a", "accent": "#2a7fb4", "bg": "#fffaf6", "ink": "#2b1d17"},
    {"primary": "#0f766e", "accent": "#e11d48", "bg": "#f7fbfb", "ink": "#0b1f1e"},
]
PREFIX = ["Nova", "Kind", "True", "Bright", "Happy", "Urban", "Wild", "Simple", "Good", "North"]
SUFFIX = {"pet": ["Paws", "Tails", "Pack", "Den"], "home": ["Nest", "Habit", "Hearth", "Haven"],
          "kitchen": ["Pantry", "Kitchen Co", "Table"], "fitness": ["Motion", "Strong", "Form"],
          "automotive": ["Drive", "Garage", "Road"], "beauty": ["Glow", "Ritual", "Skin Lab"],
          "electronics": ["Gear", "Circuit", "Volt"], "general": ["Goods", "Supply", "Co"]}


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "item"


def brand_options(niche: str, n: int = 6) -> list[str]:
    """Deterministic name ideas (owner still checks trademarks/domains)."""
    key = niche.lower().split()[0] if niche else "general"
    suffixes = SUFFIX.get(key, SUFFIX["general"])
    h = int(hashlib.sha256(niche.encode()).hexdigest(), 16)
    out = []
    for i in range(n):
        out.append(f"{PREFIX[(h >> (i * 4)) % len(PREFIX)]} {suffixes[(h >> (i * 3 + 1)) % len(suffixes)]}")
    return list(dict.fromkeys(out))


def logo_svg(name: str, palette: dict) -> str:
    initials = "".join(w[0] for w in name.split()[:2]).upper()
    p = palette
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="{html.escape(name)} logo">'
            f'<rect width="64" height="64" rx="16" fill="{p["primary"]}"/>'
            f'<circle cx="50" cy="14" r="6" fill="{p["accent"]}"/>'
            f'<text x="32" y="42" text-anchor="middle" font-family="Georgia,serif" font-size="26" '
            f'font-weight="700" fill="#fff">{html.escape(initials)}</text></svg>')


def create_store(conn: sqlite3.Connection, name: str, niche: str, support_email: str, actor: str,
                 currency: str = "usd", platform: str = "own") -> dict:
    if platform not in ("own", "shopify"):
        raise ValueError("platform must be own or shopify")
    slug = slugify(name)
    if db.row(conn, "SELECT 1 FROM stores WHERE slug=?", slug):
        raise ValueError(f"store slug {slug} already exists")
    palette = PALETTES[int(hashlib.sha256(slug.encode()).hexdigest(), 16) % len(PALETTES)]
    tagline_fb = f"Well-made {niche.lower()} essentials, shipped to your door."
    tagline, _ = llm.generate_or(conn, "You write short, honest e-commerce taglines. No hype words, no claims you can't back.",
                                 f"One tagline (max 12 words) for a store called {name} selling {niche}. Reply with the tagline only.",
                                 tagline_fb, 100)
    tagline = tagline.strip().strip('"')[:120]
    sid = conn.execute(
        "INSERT INTO stores(slug, name, niche, tagline, palette, seo_title, seo_description, currency, support_email, "
        "platform, created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        (slug, name, niche, tagline, json.dumps(palette), f"{name} | {niche}", f"{name}: {tagline}"[:160],
         currency, support_email, platform, time.time()),
    ).lastrowid
    db.audit(conn, actor, "store.create", slug)
    return db.row(conn, "SELECT * FROM stores WHERE id=?", sid)


def _template_copy(p: dict) -> dict:
    title = re.sub(r"\s+", " ", p["title"]).strip()
    title = title[:80]
    feats = [f"Ships in about {p['shipping_days']} days"]
    if p.get("description"):
        feats.insert(0, p["description"].split(".")[0][:120])
    return {
        "title": title,
        "description": (p.get("description") or f"{title}. Chosen for everyday use and fair value."),
        "bullets": feats,
        "seo_title": f"{title}"[:60],
        "seo_description": (p.get("description") or title)[:155],
    }


def listing_copy(conn: sqlite3.Connection, p: dict) -> tuple[dict, str]:
    fb = _template_copy(p)
    prompt = (
        "Write product page copy as JSON with keys title (<=70 chars), description (2 short paragraphs), "
        "bullets (3-5 strings), seo_title (<=60 chars), seo_description (<=155 chars). "
        "Only use facts given below; do not invent materials, certifications, sizes or health claims.\n\n"
        f"Supplier title: {p['title']}\nCategory: {p['category']}\nSupplier description: {(p.get('description') or '')[:1500]}\n"
        f"Shipping time: about {p['shipping_days']} days"
    )
    text, src = llm.generate_or(conn, "You are a careful e-commerce copywriter. Output JSON only.", prompt, "", 1200)
    if src == "claude":
        try:
            m = re.search(r"\{.*\}", text, re.S)
            data = json.loads(m.group(0)) if m else {}
            if all(k in data for k in fb) and isinstance(data["bullets"], list):
                return {k: data[k] if k == "bullets" else str(data[k]) for k in fb}, "claude"
        except (json.JSONDecodeError, AttributeError):
            pass
    return fb, "template"


def list_product(conn: sqlite3.Connection, store_id: int, product_id: int, actor: str,
                 collection: str | None = None, publish: bool = False) -> dict:
    p = db.row(conn, "SELECT * FROM products WHERE id=?", product_id)
    if not p:
        raise ValueError("product not found")
    if db.row(conn, "SELECT 1 FROM listings WHERE store_id=? AND product_id=?", store_id, product_id):
        raise ValueError("product already listed in this store")
    q = pricing.quote(p["cost_cents"], p["shipping_cents"], p["competitor_price_cents"])
    if q.profit_cents <= 0:
        raise ValueError("product is unprofitable at the target price; adjust costs or margin first")
    copy, src = listing_copy(conn, p)
    slug = slugify(copy["title"])
    if db.row(conn, "SELECT 1 FROM listings WHERE store_id=? AND slug=?", store_id, slug):
        slug = f"{slug}-{product_id}"
    lid = conn.execute(
        "INSERT INTO listings(store_id, product_id, slug, title, description, bullets, seo_title, seo_description, "
        "collection, price_cents, compare_at_cents, status, updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (store_id, product_id, slug, copy["title"], copy["description"], json.dumps(copy["bullets"]),
         copy["seo_title"], copy["seo_description"], collection or p["category"].title(), q.price_cents,
         q.compare_at_cents, "published" if publish else "draft", time.time()),
    ).lastrowid
    store = db.row(conn, "SELECT platform FROM stores WHERE id=?", store_id)
    if store and store["platform"] == "shopify":
        try:
            shopify.push_listing(conn, lid)
        except shopify.ShopifyError:
            # Nothing in Shopify yet: drop the row so listing again starts clean. Otherwise keep it
            # so "Retry Shopify" finishes the push without creating a duplicate product.
            conn.execute("DELETE FROM listings WHERE id=? AND shopify_product_id IS NULL", (lid,))
            raise
    conn.execute("UPDATE products SET status='approved' WHERE id=? AND status='candidate'", (product_id,))
    db.audit(conn, actor, "listing.create", f"store {store_id}", {"product": product_id, "copy": src})
    return db.row(conn, "SELECT * FROM listings WHERE id=?", lid)


def track_view(conn: sqlite3.Connection, store_id: int) -> None:
    conn.execute("INSERT INTO page_views(store_id, day, views) VALUES (?, date('now'), 1) "
                 "ON CONFLICT(store_id, day) DO UPDATE SET views=views+1", (store_id,))
