"""Runtime configuration.

Secrets come only from the environment (or a local ``.env`` file that is never
committed). Operational settings that the dashboard can change (niches, slots,
mode, volume…) live in the database ``settings`` table, see ``studio.db``.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.split(" #", 1)[0].strip().strip('"').strip("'")
        os.environ.setdefault(key.strip(), value)


@dataclass
class Settings:
    data_dir: Path
    secret_key: str = ""
    admin_token: str = ""
    anthropic_api_key: str = ""
    llm_model: str = "claude-opus-5-5"          # scripts (quality-critical)
    llm_model_fast: str = "claude-haiku-5-5"    # ideation, moderation (simple, high volume)
    compute_usd_per_hour: float = 0.0           # your server's cost, for rendering cost per video
    tiktok_client_key: str = ""
    tiktok_client_secret: str = ""
    tiktok_redirect_uri: str = "http://localhost:8000/api/tiktok/callback"
    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = ""
    openai_api_key: str = ""
    image_provider: str = ""
    worker_interval_s: float = 5.0
    # Render scale: 1.0 = 1080x1920. Tests use a small scale for speed.
    render_scale: float = 1.0
    fps: int = 30
    extra: dict = field(default_factory=dict)

    @property
    def db_path(self) -> Path:
        return self.data_dir / "studio.db"

    @property
    def media_dir(self) -> Path:
        return self.data_dir / "media"

    @property
    def llm_enabled(self) -> bool:
        return bool(self.anthropic_api_key)

    @property
    def tiktok_configured(self) -> bool:
        return bool(self.tiktok_client_key and self.tiktok_client_secret)

    @classmethod
    def from_env(cls, env_file: str | Path | None = ".env") -> "Settings":
        if env_file:
            _load_dotenv(Path(env_file))
        e = os.environ.get
        s = cls(
            data_dir=Path(e("STUDIO_DATA_DIR", "./studio_data")).resolve(),
            secret_key=e("STUDIO_SECRET_KEY", ""),
            admin_token=e("STUDIO_ADMIN_TOKEN", ""),
            anthropic_api_key=e("ANTHROPIC_API_KEY", ""),
            llm_model=e("STUDIO_LLM_MODEL", "claude-opus-5-5") or "claude-opus-5-5",
            llm_model_fast=e("STUDIO_LLM_MODEL_FAST", "claude-haiku-5-5") or "claude-haiku-5-5",
            compute_usd_per_hour=float(e("STUDIO_COMPUTE_USD_PER_HOUR", "0") or 0),
            tiktok_client_key=e("TIKTOK_CLIENT_KEY", ""),
            tiktok_client_secret=e("TIKTOK_CLIENT_SECRET", ""),
            tiktok_redirect_uri=e("TIKTOK_REDIRECT_URI", "http://localhost:8000/api/tiktok/callback"),
            elevenlabs_api_key=e("ELEVENLABS_API_KEY", ""),
            elevenlabs_voice_id=e("ELEVENLABS_VOICE_ID", ""),
            openai_api_key=e("OPENAI_API_KEY", ""),
            image_provider=e("STUDIO_IMAGE_PROVIDER", ""),
            worker_interval_s=float(e("STUDIO_WORKER_INTERVAL", "5")),
            render_scale=float(e("STUDIO_RENDER_SCALE", "1.0")),
            fps=int(e("STUDIO_FPS", "30")),
        )
        s.data_dir.mkdir(parents=True, exist_ok=True)
        s.media_dir.mkdir(parents=True, exist_ok=True)
        return s


# Defaults for the operational settings stored in the DB. The dashboard edits these.
DEFAULT_OPS = {
    "mode": "approval",            # "approval" | "autonomous"
    "paused": True,                 # automation starts paused until the user resumes it
    "daily_volume": 3,
    "niches": ["science facts", "history mysteries", "productivity"],
    "slots": [
        {"time": "09:00", "label": "Morning", "format": "facts"},
        {"time": "12:00", "label": "Educational", "format": "educational"},
        {"time": "15:00", "label": "Entertainment", "format": "top_list"},
        {"time": "18:00", "label": "Main", "format": "animated_story"},
        {"time": "21:00", "label": "Evening", "format": "motivational"},
    ],
    "timezone": "UTC",
    "art_style": "cinematic",      # "cinematic": dark minimal story style | "world3d": 3D storybook | "flat": parallax 2D
    "voice": {"provider": "auto", "style": "energetic", "language": "en"},
    "publish": {
        "method": "direct",         # "direct" (Direct Post) | "inbox" (upload to TikTok drafts)
        "privacy_level": "",        # must be chosen by the user from creator_info options
        "disable_comment": False,
        "disable_duet": False,
        "disable_stitch": False,
        "is_aigc": True,            # label AI-generated content
    },
    "qa": {"min_duration": 8, "max_duration": 180, "target_lufs": -14.0},
    "learned_weights": {},
    "trend_sources": ["google_trends", "wikipedia", "hackernews", "evergreen"],
}
