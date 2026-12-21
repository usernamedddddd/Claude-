"""Admin dashboard API and HTML."""
from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import Numeric, func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.activity import AdminActivity
from app.models.base import get_db
from app.models.draft import Draft
from app.models.order import Order
from app.models.payment import PaymentEvent
from app.models.subscriber import Subscriber
from app.routers.auth import is_signed_in, require_admin
from app.services.activity import log_activity
from app.services.ai import draft_reply
from app.services import shop

router = APIRouter(tags=["admin"])
templates = Jinja2Templates(directory="app/templates")
settings = get_settings()


@router.get("/admin", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    if not is_signed_in(request):
        return RedirectResponse("/login", status_code=303)

    counts = {
        "subscribers": db.scalar(select(func.count()).select_from(Subscriber)) or 0,
        "active": db.scalar(
            select(func.count()).select_from(Subscriber).where(Subscriber.status == "active")
        )
        or 0,
        "past_due": db.scalar(
            select(func.count()).select_from(Subscriber).where(Subscriber.status == "past_due")
        )
        or 0,
        "pending_drafts": db.scalar(
            select(func.count()).select_from(Draft).where(Draft.status == "pending")
        )
        or 0,
    }
    subs = db.scalars(select(Subscriber).order_by(Subscriber.created_at.desc()).limit(20)).all()
    drafts = db.scalars(
        select(Draft).where(Draft.status == "pending").order_by(Draft.created_at.desc()).limit(20)
    ).all()
    payments = db.scalars(
        select(PaymentEvent).order_by(PaymentEvent.created_at.desc()).limit(15)
    ).all()
    activities = db.scalars(
        select(AdminActivity).order_by(AdminActivity.created_at.desc()).limit(15)
    ).all()
    open_orders = db.scalars(
        select(Order).where(Order.status.in_(("pending", "paid"))).order_by(Order.created_at.desc()).limit(100)
    ).all()
    recent_sent = db.scalars(
        select(Order).where(Order.status == "sent").order_by(Order.sent_at.desc()).limit(15)
    ).all()
    sales = db.execute(
        select(Order.ref, func.count(), func.sum(func.cast(Order.price, Numeric(10, 2))))
        .where(Order.status.in_(("paid", "sent")))
        .group_by(Order.ref)
        .order_by(func.count().desc())
    ).all()
    # Where paying members come from: source (discord/telegram/web) + ref tag
    by_channel = db.execute(
        select(Subscriber.source, Subscriber.ref, func.count())
        .where(Subscriber.status == "active")
        .group_by(Subscriber.source, Subscriber.ref)
        .order_by(func.count().desc())
    ).all()

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "app_name": settings.app_name,
            "counts": counts,
            "subs": subs,
            "drafts": drafts,
            "payments": payments,
            "activities": activities,
            "plans": settings.plans,
            "by_channel": by_channel,
            "open_orders": open_orders,
            "recent_sent": recent_sent,
            "sales": sales,
            "packs": {p.get("key"): p.get("name", p.get("key")) for p in settings.packs},
            "share_links": _share_links(),
        },
    )


def _share_links() -> list[tuple[str, str]]:
    base = settings.public_base_url.rstrip("/")
    links = []
    if settings.packs:
        links += [
            (f"Pack shop ({place})", f"{base}/shop?ref={place.lower()}")
            for place in ("TikTok", "Instagram", "X", "Reddit", "Snapchat", "Discord", "Telegram")
        ]
    links += [
        (f"Link in bio ({place})", f"{base}/join?ref={place.lower()}")
        for place in ("TikTok", "Instagram", "YouTube", "X", "Twitch", "Reddit")
    ]
    if settings.telegram_link:
        links.append(("Telegram bot", f"{settings.telegram_link}?start=menu"))
        links += [(f"Telegram: {p.get('name', p['key'])}", f"{settings.telegram_link}?start={p['key']}") for p in settings.plans]
    if settings.discord_invite_url:
        links.append(("Discord invite", settings.discord_invite_url))
    return links


@router.get("/api/admin/overview", dependencies=[Depends(require_admin)])
def overview(db: Session = Depends(get_db)):
    return {
        "subscribers": db.scalar(select(func.count()).select_from(Subscriber)) or 0,
        "active": db.scalar(
            select(func.count()).select_from(Subscriber).where(Subscriber.status == "active")
        )
        or 0,
        "past_due": db.scalar(
            select(func.count()).select_from(Subscriber).where(Subscriber.status == "past_due")
        )
        or 0,
        "pending_drafts": db.scalar(
            select(func.count()).select_from(Draft).where(Draft.status == "pending")
        )
        or 0,
    }


@router.get("/api/admin/subscribers", dependencies=[Depends(require_admin)])
def list_subscribers(db: Session = Depends(get_db)):
    rows = db.scalars(select(Subscriber).order_by(Subscriber.created_at.desc()).limit(200)).all()
    return [
        {
            "id": s.id,
            "discord_user_id": s.discord_user_id,
            "telegram_user_id": s.telegram_user_id,
            "plan": s.plan_key,
            "status": s.status,
            "source": s.source,
            "current_period_end": s.current_period_end.isoformat() if s.current_period_end else None,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        }
        for s in rows
    ]


@router.get("/api/admin/payments", dependencies=[Depends(require_admin)])
def list_payments(db: Session = Depends(get_db)):
    rows = db.scalars(select(PaymentEvent).order_by(PaymentEvent.created_at.desc()).limit(100)).all()
    return [
        {
            "id": p.id,
            "event_type": p.event_type,
            "amount_cents": p.amount_cents,
            "currency": p.currency,
            "status": p.status,
            "plan_key": p.plan_key,
            "discord_user_id": p.discord_user_id,
            "telegram_user_id": p.telegram_user_id,
            "created_at": p.created_at.isoformat() if p.created_at else None,
            "description": p.description,
        }
        for p in rows
    ]


@router.get("/api/admin/drafts", dependencies=[Depends(require_admin)])
def list_drafts(db: Session = Depends(get_db), status: str | None = None):
    q = select(Draft).order_by(Draft.created_at.desc()).limit(50)
    if status:
        q = q.where(Draft.status == status)
    rows = db.scalars(q).all()
    return [
        {
            "id": d.id,
            "recipient_label": d.recipient_label,
            "channel": d.channel,
            "body": d.body,
            "status": d.status,
            "created_at": d.created_at.isoformat() if d.created_at else None,
        }
        for d in rows
    ]


@router.post("/api/admin/drafts", dependencies=[Depends(require_admin)])
async def create_draft(request: Request, db: Session = Depends(get_db)):
    data = await request.json()
    customer_message = str(data.get("customer_message") or "")
    offer_context = str(data.get("offer_context") or "")
    recipient = str(data.get("recipient_label") or "Community")[:128]
    channel = str(data.get("channel") or "general")[:32]

    body = draft_reply(
        customer_message,
        offer_context,
        channel=channel,
    )
    d = Draft(
        recipient_label=recipient,
        channel=channel,
        customer_message=customer_message or None,
        offer_context=offer_context or None,
        body=body,
        status="pending",
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    log_activity(
        db,
        action="draft_create",
        target_type="draft",
        target_id=str(d.id),
        detail=f"channel={channel}",
        ip=request.client.host if request.client else None,
    )
    return {"id": d.id, "body": d.body, "status": d.status}


@router.post("/api/admin/drafts/{draft_id}/{action}", dependencies=[Depends(require_admin)])
def draft_action(
    draft_id: int,
    action: str,
    request: Request,
    db: Session = Depends(get_db),
):
    d = db.get(Draft, draft_id)
    if not d:
        raise HTTPException(404, "Draft not found")
    if action not in ("approve", "reject"):
        raise HTTPException(400, "Invalid action")

    d.status = "approved" if action == "approve" else "rejected"
    if action == "approve":
        d.approved_at = datetime.now(timezone.utc)
        d.approved_by = "admin"
    db.commit()
    log_activity(
        db,
        action=f"draft_{action}",
        target_type="draft",
        target_id=str(d.id),
        ip=request.client.host if request.client else None,
    )
    return {
        "id": d.id,
        "status": d.status,
        "note": "Approved for manual sending only — no message was sent by the system.",
    }


@router.get("/api/admin/activity", dependencies=[Depends(require_admin)])
def list_activity(db: Session = Depends(get_db)):
    rows = db.scalars(select(AdminActivity).order_by(AdminActivity.created_at.desc()).limit(50)).all()
    return [
        {
            "id": a.id,
            "actor": a.actor,
            "action": a.action,
            "target_type": a.target_type,
            "target_id": a.target_id,
            "detail": a.detail,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in rows
    ]


@router.post("/api/admin/orders/{order_id}/{action}", dependencies=[Depends(require_admin)])
def order_action(order_id: int, action: str, request: Request, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    try:
        shop.set_status(order, action)
    except ValueError as e:
        raise HTTPException(400, str(e))
    db.commit()
    log_activity(
        db,
        action=f"order_{action}",
        target_type="order",
        target_id=order.code,
        ip=request.client.host if request.client else None,
    )
    return {"id": order.id, "status": order.status}
