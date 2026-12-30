"""Agent 9 — Publishing Manager, Agent 10 — Analytics Manager."""
from __future__ import annotations

import sqlite3
import statistics
import time
from collections import defaultdict
from pathlib import Path

from ..integrations.tiktok import TikTokClient, TikTokError, expires_from
from ..secrets import SecretBox
from .base import Agent
from .research import hook_types

STATUS_POLL_S = 30
STATUS_MAX_POLLS = 60


class NotConnected(RuntimeError):
    pass


class Accounts:
    """OAuth token storage (encrypted) + automatic refresh."""

    def __init__(self, ctx):
        self.ctx, self.db = ctx, ctx.db
        s = ctx.settings
        self.client = TikTokClient(s.tiktok_client_key, s.tiktok_client_secret, s.tiktok_redirect_uri, ctx.transport)

    @property
    def box(self) -> SecretBox:
        return SecretBox(self.ctx.settings.secret_key)

    def store_tokens(self, account_id: int, resp: dict) -> None:
        now = time.time()
        exp, rexp = expires_from(resp, now)
        self.db.update("accounts", account_id, open_id=resp.get("open_id"), scopes=resp.get("scope", ""),
                       access_token_enc=self.box.encrypt(resp["access_token"]),
                       refresh_token_enc=self.box.encrypt(resp.get("refresh_token")), expires_at=exp, refresh_expires_at=rexp)

    def token(self, account_id: int) -> str:
        if not self.ctx.settings.tiktok_configured:
            raise NotConnected("TikTok app credentials are not configured (TIKTOK_CLIENT_KEY / TIKTOK_CLIENT_SECRET).")
        a = self.db.get("accounts", account_id)
        if not a or not a.get("access_token_enc"):
            raise NotConnected("This account is not connected to TikTok. Use Integrations → Connect TikTok.")
        if (a.get("expires_at") or 0) - time.time() > 300:
            return self.box.decrypt(a["access_token_enc"])
        if (a.get("refresh_expires_at") or 0) < time.time():
            raise NotConnected("TikTok refresh token expired; reconnect the account.")
        resp = self.client.refresh(self.box.decrypt(a["refresh_token_enc"]))
        self.store_tokens(account_id, resp)
        self.db.log("publisher", f"Refreshed TikTok token for account {account_id}")
        return resp["access_token"]

    def creator_info(self, account_id: int) -> dict:
        info = self.client.creator_info(self.token(account_id))
        self.db.update("accounts", account_id, creator_info=info, handle=info.get("creator_username") or "")
        return info


class PublishingManager(Agent):
    name = "publisher"
    title = "Publishing Manager"
    description = "Schedules approved videos, uploads via TikTok's Content Posting API and verifies the result."

    def schedule(self, project_id: int, when: float, privacy_level: str = "", method: str | None = None) -> int:
        p = self.db.get("projects", project_id)
        if not p or p["status"] not in ("approved", "ready"):
            raise ValueError("Only approved videos can be scheduled.")
        if not (p.get("qa") or {}).get("passed"):
            raise ValueError("QA has not passed for this video.")
        cfg = self.ctx.ops("publish", {}) or {}
        method = method or cfg.get("method", "direct")
        if method == "direct" and not privacy_level:
            raise ValueError("Choose a privacy level (required by TikTok for Direct Post).")
        try:
            pub_id = self.db.insert("publications", project_id=project_id, account_id=p["account_id"], scheduled_for=when,
                                    method=method, status="scheduled", privacy_level=privacy_level,
                                    content_hash=p["content_hash"], created_at=time.time(), updated_at=time.time())
        except sqlite3.IntegrityError:
            raise ValueError("This exact video is already scheduled or published on this account (duplicate prevented).")
        self.db.insert("jobs", kind="publish", project_id=project_id, payload={"publication_id": pub_id}, status="pending",
                       run_after=when, created_at=time.time(), updated_at=time.time(), max_attempts=4)
        self.db.update("projects", project_id, status="scheduled")
        self.log(f"Scheduled publication #{pub_id} ({method}) for {time.strftime('%Y-%m-%d %H:%M', time.localtime(when))}", project_id=project_id)
        return pub_id

    def execute(self, project_id=None, publication_id: int = 0, **_):
        pub = self.db.get("publications", publication_id)
        if pub["status"] in ("published", "sent_to_inbox", "cancelled"):
            return {"skipped": pub["status"]}
        if pub["status"] == "processing" and pub.get("publish_id"):
            return self.check_status(publication_id)  # resume after a crash: never re-upload
        p = self.db.get("projects", pub["project_id"])
        acc = Accounts(self.ctx)
        token = acc.token(pub["account_id"])
        cfg = self.ctx.ops("publish", {}) or {}
        path = Path(p["video_path"])
        size = path.stat().st_size
        self.db.update("publications", publication_id, status="uploading", error=None)
        if pub["method"] == "direct":
            info = acc.creator_info(pub["account_id"])
            options = info.get("privacy_level_options") or []
            if pub["privacy_level"] not in options:
                raise ValueError(f"Privacy '{pub['privacy_level']}' not allowed for this creator; options: {options}")
            title = (p.get("caption") or "") + " " + " ".join("#" + h for h in p.get("hashtags") or [])
            post_info = {
                "title": title.strip()[:2200],
                "privacy_level": pub["privacy_level"],
                "disable_duet": bool(cfg.get("disable_duet")) or bool(info.get("duet_disabled")),
                "disable_comment": bool(cfg.get("disable_comment")) or bool(info.get("comment_disabled")),
                "disable_stitch": bool(cfg.get("disable_stitch")) or bool(info.get("stitch_disabled")),
                "video_cover_timestamp_ms": 1000,
                "is_aigc": bool(cfg.get("is_aigc", True)),
            }
            data = acc.client.init_direct_post(token, post_info, size)
        else:
            data = acc.client.init_inbox_upload(token, size)
        # persist publish_id before uploading so a crash can never cause a second post
        self.db.update("publications", publication_id, publish_id=data["publish_id"], response=data)
        acc.client.upload(data["upload_url"], path)
        self.db.update("publications", publication_id, status="processing")
        self.db.update("projects", p["id"], status="publishing")
        self.db.insert("jobs", kind="publish_status", project_id=p["id"], payload={"publication_id": publication_id, "polls": 0},
                       status="pending", run_after=time.time() + 5, created_at=time.time(), updated_at=time.time(), max_attempts=5)
        return {"publish_id": data["publish_id"], "uploaded_bytes": size}

    def check_status(self, publication_id: int, polls: int = 0) -> dict:
        pub = self.db.get("publications", publication_id)
        acc = Accounts(self.ctx)
        data = acc.client.publish_status(acc.token(pub["account_id"]), pub["publish_id"])
        status = data.get("status", "")
        if status == "PUBLISH_COMPLETE":
            ids = data.get("publicaly_available_post_id") or data.get("publicly_available_post_id") or []
            post_id = str(ids[0]) if ids else None
            self.db.update("publications", publication_id, status="published", post_id=post_id, response=data)
            self.db.update("projects", pub["project_id"], status="published")
            self.log(f"TikTok confirmed publication #{publication_id} (post {post_id or 'private'})", project_id=pub["project_id"])
            return {"status": "published", "post_id": post_id}
        if status == "SEND_TO_USER_INBOX":
            self.db.update("publications", publication_id, status="sent_to_inbox", response=data)
            self.db.update("projects", pub["project_id"], status="in_tiktok_drafts")
            self.log(f"Publication #{publication_id} delivered to TikTok inbox — finish posting in the TikTok app.", project_id=pub["project_id"])
            return {"status": "sent_to_inbox"}
        if status == "FAILED":
            reason = data.get("fail_reason", "unknown")
            self.db.update("publications", publication_id, status="failed", error=reason, response=data)
            self.db.update("projects", pub["project_id"], status="publish_failed", error=f"TikTok: {reason}")
            return {"status": "failed", "reason": reason}
        if polls >= STATUS_MAX_POLLS:
            self.db.update("publications", publication_id, status="unknown", error="Status not confirmed after polling; check TikTok.")
            return {"status": "unknown"}
        self.db.insert("jobs", kind="publish_status", project_id=pub["project_id"],
                       payload={"publication_id": publication_id, "polls": polls + 1}, status="pending",
                       run_after=time.time() + STATUS_POLL_S, created_at=time.time(), updated_at=time.time(), max_attempts=5)
        return {"status": status or "PROCESSING", "polls": polls}


class AnalyticsManager(Agent):
    name = "analytics"
    title = "Analytics Manager"
    description = "Pulls TikTok stats, computes engagement & learns which formats, hooks, lengths and hours work."

    def execute(self, project_id=None, **_):
        acc = Accounts(self.ctx)
        synced = 0
        for a in self.db.query("SELECT id FROM accounts WHERE access_token_enc IS NOT NULL"):
            try:
                token = acc.token(a["id"])
                u = acc.client.user_info(token)
                self.db.insert("account_stats", account_id=a["id"], captured_at=time.time(), followers=u.get("follower_count"),
                               following=u.get("following_count"), likes=u.get("likes_count"), videos=u.get("video_count"))
                pubs = self.db.query("SELECT * FROM publications WHERE account_id=? AND status='published' AND post_id IS NOT NULL", (a["id"],))
                by_post = {p["post_id"]: p for p in pubs}
                if by_post:
                    for v in acc.client.query_videos(token, list(by_post)):
                        p = by_post.get(str(v.get("id")))
                        if p:
                            self.db.insert("metrics", publication_id=p["id"], video_id=str(v["id"]), captured_at=time.time(),
                                           views=v.get("view_count"), likes=v.get("like_count"), comments=v.get("comment_count"),
                                           shares=v.get("share_count"), raw=v)
                            if v.get("share_url"):
                                self.db.update("publications", p["id"], share_url=v["share_url"])
                            synced += 1
            except (TikTokError, Exception) as e:  # noqa: BLE001 - keep syncing other accounts
                self.log(f"analytics sync failed for account {a['id']}: {e}", "warning")
        insights = self.learn()
        return {"videos_synced": synced, "insight_groups": len(insights)}

    def latest_metrics(self) -> list[dict]:
        return self.db.query("""
            SELECT m.*, pr.title, pr.format, pr.id AS project_id, pu.scheduled_for, pu.share_url,
                   json_extract(pr.timeline, '$.duration') AS duration, json_extract(pr.script, '$.hook') AS hook
            FROM metrics m
            JOIN (SELECT publication_id, MAX(captured_at) AS mc FROM metrics GROUP BY publication_id) last
              ON last.publication_id = m.publication_id AND last.mc = m.captured_at
            JOIN publications pu ON pu.id = m.publication_id JOIN projects pr ON pr.id = pu.project_id
            ORDER BY pu.scheduled_for DESC""")

    @staticmethod
    def performance(m: dict) -> float:
        """Composite score: engagement, plus retention when available (not views alone)."""
        views = max(1, m.get("views") or 0)
        eng = ((m.get("likes") or 0) + 2 * (m.get("comments") or 0) + 3 * (m.get("shares") or 0) + 2 * (m.get("saves") or 0)) / views
        score = eng
        if m.get("completion_rate") is not None:
            score = 0.6 * eng + 0.4 * (m["completion_rate"] / 100) * 0.1
        return score

    def learn(self) -> dict:
        rows = self.latest_metrics()
        if not rows:
            return {}
        groups: dict[str, dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
        for m in rows:
            s = self.performance(m)
            groups["format"][m["format"]].append(s)
            for h in hook_types(m.get("hook") or "") or ["plain"]:
                groups["hook"][h].append(s)
            d = m.get("duration") or 0
            groups["length"]["<20s" if d < 20 else "20-40s" if d < 40 else "40-60s" if d < 60 else "60s+"].append(s)
            groups["hour"][time.strftime("%H:00", time.localtime(m["scheduled_for"]))].append(s)
        overall = statistics.mean(self.performance(m) for m in rows) or 1e-9
        learned = {}
        for dim, buckets in groups.items():
            learned[dim] = {}
            for k, vals in buckets.items():
                n = len(vals)
                shrink = n / (n + 3)  # few samples → stay close to neutral
                learned[dim][k] = round(1 + shrink * (statistics.mean(vals) / overall - 1), 3)
        self.db.set_setting("learned_weights", learned)
        return learned
