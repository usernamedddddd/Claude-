"""FastAPI backend for the dashboard."""
from __future__ import annotations

import secrets
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Body, FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

from .agents.base import Context
from .agents.creative import ArtDirector
from .agents.publishing import Accounts, AnalyticsManager, NotConnected
from .agents.research import ContentStrategist, TrendResearcher
from .config import Settings
from .integrations.tiktok import TikTokError
from .models import FORMAT_LABELS, FORMATS, CharacterSpec
from .pipeline import AGENTS, STAGE_NAMES, Orchestrator

WEB = Path(__file__).parent / "web"
EDITABLE_SETTINGS = {"mode", "paused", "daily_volume", "niches", "slots", "timezone", "voice", "publish", "qa", "trend_sources"}


def create_app(settings: Settings | None = None, start_worker: bool = True, transport=None) -> FastAPI:
    settings = settings or Settings.from_env()
    ctx = Context.create(settings, transport=transport)
    orch = Orchestrator(ctx)
    orch.default_account()
    db = ctx.db

    @asynccontextmanager
    async def lifespan(_app):
        if start_worker:
            orch.start()
        yield
        orch.stop()

    app = FastAPI(title="TikTok AI Studio", lifespan=lifespan)
    app.state.ctx, app.state.orch = ctx, orch

    @app.middleware("http")
    async def auth(request: Request, call_next):
        tok = settings.admin_token
        path = request.url.path
        if tok and path.startswith(("/api", "/media")) and path != "/api/tiktok/callback" and path != "/api/auth/check":
            given = request.headers.get("authorization", "").removeprefix("Bearer ").strip() or request.query_params.get("token", "")
            if not secrets.compare_digest(given, tok):
                return JSONResponse({"detail": "Unauthorized"}, status_code=401)
        return await call_next(request)

    def project_or_404(pid: int) -> dict:
        p = db.get("projects", pid)
        if not p:
            raise HTTPException(404, "Project not found")
        return p

    def media_url(path: str | None) -> str | None:
        if not path:
            return None
        try:
            rel = Path(path).resolve().relative_to(settings.media_dir)
        except ValueError:
            return None
        return f"/media/{rel.as_posix()}?v={int(Path(path).stat().st_mtime) if Path(path).exists() else 0}"

    def present(p: dict) -> dict:
        p = dict(p)
        p["video_url"] = media_url(p.get("video_path"))
        p["thumb_url"] = media_url(p.get("thumb_path"))
        p["srt_url"] = media_url(p.get("srt_path"))
        for k in ("video_path", "thumb_path", "srt_path"):
            p.pop(k, None)
        if p.get("storyboard"):
            for b in p["storyboard"].get("scenes", []):
                b["thumb_url"] = media_url(b.get("thumb"))
        return p

    # ---- auth / meta --------------------------------------------------------
    @app.get("/api/auth/check")
    def auth_check(request: Request):
        tok = settings.admin_token
        given = request.headers.get("authorization", "").removeprefix("Bearer ").strip()
        return {"required": bool(tok), "ok": (not tok) or secrets.compare_digest(given, tok)}

    @app.get("/api/meta")
    def meta():
        return {"formats": [{"id": f, "label": FORMAT_LABELS[f]} for f in FORMATS], "stages": STAGE_NAMES,
                "environments": ["space", "city", "nature", "lab", "room", "ocean", "abstract", "desert", "history"],
                "layouts": ["character", "title", "list_item", "fact_card", "quote", "dialogue", "outro"],
                "expressions": ["neutral", "happy", "excited", "surprised", "thinking", "sad", "angry", "smug"],
                "actions": ["idle", "talk", "wave", "point", "shrug", "celebrate", "facepalm"],
                "cameras": ["static", "zoom_in", "zoom_out", "pan_left", "pan_right", "push_in", "tilt_up", "shake"],
                "effects": ["none", "sparkles", "confetti", "stars", "dust", "rain", "bubbles", "embers"],
                "transitions": ["cut", "whip", "zoom", "slide_up", "flash", "fade"]}

    # ---- overview -----------------------------------------------------------
    @app.get("/api/overview")
    def overview():
        counts = {r["status"]: r["n"] for r in db.query("SELECT status, COUNT(*) n FROM projects GROUP BY status")}
        pubs = {r["status"]: r["n"] for r in db.query("SELECT status, COUNT(*) n FROM publications GROUP BY status")}
        day = time.time() - 86400
        cost = db.one("SELECT COALESCE(SUM(cost_usd),0) c FROM usage WHERE ts > ?", (time.time() - 30 * 86400,))["c"]
        cost_by = db.query("SELECT provider, kind, ROUND(SUM(cost_usd),4) cost, SUM(units) units, COUNT(*) calls FROM usage "
                           "WHERE ts > ? GROUP BY provider, kind ORDER BY cost DESC", (time.time() - 30 * 86400,))
        active = db.query("SELECT id, title, stage, progress, status FROM projects WHERE status IN ('producing','queued') ORDER BY updated_at DESC LIMIT 6")
        upcoming = db.query("SELECT pu.id, pu.scheduled_for, pu.status, pr.title, pr.id project_id, pr.thumb_path FROM publications pu "
                            "JOIN projects pr ON pr.id=pu.project_id WHERE pu.status IN ('scheduled','uploading','processing') "
                            "ORDER BY pu.scheduled_for LIMIT 6")
        for u in upcoming:
            u["thumb_url"] = media_url(u.pop("thumb_path"))
        stats = db.one("SELECT * FROM account_stats ORDER BY captured_at DESC LIMIT 1")
        return {
            "automation": {"paused": ctx.ops("paused"), "mode": ctx.ops("mode"), "daily_volume": ctx.ops("daily_volume"),
                           "current_job": orch.current_job},
            "projects": counts, "publications": pubs, "active": active, "upcoming": upcoming,
            "awaiting_approval": counts.get("awaiting_approval", 0),
            "produced_24h": db.one("SELECT COUNT(*) n FROM projects WHERE video_path IS NOT NULL AND updated_at > ?", (day,))["n"],
            "cost_30d": round(cost, 4), "cost_breakdown": cost_by, "account_stats": stats,
            "events": db.query("SELECT * FROM events ORDER BY id DESC LIMIT 25"),
            "integrations": integrations(),
        }

    # ---- settings & automation ---------------------------------------------
    @app.get("/api/settings")
    def get_settings():
        return {k: v for k, v in db.all_settings().items() if k in EDITABLE_SETTINGS | {"learned_weights"}}

    @app.put("/api/settings")
    def put_settings(body: dict = Body(...)):
        for k, v in body.items():
            if k not in EDITABLE_SETTINGS:
                raise HTTPException(400, f"Unknown setting {k}")
            if k == "mode" and v not in ("approval", "autonomous"):
                raise HTTPException(400, "mode must be approval or autonomous")
            if k == "daily_volume" and not (0 <= int(v) <= 20):
                raise HTTPException(400, "daily_volume must be 0-20")
            if k == "slots":
                for s in v:
                    h, m = map(int, s["time"].split(":"))
                    assert 0 <= h < 24 and 0 <= m < 60
                    if s.get("format") not in FORMATS:
                        raise HTTPException(400, f"Unknown format {s.get('format')}")
            db.set_setting(k, v)
        db.log("settings", f"Updated: {', '.join(body)}")
        return get_settings()

    @app.post("/api/automation/{action}")
    def automation(action: str):
        if action not in ("pause", "resume"):
            raise HTTPException(404)
        db.set_setting("paused", action == "pause")
        if action == "resume":
            db.set_setting("last_plan_at", 0)
        db.log("automation", f"Automation {'paused' if action == 'pause' else 'resumed'}")
        return {"paused": action == "pause"}

    @app.post("/api/plan")
    def plan_now():
        return {"created": orch.plan()}

    # ---- trends & concepts --------------------------------------------------
    @app.get("/api/trends")
    def trends():
        return db.query("SELECT * FROM trends ORDER BY fetched_at DESC, score DESC LIMIT 150")

    @app.post("/api/trends/refresh")
    def refresh_trends():
        return TrendResearcher(ctx).run(force=True)

    @app.post("/api/trends/manual")
    def manual_trend(body: dict = Body(...)):
        title = (body.get("title") or "").strip()
        if not title:
            raise HTTPException(400, "title required")
        db.execute("INSERT OR REPLACE INTO trends(source,title,url,score,niche,fetched_at) VALUES('manual',?,?,?,?,?)",
                   (title, body.get("url", ""), float(body.get("score", 70)), body.get("niche", ""), time.time()))
        return {"ok": True}

    @app.get("/api/concepts")
    def concepts(status: str = "proposed"):
        return db.query("SELECT * FROM concepts WHERE status=? ORDER BY score DESC, id DESC LIMIT 100", (status,))

    @app.post("/api/concepts/generate")
    def gen_concepts(body: dict = Body(default={})):
        return ContentStrategist(ctx).run(account_id=body.get("account_id") or orch.default_account(),
                                          count=int(body.get("count", 6)), formats=body.get("formats"))

    @app.post("/api/concepts/{cid}/produce")
    def produce_concept(cid: int, body: dict = Body(default={})):
        if not db.get("concepts", cid):
            raise HTTPException(404)
        return {"project_id": orch.create_project(cid, slot_at=body.get("slot_at"))}

    @app.post("/api/concepts/{cid}/reject")
    def reject_concept(cid: int):
        db.update("concepts", cid, status="rejected")
        return {"ok": True}

    @app.post("/api/projects")
    def custom_project(body: dict = Body(...)):
        fmt = body.get("format", "facts")
        if fmt not in FORMATS or not body.get("title"):
            raise HTTPException(400, "title and a valid format are required")
        cid = db.insert("concepts", account_id=body.get("account_id") or orch.default_account(), title=body["title"],
                        format=fmt, niche=body.get("niche", ""), hook=body.get("hook", ""), angle=body.get("angle", ""),
                        score=0, status="proposed", created_at=time.time())
        return {"project_id": orch.create_project(cid, slot_at=body.get("slot_at"))}

    # ---- projects -----------------------------------------------------------
    @app.get("/api/projects")
    def projects(status: str | None = None, limit: int = 60):
        if status:
            rows = db.query(f"SELECT * FROM projects WHERE status IN ({','.join('?' * len(status.split(',')))}) "
                            "ORDER BY updated_at DESC LIMIT ?", (*status.split(","), limit))
        else:
            rows = db.query("SELECT * FROM projects ORDER BY updated_at DESC LIMIT ?", (limit,))
        out = []
        for p in rows:
            p = present(p)
            for k in ("timeline", "assets"):
                p.pop(k, None)
            out.append(p)
        return out

    @app.get("/api/projects/{pid}")
    def project(pid: int):
        p = present(project_or_404(pid))
        p["stories"] = stories_for(pid)
        p["publications"] = db.query("SELECT * FROM publications WHERE project_id=? ORDER BY id DESC", (pid,))
        p["runs"] = db.query("SELECT id, agent, status, summary, error, started_at, finished_at FROM agent_runs "
                             "WHERE project_id=? ORDER BY id", (pid,))
        return p

    @app.put("/api/projects/{pid}/script")
    def edit_script(pid: int, body: dict = Body(...)):
        project_or_404(pid)
        try:
            orch.update_script(pid, body)
        except Exception as e:
            raise HTTPException(400, f"Invalid script: {e}")
        return {"ok": True}

    @app.post("/api/projects/{pid}/approve")
    def approve(pid: int, body: dict = Body(default={})):
        project_or_404(pid)
        try:
            pub = orch.approve(pid, privacy_level=body.get("privacy_level", ""), when=body.get("when"))
        except (ValueError, NotConnected, TikTokError) as e:
            raise HTTPException(400, str(e))
        return {"publication_id": pub}

    @app.post("/api/projects/{pid}/reject")
    def reject(pid: int, body: dict = Body(default={})):
        project_or_404(pid)
        orch.reject(pid, body.get("reason", ""))
        return {"ok": True}

    @app.post("/api/projects/{pid}/rerun")
    def rerun(pid: int, body: dict = Body(default={})):
        p = project_or_404(pid)
        stage = body.get("from_stage") or (p["stage"] if p["stage"] != "done" else "edit")
        if stage not in STAGE_NAMES:
            raise HTTPException(400, "unknown stage")
        db.update("projects", pid, stage=stage, status="queued", error=None)
        return {"job_id": orch.enqueue("produce", pid)}

    # ---- stories ------------------------------------------------------------
    def stories_for(pid: int):
        rows = db.query("SELECT * FROM stories WHERE project_id=? ORDER BY id", (pid,))
        for r in rows:
            r["url"] = media_url(r.pop("media_path"))
        return rows

    @app.get("/api/stories")
    def stories():
        rows = db.query("SELECT s.*, p.title, p.slot_at FROM stories s JOIN projects p ON p.id=s.project_id "
                        "ORDER BY s.id DESC LIMIT 120")
        for r in rows:
            r["url"] = media_url(r.pop("media_path"))
        return rows

    @app.post("/api/stories/{sid}/status")
    def story_status(sid: int, body: dict = Body(...)):
        if body.get("status") not in ("ready", "posted", "skipped"):
            raise HTTPException(400)
        db.update("stories", sid, status=body["status"])
        return {"ok": True}

    # ---- calendar & publishing ---------------------------------------------
    @app.get("/api/calendar")
    def calendar(start: float | None = None, days: int = 7):
        start = start or time.time() - 86400
        end = start + days * 86400
        items = db.query("SELECT id, title, format, status, stage, progress, slot_at, thumb_path FROM projects "
                         "WHERE slot_at BETWEEN ? AND ? ORDER BY slot_at", (start, end))
        for i in items:
            i["thumb_url"] = media_url(i.pop("thumb_path"))
        pubs = db.query("SELECT pu.*, pr.title FROM publications pu JOIN projects pr ON pr.id=pu.project_id "
                        "WHERE scheduled_for BETWEEN ? AND ?", (start, end))
        slots = sorted(ctx.ops("slots", []), key=lambda s: s["time"])[: int(ctx.ops("daily_volume", 3))]
        return {"projects": items, "publications": pubs, "slots": slots, "timezone": ctx.ops("timezone")}

    @app.get("/api/publications")
    def publications():
        rows = db.query("SELECT pu.*, pr.title, pr.thumb_path FROM publications pu JOIN projects pr ON pr.id=pu.project_id "
                        "ORDER BY pu.scheduled_for DESC LIMIT 100")
        for r in rows:
            r["thumb_url"] = media_url(r.pop("thumb_path"))
        return rows

    @app.post("/api/publications/{pub_id}/cancel")
    def cancel_pub(pub_id: int):
        pub = db.get("publications", pub_id)
        if not pub or pub["status"] != "scheduled":
            raise HTTPException(400, "Only scheduled publications can be cancelled")
        db.update("publications", pub_id, status="cancelled")
        db.execute("UPDATE jobs SET status='cancelled' WHERE kind='publish' AND status='pending' AND json_extract(payload,'$.publication_id')=?", (pub_id,))
        db.update("projects", pub["project_id"], status="awaiting_approval")
        # free the duplicate-prevention slot so the video can be re-scheduled
        db.update("publications", pub_id, content_hash=f"cancelled-{pub_id}-{pub['content_hash']}")
        return {"ok": True}

    @app.post("/api/publications/{pub_id}/reschedule")
    def reschedule(pub_id: int, body: dict = Body(...)):
        pub = db.get("publications", pub_id)
        if not pub or pub["status"] != "scheduled":
            raise HTTPException(400, "Only scheduled publications can be moved")
        when = float(body["when"])
        db.update("publications", pub_id, scheduled_for=when)
        db.execute("UPDATE jobs SET run_after=? WHERE kind='publish' AND status='pending' AND json_extract(payload,'$.publication_id')=?",
                   (when, pub_id))
        return {"ok": True}

    @app.post("/api/publications/{pub_id}/retry")
    def retry_pub(pub_id: int):
        pub = db.get("publications", pub_id)
        if not pub or pub["status"] not in ("failed", "unknown"):
            raise HTTPException(400, "Only failed publications can be retried")
        if pub.get("publish_id") and pub["status"] == "unknown":
            db.update("publications", pub_id, status="processing")
            orch.enqueue("publish_status", pub["project_id"], {"publication_id": pub_id, "polls": 0})
        else:
            db.update("publications", pub_id, status="scheduled", publish_id=None, error=None)
            orch.enqueue("publish", pub["project_id"], {"publication_id": pub_id}, max_attempts=4)
        return {"ok": True}

    # ---- analytics ----------------------------------------------------------
    @app.get("/api/analytics")
    def analytics():
        am = AnalyticsManager(ctx)
        rows = am.latest_metrics()
        for r in rows:
            r["engagement_rate"] = round(100 * ((r["likes"] or 0) + (r["comments"] or 0) + (r["shares"] or 0) + (r["saves"] or 0))
                                         / max(1, r["views"] or 0), 2)
            r.pop("raw", None)
        tot = {k: sum((r.get(k) or 0) for r in rows) for k in ("views", "likes", "comments", "shares", "saves")}
        return {"videos": rows, "totals": tot,
                "followers": db.query("SELECT captured_at, followers, likes, videos FROM account_stats ORDER BY captured_at"),
                "learned": ctx.ops("learned_weights", {}),
                "availability": {"views/likes/comments/shares": "TikTok Display API (video.list scope)",
                                 "followers": "TikTok Display API (user.info.stats scope)",
                                 "saves, avg watch time, completion rate": "Not exposed by TikTok's public APIs — import from TikTok Studio via the form below"}}

    @app.post("/api/analytics/sync")
    def analytics_sync():
        return {"job_id": orch.enqueue("analytics")}

    @app.post("/api/analytics/manual")
    def analytics_manual(body: dict = Body(...)):
        pub = db.get("publications", int(body["publication_id"]))
        if not pub:
            raise HTTPException(404)
        num = lambda k, f=int: f(body[k]) if body.get(k) not in (None, "") else None  # noqa: E731
        db.insert("metrics", publication_id=pub["id"], video_id=pub.get("post_id") or f"manual-{pub['id']}", captured_at=time.time(),
                  views=num("views"), likes=num("likes"), comments=num("comments"), shares=num("shares"), saves=num("saves"),
                  avg_watch_s=num("avg_watch_s", float), completion_rate=num("completion_rate", float), raw={"source": "manual"})
        AnalyticsManager(ctx).learn()
        return {"ok": True}

    # ---- agents / jobs / events ---------------------------------------------
    @app.get("/api/agents")
    def agents():
        out = []
        for cls in AGENTS:
            last = db.one("SELECT * FROM agent_runs WHERE agent=? ORDER BY id DESC LIMIT 1", (cls.name,))
            st = db.one("SELECT COUNT(*) n, SUM(status='ok') ok, SUM(status='error') err, "
                        "AVG(CASE WHEN finished_at IS NOT NULL THEN finished_at-started_at END) avg_s FROM agent_runs WHERE agent=?", (cls.name,))
            out.append({"name": cls.name, "title": cls.title, "description": cls.description, "last": last, "stats": st,
                        "running": bool(last and last["status"] == "running")})
        return out

    @app.get("/api/agents/runs")
    def runs(limit: int = 80):
        return db.query("SELECT id, agent, project_id, status, summary, error, started_at, finished_at FROM agent_runs "
                        "ORDER BY id DESC LIMIT ?", (limit,))

    @app.get("/api/jobs")
    def jobs():
        return db.query("SELECT * FROM jobs ORDER BY id DESC LIMIT 80")

    @app.get("/api/events")
    def events(limit: int = 100):
        return db.query("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))

    # ---- accounts, brand & characters ---------------------------------------
    @app.get("/api/accounts")
    def accounts():
        rows = db.query("SELECT id, name, handle, niches, brand, open_id, scopes, expires_at, refresh_expires_at, creator_info, "
                        "access_token_enc IS NOT NULL connected FROM accounts ORDER BY id")
        for r in rows:
            r["characters"] = db.query("SELECT id, name, spec FROM characters WHERE account_id=? ORDER BY id", (r["id"],))
        return rows

    @app.post("/api/accounts")
    def add_account(body: dict = Body(...)):
        if not body.get("name"):
            raise HTTPException(400, "name required")
        aid = db.insert("accounts", name=body["name"], handle=body.get("handle", ""), niches=body.get("niches", []),
                        created_at=time.time())
        ArtDirector(ctx).ensure_identity(aid)
        return {"id": aid}

    @app.put("/api/accounts/{aid}")
    def edit_account(aid: int, body: dict = Body(...)):
        a = db.get("accounts", aid)
        if not a:
            raise HTTPException(404)
        upd = {k: body[k] for k in ("name", "handle", "niches", "brand") if k in body}
        db.update("accounts", aid, **upd)
        return {"ok": True}

    @app.post("/api/accounts/{aid}/identity")
    def identity(aid: int):
        brand, chars = ArtDirector(ctx).ensure_identity(aid)
        return {"brand": brand.model_dump(), "characters": [c.model_dump() for c in chars]}

    @app.put("/api/characters/{cid}")
    def edit_character(cid: int, body: dict = Body(...)):
        row = db.get("characters", cid)
        if not row:
            raise HTTPException(404)
        try:
            spec = CharacterSpec(**{**row["spec"], **body})
        except Exception as e:
            raise HTTPException(400, str(e))
        db.update("characters", cid, spec=spec.model_dump(), name=spec.name)
        return spec.model_dump()

    @app.get("/api/characters/{cid}/preview.png")
    def char_preview(cid: int, expression: str = "happy", action: str = "wave", mouth: int = 0):
        from io import BytesIO

        from .render import characters as chm
        row = db.get("characters", cid)
        if not row:
            raise HTTPException(404)
        img = chm.sprite(CharacterSpec(**row["spec"]), expression, mouth, False, chm.ARM_POSES.get(action, chm.ARM_POSES["idle"]), 0, 0.5)
        buf = BytesIO()
        img.save(buf, "PNG")
        return Response(buf.getvalue(), media_type="image/png", headers={"Cache-Control": "no-store"})

    # ---- integrations & TikTok OAuth ----------------------------------------
    def integrations():
        acct_rows = db.query("SELECT id, name, access_token_enc IS NOT NULL connected, expires_at FROM accounts")
        return {
            "claude": {"configured": settings.llm_enabled, "model": settings.llm_model, "env": "ANTHROPIC_API_KEY",
                       "fallback": "Offline template writer"},
            "tiktok": {"configured": settings.tiktok_configured, "env": "TIKTOK_CLIENT_KEY, TIKTOK_CLIENT_SECRET, TIKTOK_REDIRECT_URI",
                       "redirect_uri": settings.tiktok_redirect_uri, "secret_key_set": bool(settings.secret_key),
                       "accounts": acct_rows},
            "elevenlabs": {"configured": bool(settings.elevenlabs_api_key), "env": "ELEVENLABS_API_KEY (+ ELEVENLABS_VOICE_ID)"},
            "openai": {"configured": bool(settings.openai_api_key), "env": "OPENAI_API_KEY",
                       "images_enabled": settings.image_provider == "openai"},
            "espeak": {"configured": _has_espeak(), "env": "apt install espeak-ng"},
            "ffmpeg": {"configured": _has("ffmpeg")},
            "admin_token": {"configured": bool(settings.admin_token), "env": "STUDIO_ADMIN_TOKEN"},
        }

    app.get("/api/integrations")(integrations)

    @app.get("/api/tiktok/connect")
    def tiktok_connect(account_id: int = 0):
        if not settings.tiktok_configured:
            raise HTTPException(400, "Set TIKTOK_CLIENT_KEY and TIKTOK_CLIENT_SECRET first (see Integrations).")
        if not settings.secret_key:
            raise HTTPException(400, "Set STUDIO_SECRET_KEY first so tokens can be stored encrypted.")
        state = secrets.token_urlsafe(24)
        db.insert("oauth_states", state=state, account_id=account_id or orch.default_account(), created_at=time.time())
        return {"url": Accounts(ctx).client.authorize_url(state)}

    @app.get("/api/tiktok/callback")
    def tiktok_callback(code: str = "", state: str = "", error: str = "", error_description: str = ""):
        if error:
            db.log("tiktok", f"OAuth error: {error} {error_description}", "error")
            return RedirectResponse(f"/#integrations?error={error}")
        row = db.one("SELECT * FROM oauth_states WHERE state=?", (state,))
        if not row or time.time() - row["created_at"] > 900:
            raise HTTPException(400, "Invalid or expired OAuth state")
        db.execute("DELETE FROM oauth_states WHERE state=?", (state,))
        acc = Accounts(ctx)
        try:
            resp = acc.client.exchange_code(code)
            acc.store_tokens(row["account_id"], resp)
            try:
                acc.creator_info(row["account_id"])
            except TikTokError as e:
                db.log("tiktok", f"creator_info failed (video.publish scope approved?): {e}", "warning")
        except TikTokError as e:
            db.log("tiktok", f"Token exchange failed: {e}", "error")
            return RedirectResponse(f"/#integrations?error={e.code}")
        db.log("tiktok", f"Account {row['account_id']} connected to TikTok")
        return RedirectResponse("/#integrations?connected=1")

    @app.get("/api/tiktok/{aid}/creator_info")
    def creator_info(aid: int):
        try:
            return Accounts(ctx).creator_info(aid)
        except (NotConnected, TikTokError) as e:
            raise HTTPException(400, str(e))

    @app.post("/api/tiktok/{aid}/disconnect")
    def disconnect(aid: int):
        acc = Accounts(ctx)
        try:
            acc.client.revoke(acc.token(aid))
        except Exception as e:  # noqa: BLE001 - still forget local tokens
            db.log("tiktok", f"Revoke failed (tokens removed locally anyway): {e}", "warning")
        db.update("accounts", aid, access_token_enc=None, refresh_token_enc=None, expires_at=None, open_id=None)
        return {"ok": True}

    # ---- media & static -----------------------------------------------------
    @app.get("/media/{path:path}")
    def media(path: str):
        full = (settings.media_dir / path).resolve()
        if settings.media_dir.resolve() not in full.parents or not full.is_file():
            raise HTTPException(404)
        return FileResponse(full)

    @app.get("/")
    def index():
        return FileResponse(WEB / "index.html")

    app.mount("/static", StaticFiles(directory=WEB), name="static")
    return app


def _has(exe: str) -> bool:
    import shutil
    return shutil.which(exe) is not None


def _has_espeak() -> bool:
    return _has("espeak-ng") or _has("espeak")
