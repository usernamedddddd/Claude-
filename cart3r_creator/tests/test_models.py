"""Basic model and config tests."""
import os
import sys

# Ensure project root on path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SESSION_SECRET", "test-secret-key-for-pytest")
os.environ.setdefault("ADMIN_PASSWORD", "testpass")
os.environ.setdefault(
    "PLANS_JSON",
    '[{"key":"supporter","name":"Supporter","description":"Test","price_label":"$5","stripe_price_id":"price_test","discord_role_id":"1"}]',
)

from app.config import get_settings
from app.models.base import Base, engine, init_db, SessionLocal
from app.models.subscriber import Subscriber
from app.models.draft import Draft


def test_settings_plans():
    get_settings.cache_clear()
    s = get_settings()
    assert len(s.plans) >= 1
    assert s.plan_by_key("supporter") is not None


def test_init_db_and_subscriber():
    init_db()
    db = SessionLocal()
    try:
        sub = Subscriber(
            discord_user_id="123",
            plan_key="supporter",
            status="active",
            source="discord",
        )
        db.add(sub)
        db.commit()
        db.refresh(sub)
        assert sub.id is not None
        assert sub.is_active()
    finally:
        db.close()


def test_draft_defaults():
    init_db()
    db = SessionLocal()
    try:
        d = Draft(body="Hello test", recipient_label="Test User")
        db.add(d)
        db.commit()
        db.refresh(d)
        assert d.status == "pending"
        assert d.channel == "general"
    finally:
        db.close()
