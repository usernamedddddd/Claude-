"""AI draft generation — NEVER sends messages. Human approval required."""
from __future__ import annotations

import logging
import os

from app.config import get_settings

logger = logging.getLogger("cart3r.ai")
settings = get_settings()

SYSTEM_INSTRUCTIONS = """You are a drafting assistant for a creator membership business.
Rules you MUST follow:
- Draft concise, truthful, professional customer-support or sales replies.
- Never impersonate the customer or any third party.
- Never pressure, use dark patterns, or hide recurring billing / cancellation terms.
- Always mention that subscriptions renew until canceled when relevant.
- Output ONLY the draft message text for a human to review and send manually.
- Do not claim the message was sent or that you will send it.
"""


def draft_reply(
    customer_message: str,
    offer_context: str = "",
    *,
    channel: str = "general",
    subscriber_context: str = "",
) -> str:
    """Generate a draft. Returns plain text. Never sends anything."""
    if not settings.openai_api_key and not os.getenv("OPENAI_API_KEY"):
        fallback = (
            "AI drafting is not configured. Add OPENAI_API_KEY to enable.\n\n"
            "Suggested response:\n"
            f"Thanks for reaching out! {offer_context or 'We offer membership plans with clear monthly pricing and easy cancellation.'}\n"
            f"Reply here or contact {settings.support_contact} if you have questions."
        )
        return fallback

    try:
        from openai import OpenAI

        client = OpenAI(api_key=settings.openai_api_key or os.getenv("OPENAI_API_KEY"))
        user_input = (
            f"Channel: {channel}\n"
            f"Customer message: {customer_message}\n"
            f"Offer / plan context: {offer_context}\n"
            f"Subscriber context: {subscriber_context or 'none'}\n"
        )
        # Prefer Responses API; fall back to chat completions if needed
        try:
            result = client.responses.create(
                model=settings.openai_model,
                instructions=SYSTEM_INSTRUCTIONS,
                input=user_input,
            )
            text = (result.output_text or "").strip()
            if text:
                return text
        except Exception as e:
            logger.warning("Responses API failed, trying chat completions: %s", e)

        chat = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": SYSTEM_INSTRUCTIONS},
                {"role": "user", "content": user_input},
            ],
            temperature=0.5,
            max_tokens=600,
        )
        return (chat.choices[0].message.content or "").strip()
    except Exception as e:
        logger.exception("AI draft failed")
        return (
            f"AI draft failed ({e}).\n\n"
            "Manual draft suggestion:\n"
            f"Thanks for your message. {offer_context or 'Here are our membership options with transparent monthly pricing.'}\n"
            "Let me know how I can help — subscriptions renew until you cancel."
        )
