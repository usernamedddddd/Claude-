"""Admin session auth (cookie-based)."""
from __future__ import annotations

import hmac
import time
from collections import defaultdict, deque

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from app.config import get_settings
from app.models.base import SessionLocal
from app.services.activity import log_activity

router = APIRouter(tags=["auth"])
templates = Jinja2Templates(directory="app/templates")
settings = get_settings()


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(settings.session_secret)


def is_signed_in(request: Request) -> bool:
    cookie = request.cookies.get("cart3r_admin")
    if not cookie:
        return False
    try:
        data = _serializer().loads(cookie, max_age=60 * 60 * 8)
        return data.get("user") == settings.admin_username
    except (BadSignature, SignatureExpired):
        return False


def require_admin(request: Request) -> None:
    if not is_signed_in(request):
        raise HTTPException(status_code=401, detail="Admin login required")


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    if is_signed_in(request):
        return RedirectResponse("/admin", status_code=303)
    return templates.TemplateResponse(
        "login.html", {"request": request, "app_name": settings.app_name}
    )


# shortcut: in-memory, per-process limiter; move to Redis if the web runs as several workers.
_FAILED: dict[str, deque[float]] = defaultdict(deque)
MAX_FAILS = 5
WINDOW_SECONDS = 15 * 60


def _too_many_attempts(ip: str) -> bool:
    q = _FAILED[ip]
    cutoff = time.monotonic() - WINDOW_SECONDS
    while q and q[0] < cutoff:
        q.popleft()
    return len(q) >= MAX_FAILS


def _login_error(request: Request, message: str, status: int):
    return templates.TemplateResponse(
        "login.html",
        {"request": request, "app_name": settings.app_name, "error": message},
        status_code=status,
    )


@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...)):
    ip = request.client.host if request.client else "unknown"
    if _too_many_attempts(ip):
        return _login_error(request, "Too many failed sign-ins. Wait 15 minutes and try again.", 429)
    user_ok = hmac.compare_digest(username.encode(), settings.admin_username.encode())
    pass_ok = hmac.compare_digest(password.encode(), settings.admin_password.encode())
    if not (user_ok and pass_ok):
        _FAILED[ip].append(time.monotonic())
        return _login_error(request, "Username or password is incorrect.", 401)
    _FAILED.pop(ip, None)
    token = _serializer().dumps({"user": username})
    resp = RedirectResponse("/admin", status_code=303)
    resp.set_cookie(
        "cart3r_admin",
        token,
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
        max_age=60 * 60 * 8,
    )
    db = SessionLocal()
    try:
        log_activity(db, action="login", actor=username, ip=request.client.host if request.client else None)
    finally:
        db.close()
    return resp


@router.post("/logout")
def logout():
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie("cart3r_admin")
    return resp
