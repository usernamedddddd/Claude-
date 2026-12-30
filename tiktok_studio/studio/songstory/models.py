"""SongStory script: one narrated beat per caption-sized idea, each with a scene, cast and optional prop."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator

Scene = Literal["club", "city_night", "stoop", "bedroom", "stage", "studio", "sunset", "ranch", "thrift", "burst",
                "plain"]
Prop = Literal["", "heart", "broken_heart", "calendar", "phone", "record", "platinum", "money", "chart", "trophy",
               "laptop", "guitar", "contract", "bubble", "crossed", "big_text", "cowboy_hat", "moon_dream", "mic"]
Expr = Literal["neutral", "happy", "sad", "crying", "angry", "shocked", "smug", "sleepy"]
Pose = Literal["idle", "talk", "point", "shrug", "celebrate", "phone", "mic", "sit", "guitar"]


class Char(BaseModel):
    name: str
    skin: str = "#C68A5E"
    hair: str = "#1F1A17"
    hair_style: Literal["short", "locs", "puffs", "long", "curly", "bald", "buzz", "bun"] = "short"
    hair_tip: str = ""  # coloured loc tips
    outfit: str = "#F2B233"
    outfit_type: Literal["hoodie", "tee", "jacket", "suit", "dress"] = "hoodie"
    pants: str = "#2F3A5A"
    shoes: str = "#F4F4F4"
    accessory: Literal["none", "chain", "cap", "cowboy_hat", "beanie", "glasses", "headphones", "hood_up"] = "none"


class Actor(BaseModel):
    name: str
    expr: Expr = "neutral"
    pose: Pose = "idle"
    x: float = Field(0.5, ge=0.0, le=1.0)
    scale: float = Field(1.0, gt=0.2, le=1.6)
    ghost: bool = False  # translucent: a memory or someone who is gone


class Beat(BaseModel):
    text: str = Field(min_length=1)
    scene: Scene = "plain"
    actors: list[Actor] = Field(default_factory=list, max_length=3)
    prop: Prop = ""
    prop_text: str = Field("", max_length=24)
    emphasis: list[str] = Field(default_factory=list)
    mood: Literal["warm", "dark"] = "warm"
    rain: bool = False


class SongStory(BaseModel):
    song: str
    artist: str
    title: str
    caption: str
    hashtags: list[str] = Field(default_factory=list)
    music_mood: str = "chill"
    cast: list[Char] = Field(default_factory=list)
    beats: list[Beat] = Field(min_length=1)
    sources: list[str] = Field(min_length=1, description="Where every fact in the narration comes from")

    @model_validator(mode="after")
    def _actors_in_cast(self):
        names = {c.name for c in self.cast}
        for i, b in enumerate(self.beats):
            for a in b.actors:
                if a.name not in names:
                    raise ValueError(f"beat {i}: actor {a.name!r} is not in the cast")
        return self

    def char(self, name: str) -> Char:
        return next(c for c in self.cast if c.name == name)
