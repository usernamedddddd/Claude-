"""Webhook processing smoke tests (no live Stripe)."""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SESSION_SECRET", "test-secret")
os.environ.setdefault("PLANS_JSON", "[]")

from app.models.base import init_db, SessionLocal
from app.models.subscriber import Subscriber
from app.services.webhooks import process_stripe_event
from sqlalchemy import select


def _checkout_event(sub_id="sub_test1", discord="999"):
    return {
        "id": "evt_test_checkout_1",
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "mode": "subscription",
                "subscription": sub_id,
                "customer": "cus_test",
                "amount_total": 500,
                "currency": "usd",
                "metadata": {
                    "discord_user_id": discord,
                    "plan_key": "supporter",
                    "source": "discord",
                },
            }
        },
    }


def test_checkout_activates_subscriber():
    init_db()
    db = SessionLocal()
    try:
        result = process_stripe_event(db, _checkout_event())
        assert result.get("received") is True
        row = db.scalar(select(Subscriber).where(Subscriber.stripe_subscription_id == "sub_test1"))
        assert row is not None
        assert row.status == "active"
        assert row.discord_user_id == "999"
        assert row.plan_key == "supporter"

        # Idempotent
        result2 = process_stripe_event(db, _checkout_event())
        assert result2.get("duplicate") is True
    finally:
        db.close()
