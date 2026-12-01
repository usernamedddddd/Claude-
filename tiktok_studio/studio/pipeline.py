"""Orchestrator: production pipeline, job queue and the automation loop.

TREND RESEARCH → IDEATION → SCRIPT → STORYBOARD → VOICE → ANIMATION → EDIT → QA →
STORIES → (approval) → SCHEDULING → PUBLISHING → ANALYTICS → OPTIMISATION → repeat

* Each project checkpoints its stage, so a crash or restart resumes where it stopped.
* Jobs are claimed atomically, retried with exponential backoff, and stale locks recovered.
* Automation starts paused; approval mode is the default until you trust the pipeline.
"""
from __future__ import annotations

import datetime as dt
import os
import threading
import time
import traceback
from zoneinfo import ZoneInfo

from .agents.base import Context
from .agents.creative import ArtDirector, Scriptwriter
from .agents.production import Animator, VideoEditor, VoiceActor
from .agents.publishing import AnalyticsManager, NotConnected, PublishingManager
from .agents.qa import QualityAssurance
from .agents.research import ContentStrategist, TrendResearcher
from .agents.stories import StoryDesigner
from .integrations.tiktok import TikTokError

STAGES = [
    ("script", Scriptwriter, 0.10),
    ("storyboard", ArtDirector, 0.18),
    ("voice", VoiceActor, 0.32),
    ("visuals", Animator, 0.50),
    ("edit", VideoEditor, 0.90),
    ("qa", QualityAssurance, 0.94),
    ("stories", StoryDesigner, 1.0),
]
STAGE_NAMES = [s[0] for s in STAGES] + ["done"]
AGENTS = [TrendResearcher, ContentStrategist, Scriptwriter, ArtDirector, VoiceActor, Animator, VideoEditor,
          StoryDesigner, QualityAssurance, PublishingManager, AnalyticsManager]
STALE_LOCK_S = 45 * 60


class Orchestrator:
    def __init__(self, ctx: Context):
        self.ctx, self.db = ctx, ctx.db
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.current_job: dict | None = None

    # ---- accounts / projects ------------------------------------------------
    def default_account(self) -> int:
        row = self.db.one("SELECT id FROM accounts ORDER BY id LIMIT 1")
        if row:
            return row["id"]
        name = os.environ.get("STUDIO_CHANNEL_NAME") or "After The Door"
        handle = os.environ.get("STUDIO_CHANNEL_HANDLE") or "@afterthedoor"
        return self.db.insert("accounts", name=name, handle=handle, niches=self.ctx.ops("niches", []),
                              created_at=time.time())

    def create_project(self, concept_id: int, slot_at: float | None = None, enqueue: bool = True) -> int:
        c = self.db.get("concepts", concept_id)
        now = time.time()
        pid = self.db.insert("projects", account_id=c["account_id"], concept_id=concept_id, title=c["title"],
                             format=c["format"], niche=c["niche"], status="queued", stage="script", progress=0,
                             slot_at=slot_at, created_at=now, updated_at=now)
        self.db.update("concepts", concept_id, status="selected")
        if enqueue:
            self.enqueue("produce", pid)
        self.db.log("orchestrator", f"Project #{pid} created from concept '{c['title']}'", project_id=pid)
        return pid

    def enqueue(self, kind: str, project_id: int | None = None, payload: dict | None = None, run_after: float | None = None,
                max_attempts: int = 3) -> int:
        existing = self.db.one("SELECT id FROM jobs WHERE kind=? AND project_id IS ? AND status IN ('pending','running')",
                               (kind, project_id)) if kind == "produce" else None
        if existing:
            return existing["id"]
        now = time.time()
        return self.db.insert("jobs", kind=kind, project_id=project_id, payload=payload or {}, status="pending",
                              run_after=run_after or now, created_at=now, updated_at=now, max_attempts=max_attempts)

    # ---- production ---------------------------------------------------------
    def produce(self, project_id: int) -> dict:
        p = self.db.get("projects", project_id)
        start = STAGE_NAMES.index(p["stage"]) if p["stage"] in STAGE_NAMES else 0
        self.db.update("projects", project_id, status="producing", error=None)
        for name, cls, frac in STAGES[start:]:
            self.db.update("projects", project_id, stage=name)
            cls(self.ctx).run(project_id=project_id)
            nxt = STAGE_NAMES[STAGE_NAMES.index(name) + 1]
            self.db.update("projects", project_id, stage=nxt, progress=frac)
        p = self.db.get("projects", project_id)
        qa = p.get("qa") or {}
        if not qa.get("passed"):
            self.db.update("projects", project_id, status="qa_failed",
                           error="QA failed: " + ", ".join(c["name"] for c in qa.get("checks", []) if not c["ok"] and c["blocking"]))
            return {"status": "qa_failed"}
        self.db.update("projects", project_id, status="awaiting_approval")
        if self.ctx.ops("mode") == "autonomous":
            privacy = (self.ctx.ops("publish", {}) or {}).get("privacy_level")
            method = (self.ctx.ops("publish", {}) or {}).get("method", "direct")
            if method == "inbox" or privacy:
                self.approve(project_id, privacy_level=privacy or "", auto=True)
            else:
                self.db.log("orchestrator", "Autonomous mode needs a default privacy level in Settings; left for approval.",
                            "warning", project_id)
        return {"status": self.db.get("projects", project_id)["status"]}

    def approve(self, project_id: int, privacy_level: str = "", when: float | None = None, auto: bool = False) -> int | None:
        p = self.db.get("projects", project_id)
        if p["status"] not in ("awaiting_approval", "approved"):
            raise ValueError(f"Project is '{p['status']}', not awaiting approval.")
        self.db.update("projects", project_id, status="approved", approved_at=time.time())
        when = when or (p.get("slot_at") if p.get("slot_at") and p["slot_at"] > time.time() else time.time() + 60)
        acct = self.db.get("accounts", p["account_id"])
        if not acct.get("access_token_enc"):
            self.db.log("orchestrator", f"Project #{project_id} approved; connect TikTok to schedule publishing.", "warning", project_id)
            return None
        pub = PublishingManager(self.ctx).schedule(project_id, when, privacy_level)
        self.db.log("orchestrator", f"Project #{project_id} {'auto-' if auto else ''}approved → publication #{pub}", project_id=project_id)
        return pub

    def reject(self, project_id: int, reason: str = "") -> None:
        p = self.db.get("projects", project_id)
        self.db.update("projects", project_id, status="rejected", error=reason or None)
        if p.get("concept_id"):
            self.db.update("concepts", p["concept_id"], status="rejected")
        self.db.execute("UPDATE jobs SET status='cancelled' WHERE project_id=? AND status='pending'", (project_id,))

    def update_script(self, project_id: int, script: dict) -> None:
        from .models import Script
        s = Script(**script)  # validate
        self.db.update("projects", project_id, script=s.model_dump(), title=s.title, caption=s.caption, hashtags=s.hashtags,
                       stage="storyboard", status="queued", progress=0.1, video_path=None, content_hash=None, qa={})
        self.enqueue("produce", project_id)

    # ---- planning -----------------------------------------------------------
    def slot_times(self, day: dt.date) -> list[tuple[float, dict]]:
        tz = ZoneInfo(self.ctx.ops("timezone", "UTC") or "UTC")
        out = []
        for s in self.ctx.ops("slots", []):
            hh, mm = map(int, s["time"].split(":"))
            out.append((dt.datetime.combine(day, dt.time(hh, mm), tz).timestamp(), s))
        return sorted(out, key=lambda x: x[0])

    def plan(self, account_id: int | None = None, now: float | None = None) -> list[int]:
        """Fill every slot in the next 24 hours (daily_volume slots per day) with a new project."""
        now = now or time.time()
        account_id = account_id or self.default_account()
        volume = int(self.ctx.ops("daily_volume", 3))
        tz = ZoneInfo(self.ctx.ops("timezone", "UTC") or "UTC")
        created = []
        for offset in (0, 1):
            day = (dt.datetime.fromtimestamp(now, tz) + dt.timedelta(days=offset)).date()
            slots = self.slot_times(day)[:volume]
            for ts, slot in slots:
                if ts < now + 20 * 60 or ts > now + 24 * 3600:  # rolling 24h window; need time to produce
                    continue
                if self.db.one("SELECT id FROM projects WHERE account_id=? AND slot_at=? AND status != 'rejected'", (account_id, ts)):
                    continue
                cid = self.pick_concept(account_id, slot.get("format"))
                if cid:
                    created.append(self.create_project(cid, slot_at=ts))
        return created

    def pick_concept(self, account_id: int, fmt: str | None) -> int | None:
        q = "SELECT id FROM concepts WHERE account_id=? AND status='proposed' {} ORDER BY score DESC LIMIT 1"
        row = self.db.one(q.format("AND format=?"), (account_id, fmt)) if fmt else None
        row = row or self.db.one(q.format(""), (account_id,))
        if row:
            return row["id"]
        TrendResearcher(self.ctx).run()
        ContentStrategist(self.ctx).run(account_id=account_id, count=6)
        row = (self.db.one(q.format("AND format=?"), (account_id, fmt)) if fmt else None) or self.db.one(q.format(""), (account_id,))
        return row["id"] if row else None

    # ---- job queue ----------------------------------------------------------
    def recover(self) -> int:
        n = self.db.execute("UPDATE jobs SET status='pending', locked_at=NULL WHERE status='running' AND locked_at < ?",
                            (time.time() - STALE_LOCK_S,))
        if n:
            self.db.log("orchestrator", f"Recovered {n} interrupted job(s)", "warning")
        return n

    def claim(self, kinds: tuple[str, ...] | None = None) -> dict | None:
        now = time.time()
        extra = f"AND kind IN ({','.join('?' * len(kinds))})" if kinds else ""
        with self.db.tx() as c:
            row = c.execute(f"SELECT id FROM jobs WHERE status='pending' AND run_after <= ? {extra} ORDER BY run_after LIMIT 1",
                            (now, *(kinds or ()))).fetchone()
            if not row:
                return None
            c.execute("UPDATE jobs SET status='running', locked_at=?, attempts=attempts+1, updated_at=? WHERE id=? AND status='pending'",
                      (now, now, row["id"]))
        return self.db.get("jobs", row["id"])

    def run_job(self, job: dict) -> None:
        self.current_job = job
        try:
            kind, pid, payload = job["kind"], job["project_id"], job.get("payload") or {}
            if kind == "produce":
                self.produce(pid)
            elif kind == "publish":
                PublishingManager(self.ctx).run(project_id=pid, publication_id=payload["publication_id"])
            elif kind == "publish_status":
                PublishingManager(self.ctx).check_status(payload["publication_id"], payload.get("polls", 0))
            elif kind == "research":
                TrendResearcher(self.ctx).run(force=True)
                ContentStrategist(self.ctx).run(account_id=payload.get("account_id") or self.default_account(),
                                                count=payload.get("count", 6))
            elif kind == "analytics":
                AnalyticsManager(self.ctx).run()
            self.db.update("jobs", job["id"], status="done", last_error=None)
        except Exception as e:  # noqa: BLE001
            self._fail(job, e)
        finally:
            self.current_job = None

    def _fail(self, job: dict, e: Exception) -> None:
        retryable = not isinstance(e, (NotConnected, ValueError)) and not (isinstance(e, TikTokError) and not e.retryable)
        msg = f"{type(e).__name__}: {e}"
        if retryable and job["attempts"] < job["max_attempts"]:
            delay = 60 * 2 ** (job["attempts"] - 1)
            self.db.update("jobs", job["id"], status="pending", run_after=time.time() + delay, last_error=msg, locked_at=None)
            self.db.log("orchestrator", f"Job #{job['id']} ({job['kind']}) failed, retry in {delay}s: {msg}", "warning", job["project_id"])
            return
        self.db.update("jobs", job["id"], status="failed", last_error=msg + "\n" + traceback.format_exc()[-1000:])
        self.db.log("orchestrator", f"Job #{job['id']} ({job['kind']}) failed permanently: {msg}", "error", job["project_id"])
        if job["project_id"]:
            if job["kind"] == "produce":
                self.db.update("projects", job["project_id"], status="failed", error=msg)
            elif job["kind"] == "publish":
                pub_id = (job.get("payload") or {}).get("publication_id")
                if pub_id:
                    self.db.update("publications", pub_id, status="failed", error=msg)
                self.db.update("projects", job["project_id"], status="publish_failed", error=msg)

    # ---- loop ---------------------------------------------------------------
    def tick(self) -> None:
        paused = bool(self.ctx.ops("paused", True))
        # status checks for uploads already in flight always continue, even while paused
        kinds = ("publish_status",) if paused else None
        if not paused:
            last = self.db.get_setting("last_plan_at", 0)
            if time.time() - last > 10 * 60:
                self.db.set_setting("last_plan_at", time.time())
                try:
                    self.plan()
                except Exception as e:  # noqa: BLE001
                    self.db.log("orchestrator", f"Planning failed: {e}", "error")
            last_a = self.db.get_setting("last_analytics_at", 0)
            if time.time() - last_a > 6 * 3600 and self.db.one("SELECT id FROM accounts WHERE access_token_enc IS NOT NULL"):
                self.db.set_setting("last_analytics_at", time.time())
                self.enqueue("analytics")
        job = self.claim(kinds)
        if job:
            self.run_job(job)

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self.recover()
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, name="studio-worker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                self.tick()
            except Exception as e:  # noqa: BLE001
                self.db.log("orchestrator", f"Worker error: {e}", "error")
            self._stop.wait(self.ctx.settings.worker_interval_s if not self.current_job else 0.1)
