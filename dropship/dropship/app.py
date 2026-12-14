"""HTTP API, admin command center, public storefronts and payment webhooks."""
from __future__ import annotations

import json
import logging
import re
import sqlite3
import time
from pathlib import Path
from typing import Iterator

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import (agents, config, db, finance, marketing, orders, payments, research, security, shopify, store_views,
               storefront, support)
from .suppliers import PLATFORMS, NotConfigured, SupplierError, adapter_for
from .suppliers.csv_feed import parse as parse_csv

log = logging.getLogger("dropship")
STATIC = Path(__file__).parent / "static"
CREDENTIALS = ["ANTHROPIC_API_KEY", "CJ_API_KEY", "STRIPE_SECRET_KEY", "STRIPE_WEBHOOK_SECRET",
               "SHOPIFY_ACCESS_TOKEN", "SHOPIFY_CLIENT_ID", "SHOPIFY_CLIENT_SECRET"]
SETTING_KEYS = {"hunt_keywords", "auto_list_min_score", "default_store_id", "ship_countries",
                "shopify_shop", "shopify_api_version"}

login_limiter = security.RateLimiter(10, 300)
public_limiter = security.RateLimiter(30, 60)


def create_app() -> FastAPI:
    db.init()
    app = FastAPI(title="Dropship OS", version="0.1.0",
                  description="AI-assisted dropshipping operations. Admin endpoints need a session cookie; "
                              "state-changing calls also need header `X-Requested-With: dropship`.")
    app.mount("/static", StaticFiles(directory=STATIC), name="static")

    @app.middleware("http")
    async def guard(request: Request, call_next):
        # CSRF: browsers can't add custom headers cross-site without CORS, which we never enable.
        if (request.method in {"POST", "PUT", "PATCH", "DELETE"} and request.url.path.startswith("/api/")
                and not request.url.path.startswith("/api/store/")
                and request.headers.get("x-requested-with") != "dropship"):
            return JSONResponse({"detail": "missing X-Requested-With header"}, status_code=403)
        try:
            resp = await call_next(request)
        except Exception as e:  # error monitoring: record, alert, hide internals
            log.exception("unhandled error")
            try:
                with db.closing(db.connect()) as c:
                    db.notify(c, "error", "server", f"{request.method} {request.url.path}: {type(e).__name__}: {e}"[:500])
            except sqlite3.Error:
                pass
            return JSONResponse({"detail": "internal error"}, status_code=500)
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["Referrer-Policy"] = "same-origin"
        if request.url.path.startswith(("/admin", "/api/")):
            resp.headers["X-Frame-Options"] = "DENY"
        return resp

    _admin_routes(app)
    _public_routes(app)
    return app


# --- dependencies -------------------------------------------------------------------------


def get_conn() -> Iterator[sqlite3.Connection]:
    conn = db.connect()
    try:
        yield conn
    finally:
        conn.close()


def current_user(request: Request, conn: sqlite3.Connection = Depends(get_conn)) -> dict:
    u = security.session_user(conn, request.cookies.get("ds_session"))
    if not u:
        raise HTTPException(401, "login required")
    return u


def role(minimum: str):
    def dep(user: dict = Depends(current_user)) -> dict:
        if not security.has_role(user, minimum):
            raise HTTPException(403, f"{minimum} role required")
        return user
    return dep


VIEW, OPERATE, OWN = Depends(role("viewer")), Depends(role("operator")), Depends(role("owner"))


def _bad(e: Exception):
    raise HTTPException(400, str(e))


# --- request models ------------------------------------------------------------------------


class Login(BaseModel):
    email: str
    password: str


class CsvImport(BaseModel):
    supplier_name: str = Field(min_length=1, max_length=100)
    platform: str = "csv"
    rating: float = Field(0.7, ge=0, le=1)
    csv: str = Field(max_length=5_000_000)


class CsvText(BaseModel):
    csv: str = Field(max_length=2_000_000)


class Keyword(BaseModel):
    keyword: str = Field(min_length=2, max_length=80)


class StoreIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    niche: str = Field(min_length=2, max_length=60)
    support_email: str = ""
    platform: str = "own"


class ListingIn(BaseModel):
    product_id: int
    publish: bool = False
    collection: str | None = None


class ListingPatch(BaseModel):
    title: str | None = Field(None, max_length=120)
    description: str | None = Field(None, max_length=10_000)
    price_cents: int | None = Field(None, gt=0)
    collection: str | None = Field(None, max_length=60)
    status: str | None = None


class Text(BaseModel):
    value: str = Field(max_length=200)


class Tracking(BaseModel):
    tracking_number: str = Field(min_length=3, max_length=60)
    carrier: str | None = None


class RefundIn(BaseModel):
    amount_cents: int = Field(gt=0)
    reason: str = Field(min_length=3, max_length=500)


class Decision(BaseModel):
    approve: bool


class CampaignIn(BaseModel):
    store_id: int
    listing_id: int | None = None
    name: str = Field(min_length=2, max_length=100)
    channel: str
    daily_budget_cents: int = Field(ge=0, le=10_000_000)


class SpendIn(BaseModel):
    day: str
    spend_cents: int = Field(ge=0)
    impressions: int = 0
    clicks: int = 0


class ExpenseIn(BaseModel):
    day: str
    category: str = Field(min_length=2, max_length=40)
    amount_cents: int = Field(gt=0)
    note: str = ""


class ReplyIn(BaseModel):
    body: str = Field(min_length=1, max_length=5000)
    close: bool = False


class Cred(BaseModel):
    name: str
    value: str = Field(min_length=1, max_length=500)


class UserIn(BaseModel):
    email: str
    password: str
    role: str


class CheckoutIn(BaseModel):
    cart: list[dict] = Field(max_length=20)
    email: str
    name: str
    line1: str
    line2: str = ""
    city: str
    region: str = ""
    postal: str
    country: str
    phone: str = ""
    idempotency_key: str = Field(min_length=8, max_length=100)
    utm_campaign: str | None = None


class ContactIn(BaseModel):
    email: str
    subject: str = Field(max_length=200)
    body: str = Field(min_length=1, max_length=5000)
    order_number: str | None = None


# --- admin API ------------------------------------------------------------------------------


def _admin_routes(app: FastAPI) -> None:
    @app.get("/", include_in_schema=False)
    def root():
        return RedirectResponse("/admin")

    @app.get("/admin", include_in_schema=False)
    def admin():
        return HTMLResponse((STATIC / "admin" / "index.html").read_text())

    @app.post("/api/auth/login")
    def login(body: Login, request: Request, response: Response, conn=Depends(get_conn)):
        if not login_limiter.allow(request.client.host if request.client else "?"):
            raise HTTPException(429, "too many attempts; wait a few minutes")
        token = security.login(conn, body.email, body.password)
        if not token:
            raise HTTPException(401, "wrong email or password")
        response.set_cookie("ds_session", token, httponly=True, samesite="strict", secure=config.settings.cookie_secure,
                            max_age=config.settings.session_hours * 3600)
        return {"ok": True}

    @app.post("/api/auth/logout")
    def logout(request: Request, response: Response, conn=Depends(get_conn)):
        if t := request.cookies.get("ds_session"):
            security.logout(conn, t)
        response.delete_cookie("ds_session")
        return {"ok": True}

    @app.get("/api/me")
    def me(user=VIEW):
        return user

    @app.get("/api/overview")
    def overview(days: int = 30, user=VIEW, conn=Depends(get_conn)):
        days = max(1, min(days, 365))
        return {
            "finance": finance.summary(conn, days),
            "series": finance.daily_series(conn, days),
            "orders_by_status": db.rows(conn, "SELECT status, COUNT(*) AS n FROM orders GROUP BY status"),
            "pending_approvals": db.row(conn, "SELECT COUNT(*) AS n, COALESCE(SUM(amount_cents),0) AS amount_cents "
                                              "FROM approvals WHERE status='pending'"),
            "unread": db.row(conn, "SELECT COUNT(*) AS n FROM notifications WHERE read=0")["n"],
            "open_tickets": db.row(conn, "SELECT COUNT(*) AS n FROM tickets WHERE status='open'")["n"],
            "problems": orders.detect_problems(conn),
            "payment_mode": payments.provider(conn),
            "ceo": db.row(conn, "SELECT * FROM agent_runs WHERE agent='ceo' ORDER BY id DESC LIMIT 1"),
        }

    # agents
    @app.get("/api/agents")
    def agent_list(user=VIEW, conn=Depends(get_conn)):
        out = []
        for name in ["ceo", *agents.AGENTS]:
            last = db.row(conn, "SELECT id, started_at, finished_at, status, summary FROM agent_runs WHERE agent=? "
                                "ORDER BY id DESC LIMIT 1", name)
            out.append({"name": name, "enabled": db.get_setting(conn, f"agent_disabled:{name}") != "1", "last": last})
        return out

    @app.post("/api/agents/{name}/run")
    def agent_run(name: str, user=OPERATE, conn=Depends(get_conn)):
        db.audit(conn, user["email"], "agent.run", name)
        if name == "ceo":
            return agents.ceo_cycle(conn)
        if name not in agents.AGENTS:
            raise HTTPException(404, "unknown agent")
        return agents.run_agent(conn, name)

    @app.post("/api/agents/{name}/toggle")
    def agent_toggle(name: str, user=OWN, conn=Depends(get_conn)):
        if name not in agents.AGENTS:
            raise HTTPException(404, "unknown agent")
        k = f"agent_disabled:{name}"
        new = "0" if db.get_setting(conn, k) == "1" else "1"
        db.set_setting(conn, k, new)
        db.audit(conn, user["email"], "agent.toggle", name, {"disabled": new == "1"})
        return {"enabled": new == "0"}

    @app.get("/api/agents/runs")
    def agent_runs(agent: str | None = None, user=VIEW, conn=Depends(get_conn)):
        q = "SELECT * FROM agent_runs" + (" WHERE agent=?" if agent else "") + " ORDER BY id DESC LIMIT 50"
        rs = db.rows(conn, q, *([agent] if agent else []))
        for r in rs:
            r["detail"] = json.loads(r["detail"]) if r["detail"] else None
        return rs

    # research + products
    @app.get("/api/research/opportunities")
    def opps(limit: int = 50, min_score: float = 0, user=VIEW, conn=Depends(get_conn)):
        return research.opportunities(conn, min(limit, 500), min_score)

    @app.get("/api/research/niches")
    def niches(user=VIEW, conn=Depends(get_conn)):
        return research.niche_summary(conn)

    @app.post("/api/research/import-csv")
    def import_csv(body: CsvImport, user=OPERATE, conn=Depends(get_conn)):
        if body.platform not in PLATFORMS:
            raise HTTPException(400, "unknown platform")
        try:
            prods = parse_csv(body.csv)
        except SupplierError as e:
            _bad(e)
        sid = research.ensure_supplier(conn, body.supplier_name, body.platform, body.rating)
        ids = research.upsert_products(conn, sid, prods)
        research.rescore(conn, ids)
        db.audit(conn, user["email"], "research.import_csv", body.supplier_name, {"rows": len(ids)})
        return {"imported": len(ids)}

    @app.post("/api/research/cj-search")
    def cj_search(body: Keyword, user=OPERATE, conn=Depends(get_conn)):
        try:
            prods = [p for p in adapter_for(conn, "cjdropshipping").search(body.keyword) if p.cost_cents > 0]
        except NotConfigured as e:
            raise HTTPException(409, str(e))
        except SupplierError as e:
            raise HTTPException(502, str(e))
        sid = research.ensure_supplier(conn, "CJdropshipping", "cjdropshipping", 0.75)
        ids = research.upsert_products(conn, sid, prods)
        research.rescore(conn, ids)
        return {"imported": len(ids)}

    @app.post("/api/research/rescore")
    def rescore(user=OPERATE, conn=Depends(get_conn)):
        return {"scored": research.rescore(conn)}

    @app.post("/api/products/{pid}/status")
    def product_status(pid: int, body: Text, user=OPERATE, conn=Depends(get_conn)):
        if body.value not in ("candidate", "approved", "rejected", "retired"):
            raise HTTPException(400, "bad status")
        conn.execute("UPDATE products SET status=? WHERE id=?", (body.value, pid))
        db.audit(conn, user["email"], "product.status", str(pid), body.value)
        return {"ok": True}

    @app.get("/api/products/{pid}")
    def product_get(pid: int, user=VIEW, conn=Depends(get_conn)):
        p = db.row(conn, "SELECT * FROM products WHERE id=?", pid) or _bad(ValueError("not found"))
        p["history"] = db.rows(conn, "SELECT at, cost_cents, stock, demand_signal, competitor_count FROM product_snapshots "
                                     "WHERE product_id=? ORDER BY at", pid)
        return p

    # suppliers
    @app.get("/api/suppliers")
    def suppliers(user=VIEW, conn=Depends(get_conn)):
        rows = db.rows(conn, """SELECT s.*, (SELECT COUNT(*) FROM products p WHERE p.supplier_id=s.id) AS products,
            (SELECT COUNT(DISTINCT o.id) FROM orders o JOIN order_items oi ON oi.order_id=o.id JOIN products p
              ON p.id=oi.product_id WHERE p.supplier_id=s.id AND o.paid_at IS NOT NULL) AS orders,
            (SELECT COUNT(DISTINCT o.id) FROM orders o JOIN order_items oi ON oi.order_id=o.id JOIN products p
              ON p.id=oi.product_id WHERE p.supplier_id=s.id AND o.status IN ('failed','submission_failed')) AS failed
            FROM suppliers s ORDER BY s.name""")
        return {"suppliers": rows, "platforms": PLATFORMS,
                "credentials": security.credential_status(conn, ["CJ_API_KEY"])}

    # stores + listings
    @app.get("/api/stores")
    def stores(user=VIEW, conn=Depends(get_conn)):
        return db.rows(conn, "SELECT s.*, (SELECT COUNT(*) FROM listings l WHERE l.store_id=s.id AND l.status='published') "
                             "AS published, (SELECT COUNT(*) FROM listings l WHERE l.store_id=s.id) AS listings FROM stores s")

    @app.get("/api/brand-ideas")
    def brand_ideas(niche: str, user=VIEW):
        return storefront.brand_options(niche)

    @app.post("/api/stores")
    def store_create(body: StoreIn, user=OPERATE, conn=Depends(get_conn)):
        try:
            return storefront.create_store(conn, body.name, body.niche, body.support_email, user["email"],
                                           platform=body.platform)
        except ValueError as e:
            _bad(e)

    @app.post("/api/stores/{sid}/status")
    def store_status(sid: int, body: Text, user=OPERATE, conn=Depends(get_conn)):
        if body.value not in ("draft", "live", "paused"):
            raise HTTPException(400, "bad status")
        conn.execute("UPDATE stores SET status=? WHERE id=?", (body.value, sid))
        db.audit(conn, user["email"], "store.status", str(sid), body.value)
        return {"ok": True}

    @app.get("/api/stores/{sid}/listings")
    def listings(sid: int, user=VIEW, conn=Depends(get_conn)):
        return db.rows(conn, "SELECT l.*, p.cost_cents, p.shipping_cents, p.score, p.image_url FROM listings l "
                             "JOIN products p ON p.id=l.product_id WHERE l.store_id=? ORDER BY l.id DESC", sid)

    @app.post("/api/stores/{sid}/listings")
    def listing_create(sid: int, body: ListingIn, user=OPERATE, conn=Depends(get_conn)):
        try:
            return storefront.list_product(conn, sid, body.product_id, user["email"], body.collection, body.publish)
        except ValueError as e:
            _bad(e)
        except shopify.ShopifyError as e:
            raise HTTPException(502, f"Shopify: {e}")

    @app.post("/api/listings/{lid}/shopify-push")
    def listing_shopify_push(lid: int, user=OPERATE, conn=Depends(get_conn)):
        if not db.row(conn, "SELECT 1 FROM listings l JOIN stores s ON s.id=l.store_id "
                            "WHERE l.id=? AND s.platform='shopify'", lid):
            raise HTTPException(404, "no Shopify listing")
        try:
            return shopify.push_listing(conn, lid)
        except shopify.ShopifyError as e:
            raise HTTPException(502, f"Shopify: {e}")

    @app.patch("/api/listings/{lid}")
    def listing_patch(lid: int, body: ListingPatch, user=OPERATE, conn=Depends(get_conn)):
        fields = {k: v for k, v in body.model_dump().items() if v is not None}
        if "status" in fields and fields["status"] not in ("draft", "published", "hidden"):
            raise HTTPException(400, "bad status")
        if not fields:
            return {"ok": True}
        listing = db.row(conn, "SELECT shopify_variant_id FROM listings WHERE id=?", lid)
        if "price_cents" in fields and listing and listing["shopify_variant_id"]:
            try:
                shopify.update_price(conn, lid, int(fields["price_cents"]))
            except shopify.ShopifyError as e:
                raise HTTPException(502, f"Shopify: {e}")
        fields["updated_at"] = time.time()
        conn.execute(f"UPDATE listings SET {', '.join(k + '=?' for k in fields)} WHERE id=?", [*fields.values(), lid])
        db.audit(conn, user["email"], "listing.update", str(lid), {k: v for k, v in fields.items() if k != "description"})
        return {"ok": True}

    # orders
    @app.get("/api/orders")
    def order_list(status: str | None = None, user=VIEW, conn=Depends(get_conn)):
        q = ("SELECT o.*, c.email, s.name AS store FROM orders o JOIN customers c ON c.id=o.customer_id "
             "JOIN stores s ON s.id=o.store_id" + (" WHERE o.status=?" if status else "") + " ORDER BY o.id DESC LIMIT 200")
        return db.rows(conn, q, *([status] if status else []))

    @app.get("/api/orders/{oid}")
    def order_get(oid: int, user=VIEW, conn=Depends(get_conn)):
        try:
            o = orders.get(conn, oid)
        except orders.OrderError:
            raise HTTPException(404, "not found")
        o["items"] = orders.items(conn, oid)
        o["events"] = db.rows(conn, "SELECT * FROM order_events WHERE order_id=? ORDER BY at", oid)
        o["approvals"] = db.rows(conn, "SELECT * FROM approvals WHERE ref_type='order' AND ref_id=?", oid)
        o["email"] = db.row(conn, "SELECT email FROM customers WHERE id=?", o["customer_id"])["email"]
        return o

    def _order_action(fn):
        try:
            return fn()
        except (orders.OrderError, ValueError) as e:
            _bad(e)

    @app.post("/api/orders/{oid}/manual-submit")
    def manual_submit(oid: int, body: Text, user=OPERATE, conn=Depends(get_conn)):
        return _order_action(lambda: orders.record_manual_submission(conn, oid, body.value, user["email"]))

    @app.post("/api/orders/{oid}/tracking")
    def tracking(oid: int, body: Tracking, user=OPERATE, conn=Depends(get_conn)):
        return _order_action(lambda: orders.set_tracking(conn, oid, body.tracking_number, body.carrier, user["email"]))

    @app.post("/api/orders/{oid}/delivered")
    def delivered(oid: int, user=OPERATE, conn=Depends(get_conn)):
        return _order_action(lambda: orders.mark_delivered(conn, oid, user["email"]))

    @app.post("/api/orders/{oid}/cancel")
    def cancel(oid: int, body: Text, user=OPERATE, conn=Depends(get_conn)):
        o = _order_action(lambda: orders.get(conn, oid))
        if o["paid_at"]:
            raise HTTPException(400, "paid orders are refunded, not cancelled; request a refund")
        return _order_action(lambda: orders.cancel(conn, oid, user["email"], body.value))

    @app.post("/api/orders/{oid}/refund-request")
    def refund_request(oid: int, body: RefundIn, user=OPERATE, conn=Depends(get_conn)):
        aid = _order_action(lambda: orders.request_refund(conn, oid, body.amount_cents, body.reason, user["email"]))
        return {"approval_id": aid, "note": None if aid else "a refund request is already pending"}

    @app.post("/api/orders/{oid}/retry")
    def retry(oid: int, user=OPERATE, conn=Depends(get_conn)):
        return {"approval_id": _order_action(lambda: orders.retry_submission(conn, oid, user["email"]))}

    @app.post("/api/orders/{oid}/prepare")
    def prepare(oid: int, user=OPERATE, conn=Depends(get_conn)):
        return _order_action(lambda: orders.prepare_fulfilment(conn, oid))

    # approvals
    @app.get("/api/approvals")
    def approvals(status: str = "pending", user=VIEW, conn=Depends(get_conn)):
        return db.rows(conn, "SELECT * FROM approvals WHERE status=? OR ?='all' ORDER BY id DESC LIMIT 200", status, status)

    @app.post("/api/approvals/{aid}/decide")
    def decide(aid: int, body: Decision, user=OWN, conn=Depends(get_conn)):
        try:
            return orders.decide(conn, aid, body.approve, user)
        except orders.OrderError as e:
            _bad(e)

    # marketing
    @app.get("/api/campaigns")
    def campaigns(days: int = 30, user=VIEW, conn=Depends(get_conn)):
        perf = finance.campaign_performance(conn, days)
        return {"campaigns": perf, "advice": marketing.budget_advice(conn, perf)}

    @app.post("/api/campaigns")
    def campaign_create(body: CampaignIn, user=OPERATE, conn=Depends(get_conn)):
        try:
            return marketing.create_campaign(conn, body.store_id, body.listing_id, body.name, body.channel,
                                             body.daily_budget_cents, user["email"])
        except ValueError as e:
            _bad(e)

    @app.post("/api/campaigns/{cid}/launch-request")
    def launch(cid: int, user=OPERATE, conn=Depends(get_conn)):
        try:
            return {"approval_id": marketing.request_launch(conn, cid, user["email"])}
        except ValueError as e:
            _bad(e)

    @app.post("/api/campaigns/{cid}/status")
    def campaign_status(cid: int, body: Text, user=OPERATE, conn=Depends(get_conn)):
        try:
            marketing.set_status(conn, cid, body.value, user["email"])
        except ValueError as e:
            _bad(e)
        return {"ok": True}

    @app.post("/api/campaigns/{cid}/spend")
    def spend(cid: int, body: SpendIn, user=OPERATE, conn=Depends(get_conn)):
        try:
            marketing.record_spend(conn, cid, body.day, body.spend_cents, body.impressions, body.clicks)
        except ValueError as e:
            _bad(e)
        return {"ok": True}

    @app.post("/api/campaigns/spend-csv")
    def spend_csv(body: CsvText, user=OPERATE, conn=Depends(get_conn)):
        try:
            return {"rows": marketing.import_spend_csv(conn, body.csv)}
        except ValueError as e:
            _bad(e)

    @app.post("/api/listings/{lid}/creatives")
    def creatives_make(lid: int, user=OPERATE, conn=Depends(get_conn)):
        try:
            return marketing.generate_creatives(conn, lid)
        except ValueError as e:
            _bad(e)

    @app.get("/api/creatives")
    def creatives(listing_id: int | None = None, user=VIEW, conn=Depends(get_conn)):
        q = "SELECT * FROM creatives" + (" WHERE listing_id=?" if listing_id else "") + " ORDER BY id DESC LIMIT 100"
        return db.rows(conn, q, *([listing_id] if listing_id else []))

    # finance
    @app.get("/api/finance")
    def fin(days: int = 30, store_id: int | None = None, user=VIEW, conn=Depends(get_conn)):
        days = max(1, min(days, 365))
        return {"summary": finance.summary(conn, days, store_id), "series": finance.daily_series(conn, days),
                "products": finance.product_profitability(conn, days)}

    @app.get("/api/finance/report/{period}")
    def report(period: str, user=VIEW, conn=Depends(get_conn)):
        if period not in ("daily", "weekly", "monthly"):
            raise HTTPException(404, "period must be daily, weekly or monthly")
        return Response(finance.report(conn, period), media_type="text/markdown")

    @app.post("/api/expenses")
    def expense(body: ExpenseIn, user=OPERATE, conn=Depends(get_conn)):
        conn.execute("INSERT INTO expenses(day, category, amount_cents, note) VALUES (?,?,?,?)",
                     (body.day, body.category, body.amount_cents, body.note[:200]))
        db.audit(conn, user["email"], "expense.add", body.category, body.amount_cents)
        return {"ok": True}

    # support
    @app.get("/api/tickets")
    def tickets(status: str | None = None, user=VIEW, conn=Depends(get_conn)):
        q = "SELECT * FROM tickets" + (" WHERE status=?" if status else "") + " ORDER BY updated_at DESC LIMIT 200"
        return db.rows(conn, q, *([status] if status else []))

    @app.get("/api/tickets/{tid}")
    def ticket(tid: int, user=VIEW, conn=Depends(get_conn)):
        try:
            return support.ticket(conn, tid)
        except ValueError:
            raise HTTPException(404, "not found")

    @app.post("/api/tickets/{tid}/reply")
    def ticket_reply(tid: int, body: ReplyIn, user=OPERATE, conn=Depends(get_conn)):
        try:
            support.reply(conn, tid, body.body, user["email"], body.close)
        except ValueError as e:
            _bad(e)
        return {"ok": True}

    # notifications, outbox
    @app.get("/api/notifications")
    def notifications(user=VIEW, conn=Depends(get_conn)):
        return db.rows(conn, "SELECT * FROM notifications ORDER BY id DESC LIMIT 100")

    @app.post("/api/notifications/read")
    def notifications_read(user=VIEW, conn=Depends(get_conn)):
        conn.execute("UPDATE notifications SET read=1 WHERE read=0")
        return {"ok": True}

    @app.get("/api/outbox")
    def outbox(user=VIEW, conn=Depends(get_conn)):
        return db.rows(conn, "SELECT * FROM outbox ORDER BY id DESC LIMIT 100")

    # settings, credentials, users, audit
    @app.get("/api/settings")
    def settings_get(user=VIEW, conn=Depends(get_conn)):
        return {"settings": {k: db.get_setting(conn, k) for k in SETTING_KEYS},
                "credentials": security.credential_status(conn, CREDENTIALS),
                "payment_mode": payments.provider(conn),
                "model": config.settings.claude_model,
                "assumptions": {"payment_fee_pct": config.settings.payment_fee_pct,
                                "payment_fee_fixed_cents": config.settings.payment_fee_fixed,
                                "ad_cost_per_order_cents": config.settings.ad_cost_per_order,
                                "target_margin": config.settings.target_margin}}

    @app.post("/api/settings")
    def settings_set(body: dict, user=OWN, conn=Depends(get_conn)):
        bad = set(body) - SETTING_KEYS
        if bad:
            raise HTTPException(400, f"unknown settings {sorted(bad)}")
        if "shopify_shop" in body and body["shopify_shop"] and not shopify.valid_shop(str(body["shopify_shop"])):
            raise HTTPException(400, "shopify_shop must look like your-store.myshopify.com")
        if "shopify_api_version" in body and body["shopify_api_version"] and \
                not re.fullmatch(r"\d{4}-\d{2}", str(body["shopify_api_version"])):
            raise HTTPException(400, "shopify_api_version must look like 2026-10")
        for k, v in body.items():
            db.set_setting(conn, k, str(v)[:1000])
        db.audit(conn, user["email"], "settings.update", ",".join(body), body)
        return {"ok": True}

    @app.post("/api/credentials")
    def cred_set(body: Cred, user=OWN, conn=Depends(get_conn)):
        if body.name not in CREDENTIALS:
            raise HTTPException(400, "unknown credential")
        try:
            security.set_credential(conn, body.name, body.value.strip(), user["email"])
        except security.VaultError as e:
            raise HTTPException(409, str(e))
        return {"ok": True}

    @app.get("/api/users")
    def users(user=OWN, conn=Depends(get_conn)):
        return db.rows(conn, "SELECT id, email, role, created_at FROM users")

    @app.post("/api/users")
    def user_create(body: UserIn, user=OWN, conn=Depends(get_conn)):
        try:
            security.create_user(conn, body.email, body.password, body.role)
        except (ValueError, sqlite3.IntegrityError) as e:
            _bad(e)
        db.audit(conn, user["email"], "user.create", body.email, {"role": body.role})
        return {"ok": True}

    @app.get("/api/audit")
    def audit_log(user=OWN, conn=Depends(get_conn)):
        return db.rows(conn, "SELECT * FROM audit_log ORDER BY id DESC LIMIT 300")


# --- public storefront ------------------------------------------------------------------------


def _store(conn: sqlite3.Connection, slug: str, preview: bool = False) -> dict:
    s = db.row(conn, "SELECT * FROM stores WHERE slug=?", slug)
    if not s or s["platform"] != "own" or (s["status"] != "live" and not preview):
        raise HTTPException(404, "store not found")
    return s


def _preview(request: Request, conn: sqlite3.Connection) -> bool:
    return bool(security.session_user(conn, request.cookies.get("ds_session")))


def _ip(request: Request) -> str:
    return request.client.host if request.client else "?"


def _public_routes(app: FastAPI) -> None:
    base = lambda: config.settings.base_url.rstrip("/")  # noqa: E731

    @app.get("/logo/{slug}.svg", include_in_schema=False)
    def logo(slug: str, conn=Depends(get_conn)):
        s = db.row(conn, "SELECT name, palette FROM stores WHERE slug=?", slug) or {}
        if not s:
            raise HTTPException(404)
        return Response(storefront.logo_svg(s["name"], json.loads(s["palette"])), media_type="image/svg+xml")

    @app.get("/s/{slug}", response_class=HTMLResponse, include_in_schema=False)
    def store_home(slug: str, request: Request, conn=Depends(get_conn)):
        s = _store(conn, slug, _preview(request, conn))
        storefront.track_view(conn, s["id"])
        ls = db.rows(conn, "SELECT l.*, p.image_url FROM listings l JOIN products p ON p.id=l.product_id "
                           "WHERE l.store_id=? AND l.status='published' ORDER BY l.collection, l.id", s["id"])
        return store_views.home(s, ls, base())

    @app.get("/s/{slug}/p/{lslug}", response_class=HTMLResponse, include_in_schema=False)
    def store_product(slug: str, lslug: str, request: Request, conn=Depends(get_conn)):
        s = _store(conn, slug, _preview(request, conn))
        l = db.row(conn, "SELECT l.*, p.image_url, p.shipping_days FROM listings l JOIN products p ON p.id=l.product_id "
                         "WHERE l.store_id=? AND l.slug=? AND l.status='published'", s["id"], lslug)
        if not l:
            raise HTTPException(404, "product not found")
        storefront.track_view(conn, s["id"])
        return store_views.product(s, l, base())

    @app.get("/s/{slug}/cart", response_class=HTMLResponse, include_in_schema=False)
    def store_cart(slug: str, request: Request, conn=Depends(get_conn)):
        return store_views.cart(_store(conn, slug, _preview(request, conn)), payments.provider(conn))

    @app.get("/s/{slug}/track", response_class=HTMLResponse, include_in_schema=False)
    def store_track(slug: str, request: Request, conn=Depends(get_conn)):
        return store_views.track(_store(conn, slug, _preview(request, conn)))

    @app.get("/s/{slug}/order/{number}", response_class=HTMLResponse, include_in_schema=False)
    def store_order(slug: str, number: str, request: Request, conn=Depends(get_conn)):
        return store_views.track(_store(conn, slug, _preview(request, conn)), number)

    @app.get("/s/{slug}/contact", response_class=HTMLResponse, include_in_schema=False)
    def store_contact(slug: str, request: Request, conn=Depends(get_conn)):
        return store_views.contact(_store(conn, slug, _preview(request, conn)))

    @app.post("/api/store/{slug}/checkout")
    def checkout(slug: str, body: CheckoutIn, request: Request, conn=Depends(get_conn)):
        if not public_limiter.allow(_ip(request)):
            raise HTTPException(429, "too many requests")
        s = _store(conn, slug, _preview(request, conn))
        if payments.provider(conn) == "none":
            raise HTTPException(503, "checkout unavailable: no payment provider configured")
        try:
            o = orders.checkout(conn, s["id"], body.cart, {"email": body.email, "name": body.name},
                                body.model_dump(), body.idempotency_key, _ip(request), body.utm_campaign)
        except (orders.OrderError, ValueError, TypeError) as e:
            raise HTTPException(400, str(e))
        if o["status"] != "pending_payment":
            return {"order": o["number"], "redirect_url": f"/s/{slug}/order/{o['number']}"}
        try:
            pay = payments.create_checkout(conn, o, orders.items(conn, o["id"]), s)
        except payments.PaymentError as e:
            raise HTTPException(502, str(e))
        conn.execute("UPDATE orders SET payment_provider=?, payment_ref=? WHERE id=?", (pay["provider"], pay["ref"], o["id"]))
        if pay["provider"] == "test":
            orders.mark_paid(conn, o["number"], "test", pay["ref"])
        return {"order": o["number"], "redirect_url": pay["redirect_url"], "test_mode": pay["provider"] == "test"}

    @app.get("/api/store/{slug}/order")
    def order_lookup(slug: str, number: str, email: str, request: Request, conn=Depends(get_conn)):
        if not public_limiter.allow(_ip(request)):
            raise HTTPException(429, "too many requests")
        r = support.lookup_order(conn, number, email)
        if not r:
            raise HTTPException(404, "no order with that number and email")
        return r

    @app.post("/api/store/{slug}/contact")
    def contact(slug: str, body: ContactIn, request: Request, conn=Depends(get_conn)):
        if not public_limiter.allow(_ip(request)):
            raise HTTPException(429, "too many requests")
        s = _store(conn, slug, _preview(request, conn))
        try:
            r = support.open_ticket(conn, s["id"], body.email, body.subject, body.body, body.order_number)
        except ValueError as e:
            raise HTTPException(400, str(e))
        return {"ok": True, "reply": r["auto_reply"] or "Thanks, we received your message and will reply by email."}

    @app.post("/webhooks/shopify", include_in_schema=False)
    async def shopify_webhook(request: Request):
        """orders/paid: verify, then fetch the order by id and import it (the payload is not trusted for data)."""
        body = await request.body()
        with db.closing(db.connect()) as conn:
            secret = security.get_credential(conn, "SHOPIFY_CLIENT_SECRET") or ""
            if not shopify.verify_webhook(body, request.headers.get("x-shopify-hmac-sha256", ""), secret):
                db.audit(conn, "shopify", "webhook.rejected", request.headers.get("x-shopify-shop-domain", ""))
                raise HTTPException(401, "invalid signature")
            if request.headers.get("x-shopify-topic") != "orders/paid" or \
                    request.headers.get("x-shopify-shop-domain") != db.get_setting(conn, "shopify_shop"):
                return {"ignored": True}
            try:
                gid = json.loads(body).get("admin_graphql_api_id")
                node = shopify.fetch_order(conn, gid) if gid else None
                if node:
                    shopify.import_order(conn, node)
            except (shopify.ShopifyError, ValueError, KeyError) as e:
                db.notify(conn, "error", "shopify", f"Shopify webhook import failed: {e}")
                raise HTTPException(503, "import failed; Shopify will retry")
        return {"received": True}

    @app.post("/webhooks/stripe", include_in_schema=False)
    async def stripe_webhook(request: Request):
        payload = await request.body()
        with db.closing(db.connect()) as conn:
            secret = security.get_credential(conn, "STRIPE_WEBHOOK_SECRET")
            try:
                event = payments.verify_stripe_signature(payload, request.headers.get("stripe-signature", ""), secret or "")
            except payments.PaymentError as e:
                db.audit(conn, "stripe", "webhook.rejected", "", str(e))
                raise HTTPException(400, "invalid signature")
            if event.get("type") == "checkout.session.completed":
                obj = event["data"]["object"]
                o = db.row(conn, "SELECT * FROM orders WHERE number=?", obj.get("client_reference_id"))
                if not o or o["payment_ref"] != obj.get("id"):
                    db.notify(conn, "error", "stripe", f"Paid session {obj.get('id')} has no matching order")
                elif obj.get("amount_total") != o["total_cents"]:
                    db.notify(conn, "error", "stripe", f"Order {o['number']}: paid {obj.get('amount_total')} "
                                                       f"!= total {o['total_cents']}; review manually")
                elif obj.get("payment_status") == "paid":
                    orders.mark_paid(conn, o["number"], "stripe", obj["id"])
        return {"received": True}

