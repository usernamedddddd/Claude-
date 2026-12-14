"""Financial metrics computed only from recorded orders, ad spend and expenses."""
from __future__ import annotations

import datetime as dt
import sqlite3

from . import db

PAID = "o.paid_at IS NOT NULL AND o.status != 'cancelled'"


def _range(days: int, end: dt.date | None = None) -> tuple[float, float, str, str]:
    end = end or dt.date.today()
    start = end - dt.timedelta(days=days - 1)
    s = dt.datetime.combine(start, dt.time.min).timestamp()
    e = dt.datetime.combine(end + dt.timedelta(days=1), dt.time.min).timestamp()
    return s, e, start.isoformat(), end.isoformat()


def summary(conn: sqlite3.Connection, days: int = 30, store_id: int | None = None, end: dt.date | None = None) -> dict:
    s, e, ds, de = _range(days, end)
    sf = " AND o.store_id=?" if store_id else ""
    args = [s, e] + ([store_id] if store_id else [])
    o = db.row(conn, f"""SELECT COUNT(*) AS orders, COALESCE(SUM(total_cents - tax_cents),0) AS revenue,
        COALESCE(SUM(cogs_cents),0) AS cogs, COALESCE(SUM(fee_cents),0) AS fees,
        COALESCE(SUM(refunded_cents),0) AS refunds, COUNT(DISTINCT customer_id) AS customers,
        SUM(refunded_cents > 0) AS refunded_orders
        FROM orders o WHERE {PAID} AND paid_at >= ? AND paid_at < ?{sf}""", *args)
    ad_sf = " AND c.store_id=?" if store_id else ""
    ads = db.row(conn, f"SELECT COALESCE(SUM(spend_cents),0) AS spend FROM ad_spend a JOIN campaigns c ON c.id=a.campaign_id "
                       f"WHERE a.day BETWEEN ? AND ?{ad_sf}", ds, de, *([store_id] if store_id else []))["spend"]
    other = db.row(conn, "SELECT COALESCE(SUM(amount_cents),0) AS x FROM expenses WHERE day BETWEEN ? AND ?", ds, de)["x"] \
        if not store_id else 0
    views = db.row(conn, f"SELECT COALESCE(SUM(views),0) AS v FROM page_views WHERE day BETWEEN ? AND ?"
                         f"{' AND store_id=?' if store_id else ''}", ds, de, *([store_id] if store_id else []))["v"]
    new_customers = db.row(conn, f"""SELECT COUNT(*) AS n FROM customers c WHERE c.created_at >= ? AND c.created_at < ?
        AND EXISTS (SELECT 1 FROM orders o WHERE o.customer_id=c.id AND {PAID}{sf})""", s, e,
                           *([store_id] if store_id else []))["n"]
    gross = o["revenue"] - o["refunds"] - o["cogs"] - o["fees"]
    net = gross - ads - other
    n = o["orders"] or 0
    return {
        "period": {"start": ds, "end": de, "days": days},
        "orders": n,
        "revenue_cents": o["revenue"],
        "refunds_cents": o["refunds"],
        "cogs_cents": o["cogs"],
        "payment_fees_cents": o["fees"],
        "gross_profit_cents": gross,
        "ad_spend_cents": ads,
        "other_expenses_cents": other,
        "net_profit_cents": net,
        "aov_cents": round(o["revenue"] / n) if n else 0,
        "cac_cents": round(ads / new_customers) if new_customers else None,
        "conversion_rate": round(n / views, 4) if views else None,
        "refund_rate": round((o["refunded_orders"] or 0) / n, 4) if n else 0,
        "store_views": views,
        "new_customers": new_customers,
        "gross_margin": round(gross / o["revenue"], 4) if o["revenue"] else None,
    }


def daily_series(conn: sqlite3.Connection, days: int = 30) -> list[dict]:
    s, e, ds, de = _range(days)
    rev = {r["d"]: r for r in db.rows(conn, f"""SELECT date(paid_at,'unixepoch','localtime') AS d,
        SUM(total_cents - tax_cents) AS revenue, SUM(COALESCE(cogs_cents,0)+COALESCE(fee_cents,0)+refunded_cents) AS costs, COUNT(*) AS orders
        FROM orders o WHERE {PAID} AND paid_at >= ? AND paid_at < ? GROUP BY d""", s, e)}
    ads = {r["day"]: r["spend"] for r in db.rows(conn, "SELECT day, SUM(spend_cents) AS spend FROM ad_spend "
                                                       "WHERE day BETWEEN ? AND ? GROUP BY day", ds, de)}
    exp = {r["day"]: r["x"] for r in db.rows(conn, "SELECT day, SUM(amount_cents) AS x FROM expenses "
                                                   "WHERE day BETWEEN ? AND ? GROUP BY day", ds, de)}
    out = []
    d = dt.date.fromisoformat(ds)
    while d.isoformat() <= de:
        k = d.isoformat()
        r = rev.get(k, {})
        revenue = r.get("revenue") or 0
        cash_out = (r.get("costs") or 0) + ads.get(k, 0) + exp.get(k, 0)
        out.append({"day": k, "orders": r.get("orders") or 0, "revenue_cents": revenue,
                    "ad_spend_cents": ads.get(k, 0), "net_cents": revenue - cash_out})
        d += dt.timedelta(days=1)
    return out


def product_profitability(conn: sqlite3.Connection, days: int = 30) -> list[dict]:
    s, e, _, _ = _range(days)
    return db.rows(conn, f"""SELECT oi.product_id, MAX(oi.title) AS title, SUM(oi.quantity) AS units,
        SUM(oi.quantity*oi.unit_price_cents) AS revenue_cents,
        SUM(oi.quantity*(oi.unit_cost_cents+oi.unit_shipping_cents)) AS cost_cents,
        SUM(oi.quantity*(oi.unit_price_cents-oi.unit_cost_cents-oi.unit_shipping_cents)) AS contribution_cents
        FROM order_items oi JOIN orders o ON o.id=oi.order_id
        WHERE {PAID} AND o.paid_at >= ? AND o.paid_at < ? GROUP BY oi.product_id ORDER BY contribution_cents DESC""", s, e)


def campaign_performance(conn: sqlite3.Connection, days: int = 30) -> list[dict]:
    s, e, ds, de = _range(days)
    out = db.rows(conn, f"""SELECT c.id, c.name, c.channel, c.utm, c.status, c.daily_budget_cents,
        (SELECT COALESCE(SUM(spend_cents),0) FROM ad_spend a WHERE a.campaign_id=c.id AND a.day BETWEEN ? AND ?) AS spend_cents,
        (SELECT COALESCE(SUM(clicks),0) FROM ad_spend a WHERE a.campaign_id=c.id AND a.day BETWEEN ? AND ?) AS clicks,
        (SELECT COUNT(*) FROM orders o WHERE o.utm_campaign=c.utm AND {PAID} AND o.paid_at >= ? AND o.paid_at < ?) AS orders,
        (SELECT COALESCE(SUM(total_cents - tax_cents - COALESCE(cogs_cents,0) - COALESCE(fee_cents,0)),0) FROM orders o
           WHERE o.utm_campaign=c.utm AND {PAID} AND o.paid_at >= ? AND o.paid_at < ?) AS contribution_cents,
        (SELECT COALESCE(SUM(total_cents - tax_cents),0) FROM orders o WHERE o.utm_campaign=c.utm AND {PAID}
           AND o.paid_at >= ? AND o.paid_at < ?) AS revenue_cents
        FROM campaigns c ORDER BY c.id DESC""", ds, de, ds, de, s, e, s, e, s, e)
    for c in out:
        c["roas"] = round(c["revenue_cents"] / c["spend_cents"], 2) if c["spend_cents"] else None
        c["cpa_cents"] = round(c["spend_cents"] / c["orders"]) if c["orders"] else None
        c["profit_after_ads_cents"] = c["contribution_cents"] - c["spend_cents"]
    return out


def report(conn: sqlite3.Connection, period: str) -> str:
    days = {"daily": 1, "weekly": 7, "monthly": 30}[period]
    m = summary(conn, days)
    prev = summary(conn, days, end=dt.date.today() - dt.timedelta(days=days))
    money = lambda c: "n/a" if c is None else f"${c/100:,.2f}"  # noqa: E731
    lines = [f"# {period.title()} report {m['period']['start']} to {m['period']['end']}", "",
             "| Metric | This period | Previous |", "|---|---|---|"]
    for k, label in [("revenue_cents", "Revenue"), ("gross_profit_cents", "Gross profit"),
                     ("ad_spend_cents", "Ad spend"), ("net_profit_cents", "Net profit"),
                     ("aov_cents", "Average order value"), ("cac_cents", "Customer acquisition cost")]:
        lines.append(f"| {label} | {money(m[k])} | {money(prev[k])} |")
    lines.append(f"| Orders | {m['orders']} | {prev['orders']} |")
    pct = lambda x: "n/a" if x is None else f"{x:.2%}"  # noqa: E731
    lines.append(f"| Conversion rate | {pct(m['conversion_rate'])} | {pct(prev['conversion_rate'])} |")
    lines.append(f"| Refund rate | {m['refund_rate']:.2%} | {prev['refund_rate']:.2%} |")
    top = product_profitability(conn, days)[:5]
    if top:
        lines += ["", "## Top products by contribution", "", "| Product | Units | Contribution |", "|---|---|---|"]
        lines += [f"| {t['title']} | {t['units']} | {money(t['contribution_cents'])} |" for t in top]
    if m["orders"] == 0:
        lines += ["", "_No paid orders in this period. Numbers are zero, not estimates._"]
    return "\n".join(lines) + "\n"
