"""AI message drafts — always require human approval before any send."""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Draft(Base):
    __tablename__ = "drafts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    recipient_label: Mapped[str] = mapped_column(String(128), default="Community")
    channel: Mapped[str] = mapped_column(String(32), default="general")  # discord | telegram | email | general
    customer_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    offer_context: Mapped[str | None] = mapped_column(Text, nullable=True)
    body: Mapped[str] = mapped_column(Text)

    status: Mapped[str] = mapped_column(String(24), default="pending", index=True)
    # pending | approved | rejected | sent_manually

    created_by: Mapped[str] = mapped_column(String(64), default="admin")
    approved_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
