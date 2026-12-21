"""Image pack orders: create, Venmo pay link, admin status updates. Delivery is manual."""
from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from urllib.parse import urlencode

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.order import Order
from app.services.payments import clean_ref

settings = get_settings()
MAX_PENDING_PER_IP_PER_HOUR = 5
_CODE_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # no 0/O/1/I/L: buyers type it into Venmo
ACTIONS = {"paid": "paid", "sent": "sent", "cancel": "canceled"}


def pack_price(pack: dict) -> str:
    """Pack price as a plain "15.00" string; raises ValueError if missing or not positive."""
    try:
        price = Decimal(str(pack.get("price", ""))).quantize(Decimal("0.01"))
    except InvalidOperation:
        raise ValueError(f"Pack '{pack.get('key')}' has no valid price") from None
    if price <= 0:
        raise ValueError(f"Pack '{pack.get('key')}' has no valid price")
    return str(price)


def create_order(db: Session, pack_key: str, *, contact: str, ref: str = "", ip: str | None = None) -> Order:
    pack = settings.pack_by_key(pack_key)
    if not pack:
        raise ValueError("That pack doesn't exist.")
    if not settings.venmo_username:
        raise RuntimeError("Payments are not set up yet (VENMO_USERNAME missing).")
    contact = contact.strip()[:128]
    if len(contact) < 3:
        raise ValueError("Add where to send your pack: Discord, Telegram or Snapchat username, or email.")
    price = pack_price(pack)
    if ip:
        since = datetime.now(timezone.utc) - timedelta(hours=1)
        recent = db.scalar(
            select(func.count()).select_from(Order).where(
                Order.ip == ip, Order.status == "pending", Order.created_at >= since
            )
        )
        if (recent or 0) >= MAX_PENDING_PER_IP_PER_HOUR:
            raise ValueError("Too many unpaid orders. Pay or wait an hour before starting another.")
    order = Order(
        code="".join(secrets.choice(_CODE_ALPHABET) for _ in range(6)),
        token=secrets.token_urlsafe(24),
        pack_key=pack_key,
        price=price,
        contact=contact,
        ref=clean_ref(ref) or None,
        ip=ip,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return order


def venmo_link(order: Order) -> str:
    query = urlencode(
        {"txn": "pay", "recipients": settings.venmo_username.lstrip("@"), "amount": order.price, "note": order.code}
    )
    return f"https://venmo.com/?{query}"


def set_status(order: Order, action: str) -> None:
    if action not in ACTIONS:
        raise ValueError("Invalid action")
    now = datetime.now(timezone.utc)
    order.status = ACTIONS[action]
    if action == "paid":
        order.paid_at = now
    elif action == "sent":
        order.paid_at = order.paid_at or now
        order.sent_at = now
