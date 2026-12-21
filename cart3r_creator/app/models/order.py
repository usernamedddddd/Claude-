"""One-time image pack orders: paid on PAYMENT_URL, confirmed and delivered by the creator by hand."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    # Short code the buyer puts in the payment message so the admin can match the payment
    code: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    # Secret part of the buyer's order-status URL
    token: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    pack_key: Mapped[str] = mapped_column(String(64), index=True)
    price: Mapped[str] = mapped_column(String(16))
    # Where the creator sends the pack (Discord / Telegram / Snapchat handle or email)
    contact: Mapped[str] = mapped_column(String(128))
    ref: Mapped[str | None] = mapped_column(String(64), nullable=True)
    ip: Mapped[str | None] = mapped_column(String(64), nullable=True)

    status: Mapped[str] = mapped_column(String(16), default="pending", index=True)
    # pending | paid | sent | canceled
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
