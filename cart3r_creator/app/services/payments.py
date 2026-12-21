"""Stripe payment helpers — checkout, portal, webhook verification, reconciliation."""
from __future__ import annotations

import logging
import re
import secrets
from typing import Any

import stripe

from app.config import get_settings

logger = logging.getLogger("cart3r.payments")
settings = get_settings()
stripe.api_key = settings.stripe_secret_key or ""


_REF_RE = re.compile(r"[^a-z0-9_-]")


def clean_ref(ref: str | None) -> str:
    """Normalize a traffic-source tag (?ref=TikTok -> tiktok)."""
    return _REF_RE.sub("", (ref or "").strip().lower())[:32]


def new_claim_code() -> str:
    # 10 url-safe chars: fits Telegram's 64-char /start payload with room to spare
    return secrets.token_urlsafe(8)[:10].replace("-", "x").replace("_", "y")


def create_checkout(
    plan_key: str,
    *,
    discord_user_id: str | None = None,
    telegram_user_id: str | None = None,
    source: str = "discord",
    ref: str | None = None,
) -> str:
    """Create a Stripe Checkout Session in subscription mode. Returns the URL.

    Web buyers (no Discord/Telegram ID) get a claim code in metadata so they can
    link their account to the bots after paying.
    """
    if not stripe.api_key:
        raise RuntimeError("Stripe is not configured (STRIPE_SECRET_KEY missing).")

    plan = settings.plan_by_key(plan_key)
    if not plan:
        raise ValueError(f"Unknown plan key: {plan_key}")
    price_id = plan.get("stripe_price_id") or ""
    if not price_id or "REPLACE" in price_id:
        raise ValueError(
            f"Plan '{plan_key}' has no valid Stripe Price ID. "
            "Create a recurring price in Stripe and set it in PLANS_JSON."
        )

    metadata: dict[str, str] = {
        "plan_key": plan_key,
        "source": source,
        "claim_code": new_claim_code(),
    }
    if discord_user_id:
        metadata["discord_user_id"] = str(discord_user_id)
    if telegram_user_id:
        metadata["telegram_user_id"] = str(telegram_user_id)
    ref = clean_ref(ref)
    if ref:
        metadata["ref"] = ref

    subscription_data: dict[str, Any] = {"metadata": metadata}
    trial_days = int(plan.get("trial_days") or 0)
    if trial_days > 0:
        subscription_data["trial_period_days"] = trial_days

    client_ref = discord_user_id or telegram_user_id or f"web-{metadata['claim_code']}"

    session = stripe.checkout.Session.create(
        mode="subscription",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=settings.stripe_success_url + "?session_id={CHECKOUT_SESSION_ID}",
        cancel_url=settings.stripe_cancel_url,
        client_reference_id=str(client_ref),
        metadata=metadata,
        subscription_data=subscription_data,
        allow_promotion_codes=True,
        billing_address_collection="auto",
        # Apple Pay / Google Pay appear automatically on supported devices when
        # enabled in Stripe Dashboard -> Settings -> Payment methods.
    )
    return session.url


def checkout_claim_info(session_id: str) -> dict[str, str] | None:
    """Return plan + claim code for a completed checkout, or None."""
    if not stripe.api_key or not session_id.startswith("cs_"):
        return None
    try:
        session = stripe.checkout.Session.retrieve(session_id)
    except Exception as e:  # noqa: BLE001 - any Stripe error means "can't show claim info"
        logger.warning("Could not retrieve checkout session: %s", e)
        return None
    if session.get("status") != "complete":
        return None
    meta = session.get("metadata") or {}
    return {
        "plan_key": meta.get("plan_key", ""),
        "claim_code": meta.get("claim_code", ""),
        "linked_discord": meta.get("discord_user_id", ""),
        "linked_telegram": meta.get("telegram_user_id", ""),
    }


def create_billing_portal(customer_id: str) -> str:
    """Stripe Customer Portal for self-service cancel / payment method update."""
    if not stripe.api_key:
        raise RuntimeError("Stripe is not configured.")
    session = stripe.billing_portal.Session.create(
        customer=customer_id,
        return_url=settings.stripe_portal_return_url,
    )
    return session.url


def verify_webhook(payload: bytes, signature: str) -> dict[str, Any]:
    secret = settings.stripe_webhook_secret
    if not secret:
        raise RuntimeError("STRIPE_WEBHOOK_SECRET is not configured.")
    return stripe.Webhook.construct_event(payload, signature, secret)


def summarize_event(event: dict[str, Any]) -> str:
    typ = event.get("type", "")
    obj = event.get("data", {}).get("object", {})
    parts = [typ]
    if obj.get("id"):
        parts.append(f"id={obj['id']}")
    if obj.get("customer"):
        parts.append(f"cust={obj['customer']}")
    if obj.get("subscription"):
        parts.append(f"sub={obj['subscription']}")
    return " | ".join(parts)
