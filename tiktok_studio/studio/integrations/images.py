"""Optional AI background images (OpenAI Images API). Procedural environments are used otherwise."""
from __future__ import annotations

import base64
import hashlib
from pathlib import Path

import httpx

STYLE_SUFFIX = (" — vertical 9:16 background illustration, flat vector cartoon style, bold shapes, vibrant colours, "
                "no text, no logos, no real people, no copyrighted characters, empty center for a character")


class ImageGen:
    def __init__(self, settings, db, transport=None, project_id=None):
        self.s, self.db, self.transport, self.project_id = settings, db, transport, project_id

    @property
    def enabled(self) -> bool:
        return self.s.image_provider == "openai" and bool(self.s.openai_api_key)

    def background(self, prompt: str, cache_dir: Path) -> tuple[Path, str] | None:
        if not self.enabled or not prompt:
            return None
        cache_dir.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha1(prompt.encode()).hexdigest()[:16]
        out = cache_dir / f"bg_{key}.png"
        lic = "AI-generated via OpenAI Images; per OpenAI terms you own the output."
        if out.exists():
            return out, lic
        with httpx.Client(timeout=180, transport=self.transport) as c:
            r = c.post("https://api.openai.com/v1/images/generations",
                       headers={"Authorization": f"Bearer {self.s.openai_api_key}"},
                       json={"model": "gpt-image-1", "prompt": prompt + STYLE_SUFFIX, "size": "1024x1536", "n": 1})
            r.raise_for_status()
        out.write_bytes(base64.b64decode(r.json()["data"][0]["b64_json"]))
        self.db.record_usage("openai", "image", units=1, cost_usd=0.06, detail="gpt-image-1 1024x1536", project_id=self.project_id)
        return out, lic
