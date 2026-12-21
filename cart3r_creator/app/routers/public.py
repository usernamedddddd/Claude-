"""Public API: plans, checkout, portal, health, Stripe webhooks."""
from __future__ import annotations

import hmac
import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.base import get_db
from app.services.membership import billing_customer_for
from app.services.payments import (
    checkout_claim_info,
    clean_ref,
    create_billing_portal,
    create_checkout,
    verify_webhook,
)
from app.services.webhooks import process_stripe_event

router = APIRouter(tags=["public"])
templates = Jinja2Templates(directory="app/templates")
settings = get_settings()
logger = logging.getLogger("cart3r.public")


@router.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name, "env": settings.environment}


@router.get("/api/plans")
def public_plans():
    keys = ("key", "name", "description", "price_label", "features")
    return [{k: p.get(k, "" if k != "features" else []) for k in keys} for p in settings.plans]


def require_bot_secret(request: Request) -> None:
    """Calls that act on a specific Discord/Telegram user must come from our bots."""
    expected = settings.bot_api_secret
    given = request.headers.get("x-bot-secret", "")
    if not expected or not hmac.compare_digest(given, expected):
        raise HTTPException(403, "This endpoint is for the CART3R bots only (X-Bot-Secret).")


@router.post("/api/checkout", dependencies=[Depends(require_bot_secret)])
async def checkout(request: Request):
    data = await request.json()
    plan_key = str(data.get("plan_key", "")).strip()
    discord_user_id = data.get("discord_user_id")
    telegram_user_id = data.get("telegram_user_id")
    source = str(data.get("source") or "discord")
    if not plan_key:
        raise HTTPException(400, "plan_key is required")
    if not discord_user_id and not telegram_user_id:
        raise HTTPException(400, "discord_user_id or telegram_user_id is required")
    try:
        url = create_checkout(
            plan_key,
            discord_user_id=str(discord_user_id) if discord_user_id else None,
            telegram_user_id=str(telegram_user_id) if telegram_user_id else None,
            source=source,
            ref=data.get("ref"),
        )
        return {"checkout_url": url}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(400, str(e))


@router.post("/api/checkout/web")
async def checkout_web(request: Request):
    """Public checkout from the /join page. Stripe collects the email; buyer claims access after."""
    data = await request.json()
    plan_key = str(data.get("plan_key", "")).strip()
    if not plan_key:
        raise HTTPException(400, "plan_key is required")
    try:
        return {"checkout_url": create_checkout(plan_key, source="web", ref=data.get("ref"))}
    except (ValueError, RuntimeError) as e:
        raise HTTPException(400, str(e))


@router.post("/api/portal", dependencies=[Depends(require_bot_secret)])
async def portal(request: Request, db: Session = Depends(get_db)):
    data = await request.json()
    discord_user_id = data.get("discord_user_id")
    telegram_user_id = data.get("telegram_user_id")
    if not discord_user_id and not telegram_user_id:
        raise HTTPException(400, "discord_user_id or telegram_user_id required")

    customer = billing_customer_for(
        db,
        discord_user_id=str(discord_user_id) if discord_user_id else None,
        telegram_user_id=str(telegram_user_id) if telegram_user_id else None,
    )
    if not customer:
        raise HTTPException(404, "No billing customer found for this user")
    try:
        return {"portal_url": create_billing_portal(customer)}
    except RuntimeError as e:
        raise HTTPException(400, str(e))


@router.post("/webhooks/stripe")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    try:
        event = verify_webhook(payload, sig)
    except Exception as e:
        logger.warning("Invalid Stripe webhook: %s", e)
        raise HTTPException(400, "Invalid Stripe webhook")
    try:
        return process_stripe_event(db, event)
    except Exception:
        logger.exception("Webhook processing error")
        raise HTTPException(500, "Webhook processing failed")


def _page_context(request: Request, **extra):
    return {
        "request": request,
        "app_name": settings.app_name,
        "tagline": settings.creator_tagline,
        "discord_invite_url": settings.discord_invite_url,
        "telegram_link": settings.telegram_link,
        "support_contact": settings.support_contact,
        **extra,
    }


@router.get("/join", response_class=HTMLResponse)
def join_page(request: Request, ref: str = ""):
    plans = [
        {k: p.get(k) for k in ("key", "name", "description", "price_label", "features", "trial_days", "featured")}
        for p in settings.plans
    ]
    return templates.TemplateResponse("join.html", _page_context(request, plans=plans, ref=clean_ref(ref)))


@router.get("/checkout/success", response_class=HTMLResponse)
def checkout_success(request: Request, session_id: str = ""):
    info = checkout_claim_info(session_id) if session_id else None
    return templates.TemplateResponse("success.html", _page_context(request, info=info))


@router.get("/checkout/cancel", response_class=HTMLResponse)
def checkout_cancel(request: Request):
    return templates.TemplateResponse("cancel.html", _page_context(request))


@router.get("/manifest.webmanifest")
def manifest():
    return JSONResponse(
        {
            "name": settings.app_name,
            "short_name": settings.app_name[:12],
            "start_url": "/join?source=homescreen",
            "scope": "/",
            "display": "standalone",
            "background_color": "#000000",
            "theme_color": "#000000",
            "icons": [
                {"src": "/static/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                {"src": "/static/icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
                {"src": "/static/icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            ],
            "shortcuts": [
                {"name": "Admin dashboard", "url": "/admin"},
            ],
        },
        media_type="application/manifest+json",
    )


@router.get("/sw.js")
def service_worker():
    # Served from the root so its scope covers the whole site.
    return FileResponse("app/static/sw.js", media_type="application/javascript")
