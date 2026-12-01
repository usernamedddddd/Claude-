"""Claude client wrapper used by the creative agents.

Every call returns a validated Pydantic object (structured outputs), records token
usage + cost, and handles refusals explicitly. When ``ANTHROPIC_API_KEY`` is unset
the agents fall back to the deterministic offline writer in ``studio.agents.offline``.
"""
from __future__ import annotations

from typing import TypeVar

from pydantic import BaseModel

from .db import DB

T = TypeVar("T", bound=BaseModel)

# USD per 1M tokens (input, output). Used for the cost dashboard only.
PRICES = {
    "claude-opus-5-5": (4.0, 20.0),
    "claude-sonnet-5-5": (2.0, 10.0),
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-fable-5-2": (8.0, 40.0),
}


class LLMError(RuntimeError):
    pass


class LLM:
    def __init__(self, api_key: str, model: str, db: DB, fast_model: str = "claude-haiku-5-5"):
        import anthropic  # optional dependency: pip install 'tiktok-studio[llm]'

        self._anthropic = anthropic
        self.client = anthropic.Anthropic(api_key=api_key, max_retries=3)
        self.model, self.fast_model = model, fast_model
        self.db = db

    def structured(self, system: str, prompt: str, schema: type[T], effort: str = "medium", max_tokens: int = 16000,
                   fast: bool = False, project_id: int | None = None) -> T:
        """``fast=True`` routes simple tasks (ideation, moderation) to the cheaper model."""
        a = self._anthropic
        model = self.fast_model if fast else self.model
        try:
            resp = self.client.messages.parse(
                model=model,
                max_tokens=max_tokens,
                system=system,
                output_config={"effort": effort},
                messages=[{"role": "user", "content": prompt}],
                output_format=schema,
            )
        except a.RateLimitError as e:
            raise LLMError(f"Claude rate limited: {e}") from e
        except a.APIStatusError as e:
            raise LLMError(f"Claude API error {e.status_code}: {e.message}") from e
        except a.APIConnectionError as e:
            raise LLMError(f"Claude connection error: {e}") from e

        u = resp.usage
        pin, pout = PRICES.get(model, (4.0, 20.0))
        cache_read = getattr(u, "cache_read_input_tokens", 0) or 0
        cost = (u.input_tokens * pin + cache_read * pin * 0.1 + u.output_tokens * pout) / 1_000_000
        self.db.record_usage("anthropic", "llm", units=u.input_tokens + u.output_tokens, cost_usd=cost,
                             detail=f"{model} {schema.__name__}", project_id=project_id,
                             tokens_in=u.input_tokens + cache_read, tokens_out=u.output_tokens)
        if resp.stop_reason == "refusal":
            cat = getattr(resp.stop_details, "category", None) if resp.stop_details else None
            raise LLMError(f"Claude declined this request (category: {cat}). Concept skipped.")
        if resp.stop_reason == "max_tokens":
            raise LLMError("Claude output was cut off (max_tokens).")
        if resp.parsed_output is None:
            raise LLMError("Claude returned no parsable output.")
        return resp.parsed_output


def make_llm(settings, db: DB) -> LLM | None:
    if not settings.anthropic_api_key:
        return None
    try:
        return LLM(settings.anthropic_api_key, settings.llm_model, db, settings.llm_model_fast)
    except ImportError:
        db.log("llm", "anthropic package not installed; pip install 'tiktok-studio[llm]'", "warning")
        return None
