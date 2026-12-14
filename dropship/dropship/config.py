"""Settings read from environment variables (see .env.example).

All money is stored and computed in integer cents to avoid float drift.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _bool(name: str, default: bool) -> bool:
    v = os.environ.get(name)
    return default if v is None else v.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    v = os.environ.get(name)
    return default if v in (None, "") else int(v)


def _float(name: str, default: float) -> float:
    v = os.environ.get(name)
    return default if v in (None, "") else float(v)


@dataclass
class Settings:
    db_path: Path = field(default_factory=lambda: Path(os.environ.get("DROPSHIP_DB", "dropship.db")))
    # Fernet key (urlsafe base64, 32 bytes) used to encrypt stored API credentials.
    secret_key: str = field(default_factory=lambda: os.environ.get("DROPSHIP_SECRET_KEY", ""))
    base_url: str = field(default_factory=lambda: os.environ.get("DROPSHIP_BASE_URL", "http://localhost:8000"))
    # Test payments mark an order paid without a processor. Never enable in production.
    allow_test_payments: bool = field(default_factory=lambda: _bool("DROPSHIP_ALLOW_TEST_PAYMENTS", False))
    cookie_secure: bool = field(default_factory=lambda: _bool("DROPSHIP_COOKIE_SECURE", False))
    session_hours: int = field(default_factory=lambda: _int("DROPSHIP_SESSION_HOURS", 12))
    claude_model: str = field(default_factory=lambda: os.environ.get("DROPSHIP_CLAUDE_MODEL", "claude-opus-5-5"))
    # Business assumptions (documented in docs/ARCHITECTURE.md). Cents unless noted.
    payment_fee_pct: float = field(default_factory=lambda: _float("DROPSHIP_PAYMENT_FEE_PCT", 0.029))
    payment_fee_fixed: int = field(default_factory=lambda: _int("DROPSHIP_PAYMENT_FEE_FIXED", 30))
    ad_cost_per_order: int = field(default_factory=lambda: _int("DROPSHIP_AD_COST_PER_ORDER", 2000))
    target_margin: float = field(default_factory=lambda: _float("DROPSHIP_TARGET_MARGIN", 0.20))
    stuck_paid_hours: int = field(default_factory=lambda: _int("DROPSHIP_STUCK_PAID_HOURS", 24))
    stuck_tracking_days: int = field(default_factory=lambda: _int("DROPSHIP_STUCK_TRACKING_DAYS", 5))


settings = Settings()


def reload() -> Settings:
    global settings
    settings = Settings()
    return settings
