"""Application configuration — all secrets from environment."""
from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Any

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    app_name: str = Field(default="CART3R Creator", alias="APP_NAME")
    environment: str = Field(default="development", alias="ENVIRONMENT")
    public_base_url: str = Field(default="http://127.0.0.1:8000", alias="PUBLIC_BASE_URL")
    database_url: str = Field(default="sqlite:///./data/cart3r_creator.db", alias="DATABASE_URL")

    admin_username: str = Field(default="admin", alias="ADMIN_USERNAME")
    admin_password: str = Field(default="CHANGE_THIS_LONG_RANDOM_PASSWORD", alias="ADMIN_PASSWORD")
    session_secret: str = Field(default="dev-only-change-me-in-production", alias="SESSION_SECRET")

    discord_bot_token: str = Field(default="", alias="DISCORD_BOT_TOKEN")
    discord_guild_id: str = Field(default="", alias="DISCORD_GUILD_ID")

    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    telegram_admin_chat_id: str = Field(default="", alias="TELEGRAM_ADMIN_CHAT_ID")

    stripe_secret_key: str = Field(default="", alias="STRIPE_SECRET_KEY")
    stripe_webhook_secret: str = Field(default="", alias="STRIPE_WEBHOOK_SECRET")
    stripe_success_url: str = Field(default="http://127.0.0.1:8000/checkout/success", alias="STRIPE_SUCCESS_URL")
    stripe_cancel_url: str = Field(default="http://127.0.0.1:8000/checkout/cancel", alias="STRIPE_CANCEL_URL")
    stripe_portal_return_url: str = Field(default="http://127.0.0.1:8000/admin", alias="STRIPE_PORTAL_RETURN_URL")

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gpt-4.1-mini", alias="OPENAI_MODEL")

    plans_json: str = Field(default="[]", alias="PLANS_JSON")
    default_currency: str = Field(default="usd", alias="DEFAULT_CURRENCY")
    support_contact: str = Field(default="@creator", alias="SUPPORT_CONTACT")

    # Shared secret bots send as X-Bot-Secret when calling /api/checkout or /api/portal by user ID
    bot_api_secret: str = Field(default="", alias="BOT_API_SECRET")
    # Conversion links shown on the public /join page
    discord_invite_url: str = Field(default="", alias="DISCORD_INVITE_URL")
    telegram_bot_username: str = Field(default="", alias="TELEGRAM_BOT_USERNAME")
    # One-time image packs: buyer pays on PAYMENT_URL (e.g. a Throne page) with the order code
    # in the message; the creator confirms and sends the pack by hand.
    packs_json: str = Field(default="[]", alias="PACKS_JSON")
    payment_url: str = Field(default="", alias="PAYMENT_URL")
    payment_method: str = Field(default="Throne", alias="PAYMENT_METHOD")

    creator_tagline: str = Field(
        default="Members-only drops, early access and a direct line to the creator.",
        alias="CREATOR_TAGLINE",
    )

    class Config:
        populate_by_name = True
        extra = "ignore"

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"

    @property
    def plans(self) -> list[dict[str, Any]]:
        try:
            data = json.loads(self.plans_json or "[]")
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            return []

    def plan_by_key(self, key: str) -> dict[str, Any] | None:
        return next((p for p in self.plans if p.get("key") == key), None)

    @property
    def packs(self) -> list[dict[str, Any]]:
        try:
            data = json.loads(self.packs_json or "[]")
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            return []

    def pack_by_key(self, key: str) -> dict[str, Any] | None:
        return next((p for p in self.packs if p.get("key") == key), None)

    @property
    def telegram_link(self) -> str:
        name = self.telegram_bot_username.lstrip("@")
        return f"https://t.me/{name}" if name else ""


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Backward-compatible helpers used by older code paths
def env(key: str, default: str = "") -> str:
    return os.getenv(key, default)


def plans() -> list[dict[str, Any]]:
    return get_settings().plans


APP_NAME = get_settings().app_name
DATABASE_URL = get_settings().database_url
