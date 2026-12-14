"""Marketing: creatives (scripts, ad copy, emails, promo graphics), campaigns, spend, budget advice.

No ad platform is called. Campaigns launch only after an owner approves the
budget, and the owner starts them in TikTok/Meta Ads Manager. Spend comes back
in through CSV import or manual entry, and orders attribute via ?utm_campaign=.
"""
from __future__ import annotations

import csv
import html
import io
import json
import re
import secrets
import sqlite3
import time
from decimal import Decimal, InvalidOperation

from . import db, llm, orders, pricing

CHANNELS = {"tiktok", "instagram", "facebook", "google", "email", "other"}


def _listing(conn: sqlite3.Connection, listing_id: int) -> dict:
    l = db.row(conn, "SELECT l.*, s.name AS store_name, s.slug AS store_slug, s.palette, p.cost_cents, p.shipping_cents "
                     "FROM listings l JOIN stores s ON s.id=l.store_id JOIN products p ON p.id=l.product_id WHERE l.id=?",
               listing_id)
    if not l:
        raise ValueError("listing not found")
    return l


def promo_svg(l: dict) -> str:
    pal = json.loads(l["palette"] or "{}")
    title = html.escape(l["title"][:48])
    price = f"${l['price_cents']/100:.2f}"
    was = f'<text x="540" y="760" font-size="44" fill="#ffffffaa" text-anchor="middle" text-decoration="line-through">${l["compare_at_cents"]/100:.2f}</text>' \
        if l.get("compare_at_cents") else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080">'
            f'<rect width="1080" height="1080" fill="{pal.get("primary", "#1f6f5c")}"/>'
            f'<circle cx="900" cy="180" r="220" fill="{pal.get("accent", "#f2a541")}" opacity=".9"/>'
            f'<text x="540" y="420" font-family="Georgia,serif" font-size="64" font-weight="700" fill="#fff" '
            f'text-anchor="middle">{title}</text>'
            f'<text x="540" y="680" font-family="Helvetica,Arial,sans-serif" font-size="120" font-weight="800" '
            f'fill="#fff" text-anchor="middle">{price}</text>{was}'
            f'<text x="540" y="980" font-family="Helvetica,Arial,sans-serif" font-size="40" fill="#fff" '
            f'text-anchor="middle">{html.escape(l["store_name"])}</text></svg>')


def _templates(l: dict) -> dict:
    t, price = l["title"], f"${l['price_cents']/100:.2f}"
    bullets = json.loads(l["bullets"] or "[]")
    b1 = bullets[0] if bullets else t
    return {
        "tiktok_script": (f"HOOK (0-2s): Show the problem {t} solves, close-up.\n"
                          f"BEAT 2 (2-6s): Unbox / first use of {t}. On-screen text: \"{b1}\".\n"
                          f"BEAT 3 (6-12s): Result shot. Voiceover: \"Wish I'd found this sooner.\"\n"
                          f"CTA (12-15s): \"{price} at {l['store_name']} - link in bio.\""),
        "reels_script": (f"Scene 1: Before/after split screen featuring {t}.\nScene 2: 3 quick cuts of key features.\n"
                         f"Scene 3: Price card {price}. Caption: \"{b1}\" #musthave"),
        "ad_copy": json.dumps([
            {"headline": t[:40], "primary": f"{b1}. Now {price}.", "cta": "Shop now"},
            {"headline": f"Meet your new favorite {t.split()[0].lower()}", "primary": f"{t}: {price}, tracked shipping.", "cta": "Learn more"},
            {"headline": f"{price} {t[:28]}", "primary": "Simple, useful, and fairly priced.", "cta": "Shop now"},
        ]),
        "email": (f"Subject: {t} is here\n\nHi there,\n\n{l['description'][:400]}\n\n"
                  f"Get it for {price}.\n\nThe {l['store_name']} team"),
    }


def generate_creatives(conn: sqlite3.Connection, listing_id: int, campaign_id: int | None = None) -> list[dict]:
    l = _listing(conn, listing_id)
    fb = _templates(l)
    prompt = ("Write marketing assets as JSON with keys tiktok_script, reels_script (strings, shot-by-shot with timings), "
              "ad_copy (array of 3 objects with headline<=40 chars, primary<=125 chars, cta), email (string starting "
              "with 'Subject:'). Only use these facts; no fake reviews, no invented discounts, no health or safety claims.\n"
              f"Product: {l['title']}\nPrice: ${l['price_cents']/100:.2f}\nStore: {l['store_name']}\n"
              f"Description: {l['description'][:1200]}\nBullets: {l['bullets']}")
    text, src = llm.generate_or(conn, "You are a direct-response marketer who never makes unverifiable claims. Output JSON only.",
                                prompt, "", 2500)
    assets = fb
    if src == "claude":
        try:
            m = re.search(r"\{.*\}", text, re.S)
            data = json.loads(m.group(0)) if m else {}
            if all(k in data for k in fb):
                assets = {k: v if isinstance(v, str) else json.dumps(v) for k, v in data.items() if k in fb}
            else:
                src = "template"
        except json.JSONDecodeError:
            src = "template"
    assets["promo_svg"] = promo_svg(l)
    now = time.time()
    out = []
    for kind, content in assets.items():
        cid = conn.execute("INSERT INTO creatives(campaign_id, listing_id, kind, content, source, created_at) VALUES (?,?,?,?,?,?)",
                           (campaign_id, listing_id, kind, content, "template" if kind == "promo_svg" else src, now)).lastrowid
        out.append({"id": cid, "kind": kind, "source": src, "content": content})
    return out


def create_campaign(conn: sqlite3.Connection, store_id: int, listing_id: int | None, name: str, channel: str,
                    daily_budget_cents: int, actor: str) -> dict:
    if channel not in CHANNELS:
        raise ValueError(f"channel must be one of {sorted(CHANNELS)}")
    if daily_budget_cents < 0:
        raise ValueError("budget must be >= 0")
    utm = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] + "-" + secrets.token_hex(2)
    cid = conn.execute("INSERT INTO campaigns(store_id, listing_id, name, channel, utm, daily_budget_cents, created_at) "
                       "VALUES (?,?,?,?,?,?,?)", (store_id, listing_id, name[:100], channel, utm, daily_budget_cents,
                                                  time.time())).lastrowid
    db.audit(conn, actor, "campaign.create", name, {"budget": daily_budget_cents})
    return db.row(conn, "SELECT * FROM campaigns WHERE id=?", cid)


def request_launch(conn: sqlite3.Connection, campaign_id: int, actor: str) -> int | None:
    c = db.row(conn, "SELECT * FROM campaigns WHERE id=?", campaign_id)
    if not c or c["status"] not in ("draft", "paused"):
        raise ValueError("only draft or paused campaigns can be submitted")
    conn.execute("UPDATE campaigns SET status='pending_approval' WHERE id=?", (campaign_id,))
    return orders.request_approval(conn, "ad_budget", "campaign", campaign_id, c["daily_budget_cents"],
                                   f"Launch campaign '{c['name']}' on {c['channel']} at ${c['daily_budget_cents']/100:.2f}/day",
                                   actor)


def set_status(conn: sqlite3.Connection, campaign_id: int, status: str, actor: str) -> None:
    """Operators may mark an approved campaign running, or pause/end any campaign. Never raise spend."""
    c = db.row(conn, "SELECT * FROM campaigns WHERE id=?", campaign_id)
    if not c:
        raise ValueError("campaign not found")
    ok = {"running": {"approved", "paused"}, "paused": {"running", "approved"}, "ended": {"running", "paused", "approved", "draft"}}
    if status not in ok or c["status"] not in ok[status]:
        raise ValueError(f"cannot go {c['status']} -> {status}")
    if status == "running" and c["status"] == "paused":
        approved = db.row(conn, "SELECT 1 FROM approvals WHERE kind='ad_budget' AND ref_id=? AND status='executed' "
                                "AND amount_cents >= ?", campaign_id, c["daily_budget_cents"])
        if not approved:
            raise ValueError("budget not approved; request launch approval")
    conn.execute("UPDATE campaigns SET status=? WHERE id=?", (status, campaign_id))
    db.audit(conn, actor, f"campaign.{status}", c["name"])


def record_spend(conn: sqlite3.Connection, campaign_id: int, day: str, spend_cents: int, impressions: int = 0, clicks: int = 0) -> None:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) or spend_cents < 0:
        raise ValueError("day must be YYYY-MM-DD and spend >= 0")
    conn.execute("INSERT INTO ad_spend(campaign_id, day, spend_cents, impressions, clicks) VALUES (?,?,?,?,?) "
                 "ON CONFLICT(campaign_id, day) DO UPDATE SET spend_cents=excluded.spend_cents, "
                 "impressions=excluded.impressions, clicks=excluded.clicks", (campaign_id, day, spend_cents, impressions, clicks))


def import_spend_csv(conn: sqlite3.Connection, text: str) -> int:
    """Columns: utm (or campaign_id), day, spend (dollars), impressions, clicks."""
    n = 0
    for i, r in enumerate(csv.DictReader(io.StringIO(text)), start=2):
        c = db.row(conn, "SELECT id FROM campaigns WHERE utm=? OR id=?", r.get("utm", ""), r.get("campaign_id") or -1)
        if not c:
            raise ValueError(f"line {i}: unknown campaign")
        try:
            spend = int(Decimal(r["spend"]) * 100)
        except (InvalidOperation, KeyError) as e:
            raise ValueError(f"line {i}: bad spend") from e
        record_spend(conn, c["id"], r["day"], spend, int(r.get("impressions") or 0), int(r.get("clicks") or 0))
        n += 1
    return n


def budget_advice(conn: sqlite3.Connection, perf: list[dict]) -> list[dict]:
    """Recommendations only. Increases go through request_launch-style approval."""
    out = []
    for c in perf:
        if c["status"] != "running" or not c["spend_cents"]:
            continue
        lst = db.row(conn, "SELECT l.price_cents, p.cost_cents + p.shipping_cents AS unit FROM campaigns c "
                           "JOIN listings l ON l.id=c.listing_id JOIN products p ON p.id=l.product_id WHERE c.id=?", c["id"])
        be = pricing.breakeven_cpa(lst["price_cents"], lst["unit"]) if lst else None
        if c["orders"] == 0 and c["spend_cents"] > (be or 3000) * 2:
            out.append({"campaign": c["name"], "action": "pause", "why": f"${c['spend_cents']/100:.2f} spent, 0 orders"})
        elif be and c["cpa_cents"] and c["cpa_cents"] > be:
            out.append({"campaign": c["name"], "action": "pause or fix creative",
                        "why": f"CPA ${c['cpa_cents']/100:.2f} above break-even ${be/100:.2f}"})
        elif be and c["cpa_cents"] and c["orders"] >= 5 and c["cpa_cents"] < be * 0.6:
            out.append({"campaign": c["name"], "action": "consider +20% budget (needs approval)",
                        "why": f"CPA ${c['cpa_cents']/100:.2f} well under break-even ${be/100:.2f} over {c['orders']} orders"})
    return out
