"""
Telegram bot for CART3R Creator.
Commands: /start /plans /subscribe /status /portal /claim /access
Tap-to-buy inline buttons, deep links (t.me/<bot>?start=<plan> or ?start=claim_<code>),
single-use invites to private paid chats, and automatic removal when a membership ends.
"""
from __future__ import annotations

import asyncio
import html
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from telegram import (
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MenuButtonWebApp,
    Update,
    WebAppInfo,
)
from telegram.constants import ParseMode
from telegram.error import TelegramError
from telegram.ext import Application, CallbackQueryHandler, CommandHandler, ContextTypes

from app.config import get_settings
from app.models.base import SessionLocal, init_db
from app.models.subscriber import Subscriber
from app.services import membership
from app.services.payments import create_billing_portal, create_checkout

logger = logging.getLogger("cart3r.telegram")
settings = get_settings()
ACCESS_SYNC_SECONDS = 60

BILLING_NOTE = "<i>Memberships renew automatically until you cancel. Cancel anytime with /portal.</i>"


def _e(text: object) -> str:
    return html.escape(str(text or ""))


def _plan_chat_ids(plan_key: str) -> list[int]:
    """Private chats a plan unlocks: plan "telegram_chat_id" (one ID or a list)."""
    raw = (settings.plan_by_key(plan_key) or {}).get("telegram_chat_id")
    values = raw if isinstance(raw, list) else [raw]
    out = []
    for v in values:
        try:
            out.append(int(v))
        except (TypeError, ValueError):
            continue
    return out


def _plans_text() -> str:
    lines = [f"<b>{_e(settings.app_name)} — Memberships</b>", ""]
    for p in settings.plans:
        trial = f" · {int(p['trial_days'])}-day free trial" if p.get("trial_days") else ""
        lines.append(f"<b>{_e(p.get('name', p['key']))}</b> — {_e(p.get('price_label'))}{trial}")
        for f in p.get("features") or [p.get("description")]:
            if f:
                lines.append(f"  • {_e(f)}")
        lines.append("")
    lines.append(BILLING_NOTE)
    return "\n".join(lines)


def _plans_keyboard() -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(f"{p.get('name', p['key'])} · {p.get('price_label', '')}", callback_data=f"plan:{p['key']}")]
        for p in settings.plans
    ]
    if settings.packs:
        # Link only: pack payment and delivery happen off Telegram.
        rows.append([InlineKeyboardButton("Image packs (18+)", url=f"{settings.public_base_url.rstrip('/')}/shop?ref=telegram")])
    return InlineKeyboardMarkup(rows)


async def _send_checkout(update: Update, plan_key: str) -> None:
    msg = update.effective_message
    user = update.effective_user
    if not msg or not user:
        return
    plan = settings.plan_by_key(plan_key)
    if not plan:
        await msg.reply_text("Unknown plan. Use /plans to see the options.")
        return
    try:
        url = await asyncio.to_thread(
            create_checkout, plan_key, telegram_user_id=str(user.id), source="telegram", ref="telegram"
        )
    except (ValueError, RuntimeError) as e:
        await msg.reply_text(f"Checkout unavailable: {e}")
        return
    except Exception:
        logger.exception("Telegram checkout failed")
        await msg.reply_text("Checkout temporarily unavailable. Try again shortly.")
        return
    label = "Start free trial" if plan.get("trial_days") else f"Pay {plan.get('price_label', '')}".strip()
    await msg.reply_text(
        f"<b>{_e(plan.get('name', plan_key))}</b> — {_e(plan.get('price_label'))}\n\n"
        "Secure Stripe checkout (card, Apple Pay, Google Pay). This link is just for you.\n"
        f"{BILLING_NOTE}",
        parse_mode=ParseMode.HTML,
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton(label, url=url)]]),
    )


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if not msg:
        return
    payload = (context.args or [""])[0]
    if payload.startswith("claim_"):
        await _do_claim(update, payload.removeprefix("claim_"))
        return
    if payload and settings.plan_by_key(payload):
        await _send_checkout(update, payload)
        return
    await msg.reply_text(
        f"Welcome to <b>{_e(settings.app_name)}</b>.\n{_e(settings.creator_tagline)}\n\n"
        "Tap a plan below to get a secure checkout link.\n\n"
        "/status — your membership\n/access — private chat invite\n/portal — update card or cancel\n"
        "/claim CODE — link a website purchase",
        parse_mode=ParseMode.HTML,
        reply_markup=_plans_keyboard() if settings.plans or settings.packs else None,
    )


async def plans_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if not msg:
        return
    if not settings.plans:
        await msg.reply_text("No plans configured yet.")
        return
    await msg.reply_text(_plans_text(), parse_mode=ParseMode.HTML, reply_markup=_plans_keyboard())


async def plan_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    if not q or not q.data:
        return
    await q.answer()
    await _send_checkout(update, q.data.removeprefix("plan:"))


async def subscribe_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    if not msg:
        return
    if not context.args:
        await msg.reply_text("Pick a plan:", reply_markup=_plans_keyboard())
        return
    await _send_checkout(update, context.args[0].strip().lower())


async def _do_claim(update: Update, code: str) -> None:
    msg = update.effective_message
    user = update.effective_user
    if not msg or not user:
        return
    db = SessionLocal()
    try:
        ok, text = membership.claim(db, code, telegram_user_id=str(user.id))
    finally:
        db.close()
    text = text.replace("**", "")
    if ok:
        text += " Run /access to get your private chat invite."
    await msg.reply_text(text)


async def claim_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        if update.effective_message:
            await update.effective_message.reply_text("Usage: /claim CODE (from your payment confirmation page)")
        return
    await _do_claim(update, context.args[0])


async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    if not msg or not user:
        return
    db = SessionLocal()
    try:
        rows = membership.find_for_user(db, telegram_user_id=str(user.id))
    finally:
        db.close()
    if not rows:
        await msg.reply_text("No membership found. Tap a plan to join:", reply_markup=_plans_keyboard())
        return
    lines = ["<b>Your memberships</b>"]
    for r in rows:
        period = f" · {r.current_period_end:%Y-%m-%d}" if r.current_period_end else ""
        lines.append(f"• <b>{_e(r.plan_key)}</b> — <code>{_e(r.status)}</code>{period}")
    await msg.reply_text("\n".join(lines), parse_mode=ParseMode.HTML)


async def access_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send single-use invite links to the private chats the member's plan unlocks."""
    msg = update.effective_message
    user = update.effective_user
    if not msg or not user:
        return
    db = SessionLocal()
    try:
        rows = [r for r in membership.find_for_user(db, telegram_user_id=str(user.id)) if r.status == "active"]
        if not rows:
            await msg.reply_text("No active membership on this Telegram account. Use /plans, or /claim if you paid on the website.")
            return
        buttons = []
        expires = datetime.now(timezone.utc) + timedelta(hours=24)
        for r in rows:
            for chat_id in _plan_chat_ids(r.plan_key):
                try:
                    link = await context.bot.create_chat_invite_link(
                        chat_id, member_limit=1, expire_date=expires, name=f"cart3r-{r.id}"
                    )
                    chat = await context.bot.get_chat(chat_id)
                    buttons.append([InlineKeyboardButton(f"Join {chat.title or 'private chat'}", url=link.invite_link)])
                except TelegramError:
                    logger.exception("Invite creation failed for chat %s — is the bot an admin there?", chat_id)
            r.telegram_access = True
        db.commit()
    finally:
        db.close()
    if not buttons:
        await msg.reply_text("Your plan doesn't include a private Telegram chat, or the bot isn't set up there yet.")
        return
    await msg.reply_text(
        "Your single-use invite links (valid 24 hours):", reply_markup=InlineKeyboardMarkup(buttons)
    )


async def portal_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    user = update.effective_user
    if not msg or not user:
        return
    db = SessionLocal()
    try:
        customer = membership.billing_customer_for(db, telegram_user_id=str(user.id))
    finally:
        db.close()
    if not customer:
        await msg.reply_text("No billing account found. Subscribe first with /plans.")
        return
    try:
        url = await asyncio.to_thread(create_billing_portal, customer)
    except Exception:
        logger.exception("Telegram portal failed")
        await msg.reply_text("Billing portal temporarily unavailable.")
        return
    await msg.reply_text(
        "Update your card or cancel in the billing portal (private link):",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Open billing portal", url=url)]]),
    )


async def _remove_lapsed_members(app: Application) -> None:
    """Kick members whose subscription ended from paid chats (ban + unban = remove, can rejoin later)."""
    db = SessionLocal()
    try:
        rows = db.scalars(
            select(Subscriber).where(Subscriber.telegram_access.is_(True), Subscriber.status != "active")
        ).all()
        for r in rows:
            # Keep access if the same user still has another active sub for the same chat.
            active = [
                s for s in membership.find_for_user(db, telegram_user_id=r.telegram_user_id) if s.status == "active"
            ]
            keep = {c for s in active for c in _plan_chat_ids(s.plan_key)}
            for chat_id in _plan_chat_ids(r.plan_key):
                if chat_id in keep:
                    continue
                try:
                    await app.bot.ban_chat_member(chat_id, int(r.telegram_user_id))
                    await app.bot.unban_chat_member(chat_id, int(r.telegram_user_id), only_if_banned=True)
                except TelegramError:
                    logger.warning("Could not remove %s from chat %s", r.telegram_user_id, chat_id)
            r.telegram_access = False
        db.commit()
    finally:
        db.close()


async def _access_sync_loop(app: Application) -> None:
    while True:
        try:
            await _remove_lapsed_members(app)
        except Exception:
            logger.exception("Telegram access sync failed")
        await asyncio.sleep(ACCESS_SYNC_SECONDS)


async def _post_init(app: Application) -> None:
    await app.bot.set_my_commands(
        [
            BotCommand("plans", "View plans and subscribe"),
            BotCommand("status", "Your membership status"),
            BotCommand("access", "Get your private chat invite"),
            BotCommand("portal", "Update card or cancel"),
            BotCommand("claim", "Link a website purchase"),
        ]
    )
    # Telegram Mini App: the /join page opens inside Telegram (iOS + Android). Telegram requires HTTPS.
    if settings.public_base_url.startswith("https://"):
        await app.bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(
                text="Join", web_app=WebAppInfo(url=f"{settings.public_base_url.rstrip('/')}/join?ref=telegram")
            )
        )
    app.bot_data["access_task"] = asyncio.create_task(_access_sync_loop(app))


def build_app() -> Application:
    token = settings.telegram_bot_token
    if not token:
        raise SystemExit("Set TELEGRAM_BOT_TOKEN in .env to run the Telegram bot")
    init_db()
    app = Application.builder().token(token).post_init(_post_init).build()
    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("plans", plans_cmd))
    app.add_handler(CommandHandler("subscribe", subscribe_cmd))
    app.add_handler(CommandHandler("claim", claim_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("access", access_cmd))
    app.add_handler(CommandHandler("portal", portal_cmd))
    app.add_handler(CallbackQueryHandler(plan_button, pattern=r"^plan:"))
    return app


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    application = build_app()
    print("[Telegram] Bot starting polling...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
