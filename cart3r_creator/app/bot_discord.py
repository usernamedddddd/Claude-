"""
Discord bot for CART3R Creator.
Commands: /plans /subscribe /status /portal /claim, admin /post_panel
Persistent "Subscribe" buttons, automatic role sync, re-sync on member join.
"""
from __future__ import annotations

import asyncio
import logging
import os

import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
from sqlalchemy import select

from app.config import get_settings
from app.models.base import SessionLocal, init_db
from app.models.subscriber import Subscriber
from app.services import membership
from app.services.payments import create_billing_portal, create_checkout

load_dotenv()
logger = logging.getLogger("cart3r.discord")
settings = get_settings()

# Privileged intent required for reliable member lookup
intents = discord.Intents.default()
intents.members = True
intents.message_content = False

bot = commands.Bot(command_prefix="!", intents=intents)

BILLING_NOTE = (
    "**Recurring billing:** subscriptions renew automatically each period until you cancel. "
    "Cancel anytime with `/portal`."
)


def _plans_embed() -> discord.Embed:
    embed = discord.Embed(
        title=f"{settings.app_name} — Memberships",
        description=BILLING_NOTE + "\nTap a button below to get your private, secure checkout link.",
        color=0xE52D50,
    )
    for p in settings.plans:
        features = p.get("features") or []
        feat_text = "\n".join(f"• {f}" for f in features) if features else p.get("description", "")
        trial = f" · {p['trial_days']}-day free trial" if p.get("trial_days") else ""
        embed.add_field(
            name=f'{p.get("name", p["key"])} — {p.get("price_label", "")}{trial}',
            value=feat_text or "—",
            inline=False,
        )
    embed.set_footer(text="Secure checkout by Stripe • Card, Apple Pay, Google Pay • Cancel anytime")
    return embed


async def _checkout_message(user_id: int, plan_key: str) -> str:
    """Create a checkout link for this Discord user. Stripe's client is sync, so run it in a thread."""
    try:
        url = await asyncio.to_thread(
            create_checkout, plan_key, discord_user_id=str(user_id), source="discord", ref="discord"
        )
    except (ValueError, RuntimeError) as e:
        return f"Checkout unavailable: {e}"
    except Exception:
        logger.exception("checkout failed")
        return "Checkout service temporarily unavailable. Please try again shortly."
    plan = settings.plan_by_key(plan_key) or {}
    return (
        f"**Secure checkout for {plan.get('name', plan_key)}** ({plan.get('price_label', '')})\n"
        f"{url}\n\n"
        "• This link is just for you — don't share it.\n"
        "• Subscriptions renew until canceled.\n"
        "• Your role is added automatically after payment (usually within a minute)."
    )


class PlanButton(discord.ui.Button):
    def __init__(self, plan: dict, *, featured: bool) -> None:
        super().__init__(
            label=f"{plan.get('name', plan['key'])} · {plan.get('price_label', '')}"[:80],
            style=discord.ButtonStyle.danger if featured else discord.ButtonStyle.secondary,
            custom_id=f"cart3r:plan:{plan['key']}",
        )
        self.plan_key = plan["key"]

    async def callback(self, interaction: discord.Interaction) -> None:
        await interaction.response.defer(ephemeral=True, thinking=True)
        await interaction.followup.send(await _checkout_message(interaction.user.id, self.plan_key), ephemeral=True)


class PlansView(discord.ui.View):
    """Persistent view: buttons keep working after a bot restart."""

    def __init__(self) -> None:
        super().__init__(timeout=None)
        for i, p in enumerate(settings.plans[:20]):
            self.add_item(PlanButton(p, featured=bool(p.get("featured")) or i == len(settings.plans) - 1))
        if settings.public_base_url.startswith("https://"):
            self.add_item(
                discord.ui.Button(label="Plans on the web", url=f"{settings.public_base_url.rstrip('/')}/join?ref=discord")
            )


@bot.event
async def setup_hook() -> None:
    init_db()
    bot.add_view(PlansView())
    await bot.tree.sync()
    bot.loop.create_task(role_sync_loop())
    logger.info("Discord bot setup complete, commands synced")


@bot.event
async def on_ready() -> None:
    print(f"[Discord] Connected as {bot.user} (id={bot.user.id if bot.user else '?'})")


@bot.event
async def on_member_join(member: discord.Member) -> None:
    """Returning members get their paid roles back immediately instead of waiting for the loop."""
    if str(member.guild.id) != settings.discord_guild_id:
        return
    db = SessionLocal()
    try:
        rows = membership.find_for_user(db, discord_user_id=str(member.id))
    finally:
        db.close()
    for sub in rows:
        await _apply_role(member.guild, member, sub)


@bot.tree.command(name="plans", description="View membership plans and subscribe")
async def plans_cmd(interaction: discord.Interaction) -> None:
    if not settings.plans:
        await interaction.response.send_message("No plans configured yet. Check back soon.", ephemeral=True)
        return
    await interaction.response.send_message(embed=_plans_embed(), view=PlansView(), ephemeral=True)


@bot.tree.command(name="shop", description="Get the link to the image pack shop (18+)")
async def shop_cmd(interaction: discord.Interaction) -> None:
    if not settings.packs:
        await interaction.response.send_message("No packs available right now.", ephemeral=True)
        return
    # Link only: payment and delivery happen off Discord.
    view = discord.ui.View()
    view.add_item(discord.ui.Button(label="Open the shop (18+)", url=f"{settings.public_base_url.rstrip('/')}/shop?ref=discord"))
    await interaction.response.send_message("Packs are sold on the website (18+ only).", view=view, ephemeral=True)


@bot.tree.command(name="post_panel", description="Post a public membership panel with subscribe buttons in this channel")
@app_commands.default_permissions(manage_guild=True)
@app_commands.guild_only()
async def post_panel_cmd(interaction: discord.Interaction) -> None:
    if not settings.plans:
        await interaction.response.send_message("Set PLANS_JSON first.", ephemeral=True)
        return
    if not isinstance(interaction.channel, discord.abc.Messageable):
        await interaction.response.send_message("Run this in a text channel.", ephemeral=True)
        return
    await interaction.channel.send(embed=_plans_embed(), view=PlansView())
    await interaction.response.send_message("Panel posted. Pin it so new members see it.", ephemeral=True)


async def _plan_autocomplete(interaction: discord.Interaction, current: str) -> list[app_commands.Choice[str]]:
    current = current.lower()
    return [
        app_commands.Choice(name=f"{p.get('name', p['key'])} — {p.get('price_label', '')}"[:100], value=p["key"])
        for p in settings.plans
        if current in p["key"].lower() or current in str(p.get("name", "")).lower()
    ][:25]


@bot.tree.command(name="subscribe", description="Get a secure Stripe checkout link for a plan")
@app_commands.describe(plan="Which plan")
@app_commands.autocomplete(plan=_plan_autocomplete)
async def subscribe_cmd(interaction: discord.Interaction, plan: str) -> None:
    await interaction.response.defer(ephemeral=True)
    plan = plan.strip().lower()
    if not settings.plan_by_key(plan):
        keys = ", ".join(p["key"] for p in settings.plans) or "none"
        await interaction.followup.send(f"Unknown plan `{plan}`. Available: {keys}", ephemeral=True)
        return
    await interaction.followup.send(await _checkout_message(interaction.user.id, plan), ephemeral=True)


@bot.tree.command(name="claim", description="Link a membership you bought on the website")
@app_commands.describe(code="Claim code from your payment confirmation page")
async def claim_cmd(interaction: discord.Interaction, code: str) -> None:
    db = SessionLocal()
    try:
        ok, msg = membership.claim(db, code, discord_user_id=str(interaction.user.id))
        rows = membership.find_for_user(db, discord_user_id=str(interaction.user.id)) if ok else []
    finally:
        db.close()
    if ok and interaction.guild and isinstance(interaction.user, discord.Member):
        for sub in rows:
            await _apply_role(interaction.guild, interaction.user, sub)
        msg += " Your role has been added."
    elif ok:
        msg += " Your role will appear in the server within a minute."
    await interaction.response.send_message(msg, ephemeral=True)


@bot.tree.command(name="status", description="Check your membership status")
async def status_cmd(interaction: discord.Interaction) -> None:
    db = SessionLocal()
    try:
        rows = membership.find_for_user(db, discord_user_id=str(interaction.user.id))
    finally:
        db.close()

    if not rows:
        await interaction.response.send_message(
            "No membership found for your account.\nUse `/plans` to join, or `/claim` if you paid on the website.",
            ephemeral=True,
        )
        return

    lines = []
    for r in rows:
        period = f" · renews/ends {r.current_period_end:%Y-%m-%d}" if r.current_period_end else ""
        lines.append(f"• **{r.plan_key}** — `{r.status}`{period}")
    await interaction.response.send_message(
        "**Your memberships**\n" + "\n".join(lines) + "\n\nUse `/portal` to update your card or cancel.",
        ephemeral=True,
    )


@bot.tree.command(name="portal", description="Manage billing: update card or cancel")
async def portal_cmd(interaction: discord.Interaction) -> None:
    await interaction.response.defer(ephemeral=True)
    db = SessionLocal()
    try:
        customer = membership.billing_customer_for(db, discord_user_id=str(interaction.user.id))
    finally:
        db.close()
    if not customer:
        await interaction.followup.send("No billing account found. Subscribe first with `/plans`.", ephemeral=True)
        return
    try:
        url = await asyncio.to_thread(create_billing_portal, customer)
    except Exception:
        logger.exception("portal command failed")
        await interaction.followup.send("Billing portal temporarily unavailable.", ephemeral=True)
        return
    await interaction.followup.send(
        f"**Billing portal** (private link)\n{url}\n\nUpdate your payment method or cancel there.",
        ephemeral=True,
    )


async def _apply_role(guild: discord.Guild, member: discord.Member, sub: Subscriber) -> None:
    plan = settings.plan_by_key(sub.plan_key)
    rid = (plan or {}).get("discord_role_id")
    if not rid or not str(rid).isdigit():
        return
    role = guild.get_role(int(rid))
    if not role:
        return
    try:
        if sub.status == "active" and role not in member.roles:
            await member.add_roles(role, reason="CART3R: verified active subscription")
            logger.info("Added role %s to %s", role.name, member.id)
        elif sub.status != "active" and role in member.roles:
            await member.remove_roles(role, reason="CART3R: subscription inactive")
            logger.info("Removed role %s from %s", role.name, member.id)
    except discord.Forbidden:
        logger.warning("Role sync blocked — put the bot role ABOVE subscriber roles and grant Manage Roles")


async def role_sync_loop() -> None:
    await bot.wait_until_ready()
    while not bot.is_closed():
        try:
            await _sync_roles_once()
        except Exception:
            logger.exception("Role sync iteration failed")
        await asyncio.sleep(45)


async def _sync_roles_once() -> None:
    guild_id = settings.discord_guild_id
    if not guild_id or not guild_id.isdigit():
        return
    guild = bot.get_guild(int(guild_id))
    if not guild:
        return

    db = SessionLocal()
    try:
        subscribers = db.scalars(select(Subscriber).where(Subscriber.discord_user_id.isnot(None))).all()
    finally:
        db.close()
    # Active rows last, so a member with one canceled and one active sub of the same plan keeps the role.
    for sub in sorted(subscribers, key=lambda s: s.status == "active"):
        member = guild.get_member(int(sub.discord_user_id))
        if not member:
            try:
                member = await guild.fetch_member(int(sub.discord_user_id))
            except discord.HTTPException:
                continue
        await _apply_role(guild, member, sub)


def main() -> None:
    token = settings.discord_bot_token or os.getenv("DISCORD_BOT_TOKEN")
    if not token:
        raise SystemExit("Set DISCORD_BOT_TOKEN in .env")
    logging.basicConfig(level=logging.INFO)
    bot.run(token, log_handler=None)


if __name__ == "__main__":
    main()
