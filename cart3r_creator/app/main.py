"""FastAPI application entrypoint."""
from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from app.config import get_settings
from app.models.base import init_db
from app.routers import admin, auth, public, shop

logging.basicConfig(level=logging.INFO)
settings = get_settings()

app = FastAPI(title=settings.app_name, version="2.1.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(public.router)
app.include_router(admin.router)
app.include_router(shop.router)


def check_production_secrets() -> None:
    """Refuse to start in production with the example credentials."""
    if not settings.is_production:
        return
    weak = []
    if "CHANGE_THIS" in settings.admin_password or len(settings.admin_password) < 12:
        weak.append("ADMIN_PASSWORD")
    if "CHANGE_THIS" in settings.session_secret or "dev-only" in settings.session_secret or len(settings.session_secret) < 32:
        weak.append("SESSION_SECRET")
    if weak:
        raise RuntimeError(f"Set strong values for {', '.join(weak)} before running with ENVIRONMENT=production")


@app.on_event("startup")
def on_startup() -> None:
    check_production_secrets()
    init_db()
    logging.getLogger("cart3r").info("%s started (%s)", settings.app_name, settings.environment)


@app.get("/")
def root():
    return RedirectResponse("/shop" if settings.packs else "/join")


# Legacy alias for older run scripts
# uvicorn app.main:app
