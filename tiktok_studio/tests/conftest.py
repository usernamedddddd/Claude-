import json
import time

import httpx
import pytest
from cryptography.fernet import Fernet

from studio.agents.base import Context
from studio.config import Settings
from studio.pipeline import Orchestrator


def make_settings(tmp_path, **kw) -> Settings:
    s = Settings(data_dir=tmp_path, render_scale=0.25, fps=12, secret_key=Fernet.generate_key().decode(),
                 tiktok_client_key="ck", tiktok_client_secret="cs", tiktok_redirect_uri="http://localhost/cb", **kw)
    s.media_dir.mkdir(parents=True, exist_ok=True)
    return s


class FakeTikTok:
    """In-memory stand-in for open.tiktokapis.com, following the documented request/response shapes."""

    def __init__(self):
        self.calls = []
        self.uploaded = bytearray()
        self.status_seq = ["PROCESSING_UPLOAD", "PUBLISH_COMPLETE"]
        self.privacy = ["PUBLIC_TO_EVERYONE", "SELF_ONLY"]
        self.fail_init = None

    def __call__(self, req: httpx.Request) -> httpx.Response:
        path = req.url.path
        self.calls.append((req.method, path))
        ok = {"error": {"code": "ok", "message": "", "log_id": "x"}}
        if path == "/v2/oauth/token/":
            form = dict(x.split("=") for x in req.content.decode().split("&"))
            tok = "AT-" + form["grant_type"]
            return httpx.Response(200, json={"access_token": tok, "expires_in": 86400, "open_id": "oid", "refresh_token": "RT",
                                             "refresh_expires_in": 31536000, "scope": "video.publish", "token_type": "Bearer"})
        if path == "/v2/oauth/revoke/":
            return httpx.Response(200, json={})
        if path == "/v2/post/publish/creator_info/query/":
            return httpx.Response(200, json={**ok, "data": {"creator_username": "studio", "creator_nickname": "Studio",
                                                            "privacy_level_options": self.privacy, "comment_disabled": False,
                                                            "duet_disabled": False, "stitch_disabled": True,
                                                            "max_video_post_duration_sec": 600}})
        if path in ("/v2/post/publish/video/init/", "/v2/post/publish/inbox/video/init/"):
            if self.fail_init:
                return httpx.Response(403, json={"error": {"code": self.fail_init, "message": "nope", "log_id": "y"}})
            self.init_body = json.loads(req.content)
            return httpx.Response(200, json={**ok, "data": {"publish_id": "v_pub_123", "upload_url": "https://upload.example/u1"}})
        if req.url.host == "upload.example":
            self.content_range = req.headers["Content-Range"]
            self.uploaded += req.content
            return httpx.Response(201)
        if path == "/v2/post/publish/status/fetch/":
            st = self.status_seq.pop(0) if self.status_seq else "PUBLISH_COMPLETE"
            data = {"status": st}
            if st == "PUBLISH_COMPLETE":
                data["publicaly_available_post_id"] = [7300000000000000001]
            if st == "FAILED":
                data["fail_reason"] = "spam_risk_too_many_posts"
            return httpx.Response(200, json={**ok, "data": data})
        if path == "/v2/user/info/":
            return httpx.Response(200, json={**ok, "data": {"user": {"follower_count": 120, "following_count": 3, "likes_count": 900, "video_count": 4}}})
        if path == "/v2/video/query/":
            ids = json.loads(req.content)["filters"]["video_ids"]
            return httpx.Response(200, json={**ok, "data": {"videos": [{"id": i, "view_count": 1000, "like_count": 120, "comment_count": 9,
                                                                       "share_count": 14, "share_url": f"https://tiktok.com/@s/video/{i}"} for i in ids]}})
        return httpx.Response(404, json={"error": {"code": "not_found", "message": path, "log_id": ""}})


@pytest.fixture
def fake_tiktok():
    return FakeTikTok()


@pytest.fixture
def ctx(tmp_path, fake_tiktok):
    c = Context.create(make_settings(tmp_path), transport=httpx.MockTransport(fake_tiktok))
    c.db.set_setting("trend_sources", ["evergreen"])
    return c


@pytest.fixture
def orch(ctx):
    o = Orchestrator(ctx)
    o.default_account()
    return o


@pytest.fixture(scope="session")
def produced(tmp_path_factory):
    """One real offline production (tiny render scale) shared by tests that need a finished video."""
    tmp = tmp_path_factory.mktemp("prod")
    fake = FakeTikTok()
    c = Context.create(make_settings(tmp), transport=httpx.MockTransport(fake))
    c.db.set_setting("trend_sources", ["evergreen"])
    o = Orchestrator(c)
    acct = o.default_account()
    cid = c.db.insert("concepts", account_id=acct, title="The truth about octopuses", format="facts", niche="science facts",
                      hook="Nobody told you this about octopuses.", angle="An octopus has three hearts and blue blood.",
                      score=50, status="proposed", created_at=time.time())
    pid = o.create_project(cid, enqueue=False)
    result = o.produce(pid)
    return c, o, pid, result, fake
