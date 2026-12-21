"""Public image pack shop (18+) and order-status pages. Packs are delivered by hand."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models.base import get_db
from app.models.order import Order
from app.services import shop
from app.services.payments import clean_ref

router = APIRouter(tags=["shop"])
templates = Jinja2Templates(directory="app/templates")
settings = get_settings()
AGE_COOKIE = "cart3r_18"


def _ctx(request: Request, **extra):
    return {
        "request": request,
        "app_name": settings.app_name,
        "support_contact": settings.support_contact,
        "payment_method": settings.payment_method,
        **extra,
    }


@router.get("/shop", response_class=HTMLResponse)
def shop_page(request: Request, ref: str = ""):
    ref = clean_ref(ref)
    if request.cookies.get(AGE_COOKIE) != "1":
        return templates.TemplateResponse("age_gate.html", _ctx(request, ref=ref))
    packs = []
    for p in settings.packs:
        try:
            price = shop.pack_price(p)
        except ValueError:
            continue  # misconfigured packs stay hidden instead of breaking the page
        packs.append({**p, "price": price})
    return templates.TemplateResponse("shop.html", _ctx(request, packs=packs, ref=ref))


@router.post("/shop/age")
async def confirm_age(request: Request):
    # shortcut: self-declared 18+ click-through; some US states and the UK require real age verification.
    form = await request.form()
    ref = clean_ref(str(form.get("ref", "")))
    resp = RedirectResponse(f"/shop?ref={ref}" if ref else "/shop", status_code=303)
    resp.set_cookie(AGE_COOKIE, "1", max_age=60 * 60 * 24 * 30, httponly=True, samesite="lax", secure=settings.is_production)
    return resp


@router.post("/api/orders")
async def create_order(request: Request, db: Session = Depends(get_db)):
    if request.cookies.get(AGE_COOKIE) != "1":
        raise HTTPException(403, "Confirm you are 18 or older first.")
    data = await request.json()
    try:
        order = shop.create_order(
            db,
            str(data.get("pack_key", "")).strip(),
            contact=str(data.get("contact") or ""),
            ref=str(data.get("ref") or ""),
            ip=request.client.host if request.client else None,
        )
    except (ValueError, RuntimeError) as e:
        raise HTTPException(400, str(e))
    return {"order_url": f"/orders/{order.token}"}


def _order(db: Session, token: str) -> Order:
    order = db.scalar(select(Order).where(Order.token == token))
    if not order:
        raise HTTPException(404, "Order not found. Check the link you saved.")
    return order


@router.get("/orders/{token}", response_class=HTMLResponse)
def order_page(token: str, request: Request, db: Session = Depends(get_db)):
    order = _order(db, token)
    pack = settings.pack_by_key(order.pack_key) or {"name": order.pack_key}
    return templates.TemplateResponse(
        "order.html",
        _ctx(
            request,
            order=order,
            pack=pack,
            payment_url=settings.payment_url,
            payment_method=settings.payment_method,
        ),
    )

