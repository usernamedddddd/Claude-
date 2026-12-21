"""Stripe webhook processing with idempotency and subscriber lifecycle."""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.payment import PaymentEvent, WebhookEvent
from app.models.subscriber import Subscriber
from app.services.payments import summarize_event

logger = logging.getLogger("cart3r.webhooks")


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def process_stripe_event(db: Session, event: dict[str, Any]) -> dict[str, Any]:
    """Idempotent handler. Returns status dict."""
    event_id = event["id"]
    typ = event["type"]
    obj = event["data"]["object"]

    seen = db.scalar(select(WebhookEvent).where(WebhookEvent.event_id == event_id))
    if seen and seen.processed:
        return {"received": True, "duplicate": True}

    if not seen:
        seen = WebhookEvent(
            event_id=event_id,
            event_type=typ,
            processed=False,
            payload_summary=summarize_event(event),
        )
        db.add(seen)
        db.commit()

    try:
        if typ == "checkout.session.completed":
            _handle_checkout_completed(db, obj)
        elif typ == "customer.subscription.updated":
            _handle_subscription_updated(db, obj)
        elif typ == "customer.subscription.deleted":
            _handle_subscription_deleted(db, obj)
        elif typ == "invoice.paid":
            _handle_invoice_paid(db, obj)
        elif typ == "invoice.payment_failed":
            _handle_invoice_failed(db, obj)
        elif typ == "charge.refunded":
            _handle_refund(db, obj)
        else:
            logger.info("Unhandled Stripe event type: %s", typ)

        seen.processed = True
        db.commit()
        return {"received": True, "type": typ}
    except Exception:
        logger.exception("Error processing Stripe event %s", event_id)
        db.rollback()
        raise


def _meta(obj: dict) -> dict:
    return obj.get("metadata") or {}


def _invoice_subscription_id(obj: dict) -> str | None:
    """Stripe API 2025-03-31.basil moved invoice.subscription under invoice.parent."""
    sid = obj.get("subscription")
    if sid:
        return sid if isinstance(sid, str) else sid.get("id")
    details = (obj.get("parent") or {}).get("subscription_details") or {}
    return details.get("subscription")


def _subscription_period_end(obj: dict) -> int | None:
    """basil moved current_period_end from the subscription onto its items."""
    if obj.get("current_period_end"):
        return obj["current_period_end"]
    items = (obj.get("items") or {}).get("data") or []
    ends = [i.get("current_period_end") for i in items if i.get("current_period_end")]
    return max(ends) if ends else None


def _handle_checkout_completed(db: Session, obj: dict) -> None:
    if obj.get("mode") != "subscription":
        return
    meta = _meta(obj)
    uid_discord = meta.get("discord_user_id")
    uid_telegram = meta.get("telegram_user_id")
    plan = meta.get("plan_key")
    sid = obj.get("subscription")
    customer = obj.get("customer")
    source = meta.get("source") or "discord"
    ref = meta.get("ref") or None
    claim_code = meta.get("claim_code") or None
    email = (obj.get("customer_details") or {}).get("email")

    if not plan or not sid:
        logger.warning("checkout.session.completed missing plan or subscription id")
        return

    row = db.scalar(select(Subscriber).where(Subscriber.stripe_subscription_id == sid))
    if not row:
        row = Subscriber(
            discord_user_id=uid_discord,
            telegram_user_id=uid_telegram,
            plan_key=plan,
            stripe_customer_id=customer,
            stripe_subscription_id=sid,
            status="active",
            source=source,
            ref=ref,
            claim_code=claim_code,
            email=email,
        )
        db.add(row)
    else:
        row.status = "active"
        row.plan_key = plan
        if uid_discord:
            row.discord_user_id = uid_discord
        if uid_telegram:
            row.telegram_user_id = uid_telegram
        row.stripe_customer_id = customer or row.stripe_customer_id
        row.email = email or row.email
        row.claim_code = row.claim_code or claim_code

    db.add(
        PaymentEvent(
            stripe_event_id=None,
            stripe_subscription_id=sid,
            stripe_customer_id=customer,
            discord_user_id=uid_discord,
            telegram_user_id=uid_telegram,
            plan_key=plan,
            event_type="checkout_completed",
            amount_cents=obj.get("amount_total"),
            currency=obj.get("currency"),
            status="succeeded",
            description="Checkout session completed",
        )
    )
    db.commit()
    logger.info("Activated subscription %s for plan %s", sid, plan)


def _handle_subscription_updated(db: Session, obj: dict) -> None:
    sid = obj.get("id")
    if not sid:
        return
    row = db.scalar(select(Subscriber).where(Subscriber.stripe_subscription_id == sid))
    if not row:
        return

    status_map = {
        "active": "active",
        "past_due": "past_due",
        "canceled": "canceled",
        "unpaid": "past_due",
        "incomplete": "incomplete",
        "incomplete_expired": "canceled",
        "trialing": "active",
    }
    stripe_status = obj.get("status", "")
    row.status = status_map.get(stripe_status, row.status)

    period_end = _subscription_period_end(obj)
    if period_end:
        row.current_period_end = datetime.fromtimestamp(period_end, tz=timezone.utc)

    if obj.get("cancel_at"):
        row.cancel_at = datetime.fromtimestamp(obj["cancel_at"], tz=timezone.utc)
    if obj.get("canceled_at"):
        row.canceled_at = datetime.fromtimestamp(obj["canceled_at"], tz=timezone.utc)

    meta = _meta(obj)
    if meta.get("plan_key"):
        row.plan_key = meta["plan_key"]

    db.commit()


def _handle_subscription_deleted(db: Session, obj: dict) -> None:
    sid = obj.get("id")
    if not sid:
        return
    row = db.scalar(select(Subscriber).where(Subscriber.stripe_subscription_id == sid))
    if row:
        row.status = "canceled"
        row.canceled_at = _utcnow()
        db.add(
            PaymentEvent(
                stripe_subscription_id=sid,
                stripe_customer_id=row.stripe_customer_id,
                discord_user_id=row.discord_user_id,
                telegram_user_id=row.telegram_user_id,
                plan_key=row.plan_key,
                event_type="subscription_canceled",
                status="canceled",
                description="Subscription deleted",
            )
        )
        db.commit()


def _handle_invoice_paid(db: Session, obj: dict) -> None:
    sid = _invoice_subscription_id(obj)
    customer = obj.get("customer")
    amount = obj.get("amount_paid")
    currency = obj.get("currency")
    inv_id = obj.get("id")

    row = None
    if sid:
        row = db.scalar(select(Subscriber).where(Subscriber.stripe_subscription_id == sid))
        if row and row.status != "active":
            row.status = "active"

    db.add(
        PaymentEvent(
            stripe_invoice_id=inv_id,
            stripe_subscription_id=sid,
            stripe_customer_id=customer,
            discord_user_id=row.discord_user_id if row else None,
            telegram_user_id=row.telegram_user_id if row else None,
            plan_key=row.plan_key if row else None,
            event_type="invoice_paid",
            amount_cents=amount,
            currency=currency,
            status="succeeded",
            description=f"Invoice paid: {inv_id}",
        )
    )
    db.commit()


def _handle_invoice_failed(db: Session, obj: dict) -> None:
    sid = _invoice_subscription_id(obj)
    if not sid:
        return
    row = db.scalar(select(Subscriber).where(Subscriber.stripe_subscription_id == sid))
    if row:
        row.status = "past_due"
        db.add(
            PaymentEvent(
                stripe_invoice_id=obj.get("id"),
                stripe_subscription_id=sid,
                stripe_customer_id=row.stripe_customer_id,
                discord_user_id=row.discord_user_id,
                telegram_user_id=row.telegram_user_id,
                plan_key=row.plan_key,
                event_type="invoice_failed",
                amount_cents=obj.get("amount_due"),
                currency=obj.get("currency"),
                status="failed",
                description="Invoice payment failed",
            )
        )
        db.commit()


def _handle_refund(db: Session, obj: dict) -> None:
    db.add(
        PaymentEvent(
            stripe_event_id=obj.get("id"),
            stripe_customer_id=obj.get("customer"),
            event_type="refund",
            amount_cents=obj.get("amount_refunded") or obj.get("amount"),
            currency=obj.get("currency"),
            status="refunded",
            description="Charge refunded",
        )
    )
    db.commit()
