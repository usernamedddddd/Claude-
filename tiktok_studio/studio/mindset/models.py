"""Mindset short: a wordless, music-only metaphor film. A glowing figure meets labelled struggles, one line a beat."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

Scene = Literal["void", "road", "stairs", "bedroom", "office", "arena", "cliff", "city", "storm"]
Action = Literal["stand", "walk", "run", "push", "pull", "climb", "kneel", "rise", "jump", "fight", "sit"]
Foe = Literal["", "crowd", "wall", "shadow", "rope", "boulder", "gate", "rivals", "chains"]

STILL = ("stand", "sit", "kneel")
MIN_SECONDS = 61  # TikTok Creator Rewards pays only for videos over one minute


class Beat(BaseModel):
    text: str = Field(min_length=1, max_length=50)  # the one on-screen line; *word* is highlighted
    scene: Scene = "void"
    action: Action = "stand"
    foe: Foe = ""
    foe_label: str = Field("", max_length=14)
    labels: list[str] = Field(default_factory=list, max_length=4)  # words floating over the scene
    seconds: float = Field(6.2, ge=3.0, le=10.0)


class MindsetShort(BaseModel):
    slug: str = Field(pattern=r"^[a-z0-9_]+$")
    title: str = Field(max_length=60)
    caption: str
    hashtags: list[str] = Field(default_factory=list)
    music_mood: str = "epic"
    beats: list[Beat] = Field(min_length=6)

    @model_validator(mode="after")
    def _long_enough(self):
        first = self.beats[0]
        if first.action in STILL and not first.foe:  # a still opener gets swiped; open on the struggle
            raise ValueError("first beat needs a foe or a moving action")
        if self.seconds < MIN_SECONDS:
            raise ValueError(f"runs {self.seconds:.1f}s; needs at least {MIN_SECONDS}s")
        return self

    @property
    def seconds(self) -> float:
        return sum(b.seconds for b in self.beats)
