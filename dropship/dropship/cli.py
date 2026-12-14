"""Command line: setup, server, scheduled jobs (cron), backups."""
from __future__ import annotations

import argparse
import getpass
import json
import os
import smtplib
import sys
import time
from email.message import EmailMessage
from pathlib import Path

from . import agents, config, db, finance, research, security, storefront
from .suppliers import NotConfigured, SupplierError, adapter_for
from .suppliers.csv_feed import CsvFeedAdapter


def _conn():
    db.init()
    return db.connect()


def cmd_init(a):
    db.init()
    print(f"database ready at {config.settings.db_path}")


def cmd_gen_key(a):
    from cryptography.fernet import Fernet
    print(Fernet.generate_key().decode())


def cmd_create_user(a):
    pw = os.environ.get("DROPSHIP_NEW_PASSWORD") or getpass.getpass("Password (10+ chars): ")
    with db.closing(_conn()) as c:
        security.create_user(c, a.email, pw, a.role)
    print(f"created {a.role} {a.email}")


def cmd_serve(a):
    import uvicorn
    uvicorn.run("dropship.app:create_app", factory=True, host=a.host, port=a.port, proxy_headers=True)


def cmd_import_csv(a):
    with db.closing(_conn()) as c:
        prods = CsvFeedAdapter(a.path).search("")
        sid = research.ensure_supplier(c, a.supplier, a.platform, a.rating)
        ids = research.upsert_products(c, sid, prods)
        research.rescore(c, ids)
    print(f"imported {len(ids)} products from {a.path}")


def cmd_agents(a):
    with db.closing(_conn()) as c:
        out = agents.ceo_cycle(c) if a.name == "ceo" else agents.run_agent(c, a.name)
    print(out.get("briefing") or json.dumps(out, indent=2, default=str))


def cmd_report(a):
    with db.closing(_conn()) as c:
        text = finance.report(c, a.period)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text)
    print(text)


def cmd_backup(a):
    print(db.backup(a.dir))


def cmd_cj_check(a):
    with db.closing(_conn()) as c:
        try:
            res = adapter_for(c, "cjdropshipping").search(a.keyword, 1, 5)
        except (NotConfigured, SupplierError) as e:
            sys.exit(f"CJ check failed: {e}")
    for p in res:
        print(f"{p.external_id}  ${p.cost_cents/100:.2f}  listed:{p.competitor_count}  {p.title[:70]}")
    print(f"OK: {len(res)} results")


def cmd_shopify_check(a):
    """Read-only: auth, shop identity, required access scopes."""
    from . import shopify
    with db.closing(_conn()) as c:
        try:
            cl = shopify._client(c)
            d = cl.graphql("{ shop { name myshopifyDomain currencyCode } "
                           "currentAppInstallation { accessScopes { handle } } }")
        except shopify.ShopifyError as e:
            sys.exit(f"Shopify check failed: {e}")
        has_secret = bool(security.get_credential(c, "SHOPIFY_CLIENT_SECRET"))
    scopes = {s["handle"] for s in d["currentAppInstallation"]["accessScopes"]}
    need = {"write_products", "read_orders", "write_orders", "write_merchant_managed_fulfillment_orders"}
    print(f"Shop: {d['shop']['name']} ({d['shop']['myshopifyDomain']}), currency {d['shop']['currencyCode']}")
    print(f"Webhook signing secret: {'set' if has_secret else 'MISSING (webhooks will be rejected; polling still works)'}")
    missing = sorted(need - scopes)
    print("Scopes OK" if not missing else f"Missing scopes: {', '.join(missing)}")
    if missing:
        sys.exit(1)


def cmd_send_outbox(a):
    host = os.environ.get("SMTP_HOST")
    if not host:
        sys.exit("SMTP_HOST not set; emails stay in the outbox (visible in the dashboard)")
    with db.closing(_conn()) as c, smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "587")), timeout=30) as s:
        s.starttls()
        if os.environ.get("SMTP_USER"):
            s.login(os.environ["SMTP_USER"], os.environ.get("SMTP_PASSWORD", ""))
        sent = 0
        for m in db.rows(c, "SELECT * FROM outbox WHERE sent_at IS NULL ORDER BY id LIMIT 200"):
            msg = EmailMessage()
            msg["From"] = os.environ.get("SMTP_FROM", "no-reply@localhost")
            msg["To"], msg["Subject"] = m["to_email"], m["subject"]
            msg.set_content(m["body"])
            s.send_message(msg)
            c.execute("UPDATE outbox SET sent_at=? WHERE id=?", (time.time(), m["id"]))
            sent += 1
    print(f"sent {sent}")


def cmd_demo(a):
    """Load the example feed, create a store in test-payment mode. No orders or sales are invented."""
    feed = Path(__file__).resolve().parent.parent / "samples" / "example_feed.csv"
    with db.closing(_conn()) as c:
        prods = CsvFeedAdapter(feed).search("")
        sid = research.ensure_supplier(c, "Example feed (illustrative)", "csv", 0.7)
        research.rescore(c, research.upsert_products(c, sid, prods))
        if not db.row(c, "SELECT 1 FROM stores"):
            s = storefront.create_store(c, a.store_name, "Pet supplies", "support@example.com", "demo")
            c.execute("UPDATE stores SET status='live' WHERE id=?", (s["id"],))
            for o in [o for o in research.opportunities(c, 50, 0) if o["category"] == "pet"][:6]:
                try:
                    storefront.list_product(c, s["id"], o["id"], "demo", publish=True)
                except ValueError:
                    pass
    print("Demo data loaded from samples/example_feed.csv (illustrative prices, not live supplier data).\n"
          "Start with DROPSHIP_ALLOW_TEST_PAYMENTS=1 to place test orders.")


def main(argv=None):
    p = argparse.ArgumentParser(prog="dropship")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init").set_defaults(fn=cmd_init)
    sub.add_parser("gen-key", help="print a new DROPSHIP_SECRET_KEY").set_defaults(fn=cmd_gen_key)
    u = sub.add_parser("create-user")
    u.add_argument("email")
    u.add_argument("--role", default="owner", choices=list(security.ROLES))
    u.set_defaults(fn=cmd_create_user)
    s = sub.add_parser("serve")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    s.set_defaults(fn=cmd_serve)
    i = sub.add_parser("import-csv")
    i.add_argument("path")
    i.add_argument("--supplier", required=True)
    i.add_argument("--platform", default="csv", choices=["csv", "aliexpress", "alibaba", "manual", "cjdropshipping"])
    i.add_argument("--rating", type=float, default=0.7)
    i.set_defaults(fn=cmd_import_csv)
    g = sub.add_parser("agents", help="run the CEO cycle or one agent (schedule with cron)")
    g.add_argument("name", nargs="?", default="ceo", choices=["ceo", *agents.AGENTS])
    g.set_defaults(fn=cmd_agents)
    r = sub.add_parser("report")
    r.add_argument("period", choices=["daily", "weekly", "monthly"])
    r.add_argument("--out")
    r.set_defaults(fn=cmd_report)
    b = sub.add_parser("backup")
    b.add_argument("--dir", default="backups")
    b.set_defaults(fn=cmd_backup)
    k = sub.add_parser("cj-check", help="read-only CJ API test: auth + search")
    k.add_argument("keyword", nargs="?", default="dog toy")
    k.set_defaults(fn=cmd_cj_check)
    sub.add_parser("shopify-check", help="read-only Shopify test: auth, shop, scopes").set_defaults(fn=cmd_shopify_check)
    sub.add_parser("send-outbox").set_defaults(fn=cmd_send_outbox)
    d = sub.add_parser("demo")
    d.add_argument("--store-name", default="Kind Paws")
    d.set_defaults(fn=cmd_demo)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
