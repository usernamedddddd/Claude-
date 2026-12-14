"""Claude API wrapper. Optional: every caller has a deterministic template fallback,
so the system works (with plainer copy) without an API key."""
from __future__ import annotations

import logging
import sqlite3

from . import config, security

log = logging.getLogger(__name__)


class LLMUnavailable(RuntimeError):
    pass


def generate(conn: sqlite3.Connection, system: str, prompt: str, max_tokens: int = 2000) -> str:
    key = security.get_credential(conn, "ANTHROPIC_API_KEY")
    if not key:
        raise LLMUnavailable("ANTHROPIC_API_KEY not configured")
    try:
        import anthropic
    except ImportError as e:
        raise LLMUnavailable("pip install anthropic") from e
    client = anthropic.Anthropic(api_key=key, max_retries=2, timeout=120)
    try:
        resp = client.beta.messages.create(
            model=config.settings.claude_model,
            max_tokens=max_tokens,
            system=system,
            output_config={"effort": "low"},  # short marketing copy; low effort is plenty
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{"role": "user", "content": prompt}],
        )
    except anthropic.APIConnectionError as e:
        raise LLMUnavailable(f"network error: {e}") from e
    except anthropic.APIStatusError as e:
        raise LLMUnavailable(f"API error {e.status_code}: {e.message}") from e
    if resp.stop_reason == "refusal":
        raise LLMUnavailable("model declined the request")
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    if not text:
        raise LLMUnavailable("empty response")
    return text


def generate_or(conn: sqlite3.Connection, system: str, prompt: str, fallback: str, max_tokens: int = 2000) -> tuple[str, str]:
    """Returns (text, source) where source is 'claude' or 'template'."""
    try:
        return generate(conn, system, prompt, max_tokens), "claude"
    except LLMUnavailable as e:
        log.info("LLM fallback: %s", e)
        return fallback, "template"
