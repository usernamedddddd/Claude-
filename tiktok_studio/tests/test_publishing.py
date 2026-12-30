import time

import httpx
import pytest

from studio.agents.publishing import Accounts, AnalyticsManager, NotConnected, PublishingManager
from studio.integrations.tiktok import TikTokClient, TikTokError, chunk_plan
from studio.pipeline import Orchestrator


def test_chunk_plan_follows_tiktok_rules():
    assert chunk_plan(3_000_000) == (3_000_000, 1)              # < 5MB: single chunk
    assert chunk_plan(25 * 1024 * 1024) == (10 * 1024 * 1024, 2)  # last chunk absorbs remainder
    size, chunk = 64 * 1024 * 1024 + 5, 10 * 1024 * 1024
    c, n = chunk_plan(size)
    assert c == chunk and size - (n - 1) * c <= 128 * 1024 * 1024


def test_authorize_url_and_error_mapping():
    c = TikTokClient("ck", "cs", "https://x/cb")
    url = c.authorize_url("st8")
    assert url.startswith("https://www.tiktok.com/v2/auth/authorize/?") and "state=st8" in url and "video.publish" in url
    r = httpx.Response(429, json={"error": {"code": "rate_limit_exceeded", "message": "slow down", "log_id": "l"}})
    with pytest.raises(TikTokError) as e:
        TikTokClient._check(r)
    assert e.value.retryable


def connect(ctx, account_id=1, expired=False):
    acc = Accounts(ctx)
    acc.store_tokens(account_id, {"access_token": "A.T", "refresh_token": "RT", "expires_in": -10 if expired else 86400,
                                  "refresh_expires_in": 1e7, "open_id": "oid", "scope": "video.publish"})
    return acc


def test_tokens_encrypted_and_refreshed(ctx, orch, fake_tiktok):
    connect(ctx, expired=True)
    row = ctx.db.get("accounts", 1)
    assert "A.T" not in row["access_token_enc"]  # encrypted at rest; encrypted text never holds a dot, so this cannot match by chance
    assert Accounts(ctx).token(1) == "AT-refresh_token"
    assert ("POST", "/v2/oauth/token/") in fake_tiktok.calls


def test_not_connected_is_reported(ctx, orch):
    with pytest.raises(NotConnected):
        Accounts(ctx).token(1)


def _ready_project(produced_ctx_tuple):
    ctx, orch, pid, _, _ = produced_ctx_tuple
    ctx.db.execute("DELETE FROM publications")
    ctx.db.execute("DELETE FROM jobs")
    ctx.db.update("projects", pid, status="awaiting_approval")
    return ctx, orch, pid


def test_direct_post_end_to_end(produced):
    ctx, orch, pid = _ready_project(produced)
    fake = produced[4]
    fake.status_seq = ["PROCESSING_UPLOAD", "PUBLISH_COMPLETE"]
    fake.uploaded = bytearray()
    connect(ctx)
    pub_id = orch.approve(pid, privacy_level="PUBLIC_TO_EVERYONE", when=time.time() - 1)
    assert ctx.db.get("projects", pid)["status"] == "scheduled"
    ctx.db.set_setting("paused", False)
    ctx.db.set_setting("last_plan_at", time.time())  # skip planning in this test
    job = orch.claim(("publish",))
    orch.run_job(job)
    pub = ctx.db.get("publications", pub_id)
    assert pub["publish_id"] == "v_pub_123" and pub["status"] == "processing"
    video = open(ctx.db.get("projects", pid)["video_path"], "rb").read()
    assert bytes(fake.uploaded) == video
    assert fake.content_range == f"bytes 0-{len(video) - 1}/{len(video)}"
    info = fake.init_body["post_info"]
    assert info["privacy_level"] == "PUBLIC_TO_EVERYONE" and info["is_aigc"] is True and info["disable_stitch"] is True
    # first status poll: still processing → never claimed as published
    j = ctx.db.one("SELECT * FROM jobs WHERE kind='publish_status' AND status='pending'")
    ctx.db.update("jobs", j["id"], run_after=0)
    orch.run_job(orch.claim(("publish_status",)))
    assert ctx.db.get("publications", pub_id)["status"] == "processing"
    j = ctx.db.one("SELECT * FROM jobs WHERE kind='publish_status' AND status='pending'")
    ctx.db.update("jobs", j["id"], run_after=0)
    orch.run_job(orch.claim(("publish_status",)))
    pub = ctx.db.get("publications", pub_id)
    assert pub["status"] == "published" and pub["post_id"] == "7300000000000000001"
    assert ctx.db.get("projects", pid)["status"] == "published"

    # analytics sync pulls stats for the confirmed post and learns from it
    out = AnalyticsManager(ctx).run()
    assert out["videos_synced"] == 1
    m = ctx.db.one("SELECT * FROM metrics")
    assert m["views"] == 1000 and m["saves"] is None  # saves aren't exposed by the public API
    assert "facts" in ctx.db.get_setting("learned_weights")["format"]


def test_duplicate_upload_prevented(produced):
    ctx, orch, pid = _ready_project(produced)
    connect(ctx)
    orch.approve(pid, privacy_level="SELF_ONLY", when=time.time() + 999)
    ctx.db.update("projects", pid, status="approved")
    with pytest.raises(ValueError, match="duplicate"):
        PublishingManager(ctx).schedule(pid, time.time() + 2000, "SELF_ONLY")


def test_privacy_must_be_allowed_and_is_not_retried(produced):
    ctx, orch, pid = _ready_project(produced)
    fake = produced[4]
    fake.privacy = ["SELF_ONLY"]  # unaudited app
    connect(ctx)
    pub_id = orch.approve(pid, privacy_level="PUBLIC_TO_EVERYONE", when=time.time() - 1)
    orch.run_job(orch.claim(("publish",)))
    assert ctx.db.get("publications", pub_id)["status"] == "failed"
    assert ctx.db.one("SELECT status FROM jobs WHERE kind='publish'")["status"] == "failed"
    fake.privacy = ["PUBLIC_TO_EVERYONE", "SELF_ONLY"]


def test_inbox_upload_is_not_reported_as_published(produced):
    ctx, orch, pid = _ready_project(produced)
    fake = produced[4]
    fake.status_seq = ["SEND_TO_USER_INBOX"]
    connect(ctx)
    pm = PublishingManager(ctx)
    ctx.db.update("projects", pid, status="approved")
    pub_id = pm.schedule(pid, time.time() - 1, method="inbox")
    pm.run(project_id=pid, publication_id=pub_id)
    assert pm.check_status(pub_id)["status"] == "sent_to_inbox"
    assert ctx.db.get("publications", pub_id)["status"] == "sent_to_inbox"
    assert ctx.db.get("projects", pid)["status"] == "in_tiktok_drafts"


def test_resume_after_crash_never_reuploads(produced):
    ctx, orch, pid = _ready_project(produced)
    fake = produced[4]
    connect(ctx)
    ctx.db.update("projects", pid, status="approved")
    pub_id = PublishingManager(ctx).schedule(pid, time.time() - 1, "SELF_ONLY")
    ctx.db.update("publications", pub_id, status="processing", publish_id="v_pub_123")
    fake.calls.clear()
    fake.status_seq = ["PUBLISH_COMPLETE"]
    PublishingManager(ctx).run(project_id=pid, publication_id=pub_id)
    assert not any("init" in p for _, p in fake.calls)
    assert ctx.db.get("publications", pub_id)["status"] == "published"


def test_tiktok_failure_marks_failed(produced):
    ctx, orch, pid = _ready_project(produced)
    fake = produced[4]
    fake.status_seq = ["FAILED"]
    connect(ctx)
    ctx.db.update("projects", pid, status="approved")
    pub_id = PublishingManager(ctx).schedule(pid, time.time() - 1, "SELF_ONLY")
    ctx.db.update("publications", pub_id, status="processing", publish_id="v_pub_123")
    assert PublishingManager(ctx).check_status(pub_id)["status"] == "failed"
    assert ctx.db.get("publications", pub_id)["error"] == "spam_risk_too_many_posts"


def test_approve_without_tiktok_connection(produced):
    ctx, orch, pid = _ready_project(produced)
    ctx.db.update("accounts", 1, access_token_enc=None)
    assert Orchestrator(ctx).approve(pid) is None
    assert ctx.db.get("projects", pid)["status"] == "approved"
