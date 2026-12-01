"""Minimal client for an Ollama-compatible local model server.

Local-only by default: non-loopback endpoints are refused unless the user turns
on `allow_remote` in settings. Every failure is raised as LLMError so callers
can fall back to the rule-based coach.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from urllib.parse import urlparse

LOOPBACK = {"127.0.0.1", "localhost", "::1"}


class LLMError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, endpoint: str, model: str, num_gpu: int = -1, num_ctx: int = 4096,
                 timeout_s: float = 60, allow_remote: bool = False):
        parsed = urlparse(endpoint)
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise LLMError(f"invalid endpoint {endpoint!r}")
        if parsed.hostname not in LOOPBACK and not allow_remote:
            raise LLMError("endpoint is not on this computer; enable remote models in Settings to allow it")
        self.endpoint = endpoint.rstrip("/")
        self.model = model
        self.num_gpu = num_gpu
        self.num_ctx = num_ctx
        self.timeout_s = timeout_s

    @classmethod
    def from_config(cls, ai: dict) -> "OllamaClient":
        return cls(ai["endpoint"], ai["model"], int(ai.get("num_gpu", -1)),
                   int(ai.get("num_ctx", 4096)), float(ai.get("timeout_s", 60)),
                   bool(ai.get("allow_remote", False)))

    def _request(self, path: str, payload: dict | None = None, timeout: float | None = None) -> dict:
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(self.endpoint + path, data=data,
                                     headers={"Content-Type": "application/json"},
                                     method="POST" if data else "GET")
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout_s) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            hint = " (is the model name installed?)" if exc.code == 404 else ""
            raise LLMError(f"model server at {self.endpoint} returned HTTP {exc.code}{hint}") from exc
        except (urllib.error.URLError, OSError) as exc:
            if isinstance(exc, TimeoutError) or isinstance(getattr(exc, "reason", None), TimeoutError):
                raise LLMError(f"model server at {self.endpoint} did not answer in time; the model may "
                               "still be loading, or raise the timeout") from exc
            raise LLMError(f"no model server is answering at {self.endpoint}; start Ollama or check "
                           "the endpoint in Settings") from exc
        except ValueError as exc:
            raise LLMError(f"model server at {self.endpoint} sent an unreadable reply") from exc

    def models(self) -> list[str]:
        data = self._request("/api/tags", timeout=3)
        return [m.get("name", "") for m in data.get("models", [])]

    def available(self) -> bool:
        try:
            return self.model in self.models() or any(
                m.split(":")[0] == self.model.split(":")[0] for m in self.models())
        except LLMError:
            return False

    def chat(self, messages: list[dict]) -> str:
        options = {"num_ctx": self.num_ctx}
        if self.num_gpu >= 0:
            options["num_gpu"] = self.num_gpu  # 0 forces CPU-only inference
        data = self._request("/api/chat", {"model": self.model, "messages": messages,
                                           "stream": False, "options": options})
        content = (data.get("message") or {}).get("content", "").strip()
        if not content:
            raise LLMError("model returned an empty answer")
        return content
