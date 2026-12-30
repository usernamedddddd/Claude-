"""TikTok Login Kit (OAuth v2), Content Posting API and Display API client.

Endpoints follow TikTok's public developer docs (developers.tiktok.com):
  - OAuth:   https://www.tiktok.com/v2/auth/authorize/, POST /v2/oauth/token/, POST /v2/oauth/revoke/
  - Posting: POST /v2/post/publish/creator_info/query/, /v2/post/publish/video/init/ (Direct Post),
             /v2/post/publish/inbox/video/init/ (upload to drafts), /v2/post/publish/status/fetch/
  - Display: GET /v2/user/info/, POST /v2/video/list/, POST /v2/video/query/

Important platform rules this client respects (it never works around them):
  * Unaudited apps can only Direct Post with privacy SELF_ONLY until TikTok approves the app.
  * privacy_level must be one of creator_info.privacy_level_options and chosen by the user.
  * TikTok rate limits and daily posting caps are surfaced as errors, never retried aggressively.
  * There is no public API for Stories, stickers, sounds or watch-time/completion metrics.
"""
from __future__ import annotations

import math
import urllib.parse
from pathlib import Path

import httpx

AUTH_URL = "https://www.tiktok.com/v2/auth/authorize/"
API = "https://open.tiktokapis.com"
SCOPES = ["user.info.basic", "user.info.stats", "video.publish", "video.upload", "video.list"]
MIN_CHUNK, MAX_CHUNK, DEFAULT_CHUNK = 5 * 1024 * 1024, 64 * 1024 * 1024, 10 * 1024 * 1024
RETRYABLE = {"rate_limit_exceeded", "internal_error", "server_error"}
VIDEO_FIELDS = "id,title,create_time,duration,cover_image_url,share_url,view_count,like_count,comment_count,share_count"


class TikTokError(RuntimeError):
    def __init__(self, code: str, message: str, log_id: str = "", http_status: int = 0):
        super().__init__(f"TikTok API error {code}: {message} (log_id={log_id})")
        self.code, self.message, self.log_id, self.http_status = code, message, log_id, http_status

    @property
    def retryable(self) -> bool:
        return self.code in RETRYABLE or self.http_status >= 500


def chunk_plan(size: int) -> tuple[int, int]:
    """Return (chunk_size, total_chunk_count) per TikTok's media transfer rules."""
    if size <= 0:
        raise ValueError("empty video")
    if size < MIN_CHUNK:
        return size, 1
    chunk = min(DEFAULT_CHUNK, MAX_CHUNK)
    count = max(1, size // chunk)  # last chunk absorbs the remainder (allowed up to 128 MB)
    return chunk, count


class TikTokClient:
    def __init__(self, client_key: str, client_secret: str, redirect_uri: str, transport: httpx.BaseTransport | None = None):
        self.key, self.secret, self.redirect = client_key, client_secret, redirect_uri
        self.transport = transport

    def _http(self, timeout=60.0) -> httpx.Client:
        return httpx.Client(timeout=timeout, transport=self.transport)

    @staticmethod
    def _check(r: httpx.Response) -> dict:
        try:
            body = r.json()
        except ValueError:
            raise TikTokError("bad_response", r.text[:200], http_status=r.status_code)
        err = body.get("error") or {}
        if isinstance(err, dict) and err.get("code") not in (None, "ok"):
            raise TikTokError(err.get("code", "unknown"), err.get("message", ""), err.get("log_id", ""), r.status_code)
        if "error" in body and isinstance(body["error"], str):  # OAuth endpoint error shape
            raise TikTokError(body["error"], body.get("error_description", ""), body.get("log_id", ""), r.status_code)
        if r.status_code >= 400:
            raise TikTokError(f"http_{r.status_code}", r.text[:200], http_status=r.status_code)
        return body

    # ---- OAuth ------------------------------------------------------------
    def authorize_url(self, state: str, scopes: list[str] | None = None) -> str:
        q = {"client_key": self.key, "scope": ",".join(scopes or SCOPES), "response_type": "code",
             "redirect_uri": self.redirect, "state": state}
        return AUTH_URL + "?" + urllib.parse.urlencode(q)

    def exchange_code(self, code: str) -> dict:
        with self._http() as c:
            r = c.post(f"{API}/v2/oauth/token/", data={"client_key": self.key, "client_secret": self.secret, "code": code,
                                                      "grant_type": "authorization_code", "redirect_uri": self.redirect},
                       headers={"Content-Type": "application/x-www-form-urlencoded"})
        return self._check(r)

    def refresh(self, refresh_token: str) -> dict:
        with self._http() as c:
            r = c.post(f"{API}/v2/oauth/token/", data={"client_key": self.key, "client_secret": self.secret,
                                                      "grant_type": "refresh_token", "refresh_token": refresh_token},
                       headers={"Content-Type": "application/x-www-form-urlencoded"})
        return self._check(r)

    def revoke(self, access_token: str) -> None:
        with self._http() as c:
            r = c.post(f"{API}/v2/oauth/revoke/", data={"client_key": self.key, "client_secret": self.secret, "token": access_token},
                       headers={"Content-Type": "application/x-www-form-urlencoded"})
        self._check(r)

    # ---- Content Posting --------------------------------------------------
    def _post(self, token: str, path: str, payload: dict, params: dict | None = None) -> dict:
        with self._http() as c:
            r = c.post(f"{API}{path}", params=params, json=payload,
                       headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"})
        return self._check(r).get("data", {})

    def creator_info(self, token: str) -> dict:
        return self._post(token, "/v2/post/publish/creator_info/query/", {})

    def init_direct_post(self, token: str, post_info: dict, video_size: int) -> dict:
        chunk, count = chunk_plan(video_size)
        return self._post(token, "/v2/post/publish/video/init/", {
            "post_info": post_info,
            "source_info": {"source": "FILE_UPLOAD", "video_size": video_size, "chunk_size": chunk, "total_chunk_count": count},
        })

    def init_inbox_upload(self, token: str, video_size: int) -> dict:
        chunk, count = chunk_plan(video_size)
        return self._post(token, "/v2/post/publish/inbox/video/init/", {
            "source_info": {"source": "FILE_UPLOAD", "video_size": video_size, "chunk_size": chunk, "total_chunk_count": count},
        })

    def upload(self, upload_url: str, path: str | Path) -> None:
        path = Path(path)
        size = path.stat().st_size
        chunk, count = chunk_plan(size)
        with self._http(timeout=600) as c, path.open("rb") as f:
            for i in range(count):
                start = i * chunk
                end = size - 1 if i == count - 1 else start + chunk - 1
                f.seek(start)
                data = f.read(end - start + 1)
                r = c.put(upload_url, content=data, headers={
                    "Content-Type": "video/mp4", "Content-Length": str(len(data)),
                    "Content-Range": f"bytes {start}-{end}/{size}"})
                if r.status_code not in (200, 201, 206):
                    raise TikTokError(f"upload_http_{r.status_code}", r.text[:200], http_status=r.status_code)

    def publish_status(self, token: str, publish_id: str) -> dict:
        return self._post(token, "/v2/post/publish/status/fetch/", {"publish_id": publish_id})

    # ---- Display API ------------------------------------------------------
    def user_info(self, token: str, fields: str = "open_id,display_name,avatar_url,follower_count,following_count,likes_count,video_count") -> dict:
        with self._http() as c:
            r = c.get(f"{API}/v2/user/info/", params={"fields": fields}, headers={"Authorization": f"Bearer {token}"})
        return self._check(r).get("data", {}).get("user", {})

    def list_videos(self, token: str, max_pages: int = 5) -> list[dict]:
        out, cursor = [], None
        for _ in range(max_pages):
            payload = {"max_count": 20}
            if cursor:
                payload["cursor"] = cursor
            data = self._post(token, "/v2/video/list/", payload, params={"fields": VIDEO_FIELDS})
            out += data.get("videos", [])
            if not data.get("has_more"):
                break
            cursor = data.get("cursor")
        return out

    def query_videos(self, token: str, ids: list[str]) -> list[dict]:
        out = []
        for i in range(0, len(ids), 20):
            data = self._post(token, "/v2/video/query/", {"filters": {"video_ids": ids[i:i + 20]}}, params={"fields": VIDEO_FIELDS})
            out += data.get("videos", [])
        return out


def expires_from(resp: dict, now: float) -> tuple[float, float]:
    return now + float(resp.get("expires_in", 86400)), now + float(resp.get("refresh_expires_in", 365 * 86400))


def total_chunks(size: int) -> int:  # helper used in tests/UI
    return chunk_plan(size)[1] if size else 0


__all__ = ["TikTokClient", "TikTokError", "chunk_plan", "SCOPES", "expires_from", "total_chunks", "math"]
