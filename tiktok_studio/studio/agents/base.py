"""Agent base class + shared context.

Agents communicate only through structured data persisted in the DB (projects,
concepts, trends…). Every invocation is recorded in ``agent_runs`` so the
dashboard can show what each agent did, when, and why it failed.
"""
from __future__ import annotations

import json
import time
import traceback
from dataclasses import dataclass, field
from typing import Any

import httpx

from ..config import Settings
from ..db import DB
from ..llm import LLM, make_llm

USER_AGENT = "TikTokStudio/0.1 (+self-hosted content research bot)"


@dataclass
class Context:
    settings: Settings
    db: DB
    llm: LLM | None = None
    transport: httpx.BaseTransport | None = None  # injectable for tests
    cache: dict = field(default_factory=dict)

    @classmethod
    def create(cls, settings: Settings, db: DB | None = None, transport=None) -> "Context":
        db = db or DB(settings.db_path)
        return cls(settings=settings, db=db, llm=make_llm(settings, db), transport=transport)

    def http(self, timeout: float = 20.0) -> httpx.Client:
        return httpx.Client(timeout=timeout, transport=self.transport, headers={"User-Agent": USER_AGENT},
                            follow_redirects=True)

    def ops(self, key: str, default: Any = None) -> Any:
        return self.db.get_setting(key, default)


class Agent:
    name = "agent"
    title = "Agent"
    compute_bound = False  # True for local rendering stages → tracked as compute cost
    description = ""

    def __init__(self, ctx: Context):
        self.ctx = ctx
        self.db = ctx.db

    def log(self, msg: str, level: str = "info", project_id: int | None = None):
        self.db.log(self.name, msg, level, project_id)

    def run(self, project_id: int | None = None, **kwargs) -> Any:
        run_id = self.db.insert("agent_runs", agent=self.name, project_id=project_id, status="running",
                                input=json.dumps(kwargs, default=str)[:4000], started_at=time.time())
        try:
            t0 = time.time()
            result = self.execute(project_id=project_id, **kwargs)
            secs = time.time() - t0
            if project_id and self.compute_bound:
                rate = self.ctx.settings.compute_usd_per_hour
                self.db.record_usage("compute", self.name, units=round(secs, 2), cost_usd=secs / 3600 * rate,
                                     detail="seconds", project_id=project_id)
            summary = self.summarize(result)
            self.db.update("agent_runs", run_id, status="ok", summary=summary, finished_at=time.time(),
                           output=json.dumps(result, default=str)[:8000] if result is not None else "{}")
            return result
        except Exception as e:
            self.db.update("agent_runs", run_id, status="error", error=f"{e}\n{traceback.format_exc()[-1500:]}",
                           finished_at=time.time())
            self.log(f"{type(e).__name__}: {e}", "error", project_id)
            raise

    def execute(self, project_id: int | None = None, **kwargs) -> Any:  # pragma: no cover - abstract
        raise NotImplementedError

    def summarize(self, result: Any) -> str:
        if isinstance(result, list):
            return f"{len(result)} items"
        if isinstance(result, dict):
            return ", ".join(f"{k}={v}" for k, v in list(result.items())[:4] if not isinstance(v, (dict, list)))[:300]
        return str(result)[:300]


def project_dir(ctx: Context, project_id: int):
    d = ctx.settings.media_dir / f"project_{project_id}"
    d.mkdir(parents=True, exist_ok=True)
    return d
