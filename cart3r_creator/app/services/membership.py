"""Shared membership actions used by the bots and the web routes."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.subscriber import Subscriber
from app.services.activity import log_activity

ACCESS_STATUSES = ("active",)


def find_for_user(db: Session, *, discord_user_id: str | None = None, telegram_user_id: str | None = None) -> list[Subscriber]:
    if discord_user_id:
        q = select(Subscriber).where(Subscriber.discord_user_id == str(discord_user_id))
    elif telegram_user_id:
        q = select(Subscriber).where(Subscriber.telegram_user_id == str(telegram_user_id))
    else:
        return []
    return list(db.scalars(q.order_by(Subscriber.created_at.desc())).all())


def billing_customer_for(db: Session, **ids: str | None) -> str | None:
    for row in find_for_user(db, **ids):
        if row.stripe_customer_id:
            return row.stripe_customer_id
    return None


def claim(db: Session, code: str, *, discord_user_id: str | None = None, telegram_user_id: str | None = None) -> tuple[bool, str]:
    """Link a web purchase to a Discord or Telegram account. Returns (ok, message)."""
    code = (code or "").strip()
    if not code or not (discord_user_id or telegram_user_id):
        return False, "Send the claim code from your payment confirmation page."
    row = db.scalar(select(Subscriber).where(Subscriber.claim_code == code))
    if not row:
        return False, "That claim code was not found. Check it matches your confirmation page exactly."
    if row.status not in ACCESS_STATUSES:
        return False, f"That membership is `{row.status}`, so it can't be linked right now."

    if discord_user_id:
        if row.discord_user_id and row.discord_user_id != str(discord_user_id):
            return False, "That code is already linked to a different Discord account."
        row.discord_user_id = str(discord_user_id)
        platform = "discord"
    else:
        if row.telegram_user_id and row.telegram_user_id != str(telegram_user_id):
            return False, "That code is already linked to a different Telegram account."
        row.telegram_user_id = str(telegram_user_id)
        platform = "telegram"
    db.commit()
    log_activity(db, action="claim", actor=platform, target_type="subscriber", target_id=str(row.id))
    return True, f"Linked your **{row.plan_key}** membership."
