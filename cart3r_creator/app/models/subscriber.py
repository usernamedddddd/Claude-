"""Subscriber model — Discord / Telegram members with active subscriptions."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Subscriber(Base):
    __tablename__ = "subscribers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # Platform identities
    discord_user_id: Mapped[str | None] = mapped_column(String(32), index=True, nullable=True)
    telegram_user_id: Mapped[str | None] = mapped_column(String(32), index=True, nullable=True)
    display_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Plan & Stripe
    plan_key: Mapped[str] = mapped_column(String(64), index=True)
    stripe_customer_id: Mapped[str | None] = mapped_column(String(128), index=True, nullable=True)
    stripe_subscription_id: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)

    # Lifecycle
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    # pending | active | past_due | canceled | incomplete

    current_period_end: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancel_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    canceled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    source: Mapped[str] = mapped_column(String(32), default="discord")  # discord | telegram | web
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Where the buyer came from (?ref=tiktok on /join, or the bot name)
    ref: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # One-time code a web buyer uses to link Discord (/claim) or Telegram (/start claim_<code>)
    claim_code: Mapped[str | None] = mapped_column(String(32), unique=True, index=True, nullable=True)
    # True once the Telegram bot has issued a private-chat invite; reset when access is removed
    telegram_access: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)

    def is_active(self) -> bool:
        return self.status == "active"
