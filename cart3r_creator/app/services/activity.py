"""Admin activity logging."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.activity import AdminActivity


def log_activity(
    db: Session,
    *,
    action: str,
    actor: str = "admin",
    target_type: str | None = None,
    target_id: str | None = None,
    detail: str | None = None,
    ip: str | None = None,
) -> None:
    row = AdminActivity(
        actor=actor,
        action=action,
        target_type=target_type,
        target_id=str(target_id) if target_id is not None else None,
        detail=detail,
        ip=ip,
    )
    db.add(row)
    db.commit()
