"""Structured data the agents exchange. Every agent reads and writes these shapes."""
from __future__ import annotations

from typing import Literal, get_args

from pydantic import BaseModel, Field, field_validator

FORMATS = [
    "animated_story", "cartoon", "educational", "story_time", "top_list",
    "facts", "motivational", "comedy", "character", "trending", "what_if", "reddit_story", "horror",
]
FORMAT_LABELS = {
    "animated_story": "Animated storytelling",
    "cartoon": "AI cartoon",
    "educational": "Educational explainer",
    "story_time": "Story-time (original, Reddit-style)",
    "top_list": "Top 5 / Top 10",
    "facts": "Facts & discoveries",
    "motivational": "Motivational",
    "comedy": "Comedy skit",
    "what_if": "What if (you're in the story)",
    "reddit_story": "Reddit-style story (original)",
    "horror": "Horror story (original)",
    "character": "AI character",
    "trending": "Trending niche",
}

Expression = Literal["neutral", "happy", "excited", "surprised", "thinking", "sad", "angry", "smug"]
Action = Literal["idle", "talk", "wave", "point", "shrug", "celebrate", "facepalm"]
Camera = Literal["static", "zoom_in", "zoom_out", "pan_left", "pan_right", "push_in", "tilt_up", "shake"]
Environment = Literal["space", "city", "nature", "lab", "room", "ocean", "abstract", "desert", "history",
                      "forest", "mountain", "snow", "night", "castle", "creepy",
                      "street", "bedroom", "office"]
Effect = Literal["none", "sparkles", "confetti", "stars", "dust", "rain", "bubbles", "embers"]
Layout = Literal["character", "title", "list_item", "fact_card", "quote", "dialogue", "outro",
                 "stat", "counter", "clock", "phone", "closeup"]  # the last five are cinematic inserts
Transition = Literal["cut", "whip", "zoom", "slide_up", "flash", "fade", "door", "focus", "match"]
# Story bible: each story gets its own cast and sets. Unknown names are dropped or defaulted, never fatal.
OutfitType = Literal["tee", "hoodie", "suit", "dress", "uniform", "jacket"]
SetKind = Literal["apartment", "bedroom", "restaurant", "school", "office", "mall", "street", "parking_lot", "car_interior",
                  "police_station", "hospital", "room", "creepy", "skyline", "house", "outdoor", "space", "void"]
Prop = Literal["phone", "laptop", "door", "window", "bed", "desk", "table", "car", "shelf", "lamp", "money", "documents",
               "keys", "backpack", "food", "tv", "plant"]
Shot = Literal["auto", "establishing", "wide", "medium", "close", "ots"]
Sfx = Literal["footsteps", "door", "phone", "impact", "riser", "whoosh", "silence", "boom", "pop", "ding"]
TimeOfDay = Literal["day", "dusk", "night", "neon"]


def _known(values, allowed) -> list:
    ok = set(get_args(allowed))
    return [v for v in (values or []) if v in ok]


def _or(value, allowed, default):
    return value if value in get_args(allowed) else default


class TrendItem(BaseModel):
    source: str
    title: str
    url: str = ""
    score: float = 0.0
    niche: str = ""


class Concept(BaseModel):
    title: str
    format: str
    niche: str
    hook: str
    angle: str = ""
    trend_title: str = ""


class ConceptBatch(BaseModel):
    concepts: list[Concept]


class Scene(BaseModel):
    narration: str = Field(description="Exactly what the voice says in this scene.")
    on_screen_text: str = Field("", description="Short headline shown on screen (<= 7 words).")
    layout: Layout = "character"
    speaker: str = Field("", description="Character name who speaks, '' for narrator.")
    expression: Expression = "neutral"
    action: Action = "talk"
    environment: Environment = "abstract"
    camera: Camera = "zoom_in"
    effect: Effect = "none"
    transition: Transition = "whip"
    emphasis_words: list[str] = Field(default_factory=list)
    list_number: int | None = None
    image_prompt: str = Field("", description="Optional description for an AI background image.")
    set: str = Field("", description="Id of the story-bible set this scene happens in.")
    shot: Shot = "auto"
    props: list[Prop] = Field(default_factory=list, description="Props in hand or in focus this scene.")
    sfx: list[Sfx] = Field(default_factory=list, description="Sound effects at the start of the scene.")

    @field_validator("props", mode="before")
    @classmethod
    def _props(cls, v):
        return _known(v, Prop)

    @field_validator("sfx", mode="before")
    @classmethod
    def _sfx(cls, v):
        return _known(v, Sfx)

    @field_validator("shot", mode="before")
    @classmethod
    def _shot(cls, v):
        return _or(v, Shot, "auto")


class Script(BaseModel):
    title: str
    format: str
    hook: str = Field(description="The first spoken line; must grab attention within 2 seconds.")
    scenes: list[Scene]
    cta: str = Field(description="Closing call to action.")
    caption: str = Field(description="TikTok description, <= 150 characters, no hashtags.")
    hashtags: list[str] = Field(description="4-6 relevant hashtags without '#'.")
    music_mood: Literal["upbeat", "chill", "epic", "mysterious", "emotional", "funny"] = "upbeat"
    characters: list[str] = Field(default_factory=list, description="Names of recurring characters used.")
    cast: list["CharacterSpec"] = Field(default_factory=list, description="Story bible: every character, used verbatim.")
    sets: list["SetSpec"] = Field(default_factory=list, description="Story bible: the locations scenes refer to by id.")
    part: int = Field(1, ge=1, description="Which part of a multi-part story this is.")
    parts: int = Field(1, ge=1, description="How many parts the story has; only the last part must resolve it.")


class CharacterSpec(BaseModel):
    name: str
    skin: str = "#F2C7A5"
    hair: str = "#2B1B17"
    hair_style: Literal["short", "long", "spiky", "bun", "bald", "curly", "locs", "swoop"] = "short"  # locs, swoop: music style only
    outfit: str = "#5B5BF7"
    accent: str = "#FFD166"
    eye: str = "#1D1D2B"
    body: Literal["round", "tall", "small"] = "round"
    accessory: Literal["none", "glasses", "cap", "headphones", "crown", "bow", "shako", "lab_coat", "hard_hat", "backpack", "beanie", "chain", "cowboy_hat"] = "none"
    species: Literal["human", "robot", "blob", "cat"] = "human"
    face: Literal["classic", "dots", "beard"] = "classic"  # "dots": storybook look, black dot eyes
    outfit_type: OutfitType = "tee"
    role: str = ""
    personality: str = ""
    # Blocky film rig (studio.film); empty colour = derive from outfit/accent.
    shirt: str = ""
    pants: str = ""
    shoes: str = ""
    head: Literal["block", "round"] = "block"
    # Film characters (studio.film.blender.toon): things worn, so a look can change as the story moves on.
    wear: list[Literal["scarf", "glasses", "headphones", "backpack", "hood", "stripes", "tired", "chain"]] = Field(default_factory=list)
    long_sleeves: bool = False

    @field_validator("outfit_type", mode="before")
    @classmethod
    def _outfit(cls, v):
        return _or(v, OutfitType, "tee")


class SetSpec(BaseModel):
    id: str
    kind: SetKind = "apartment"
    wall: str = ""
    floor: str = ""
    accent: str = ""
    time: TimeOfDay = "night"
    props: list[Prop] = Field(default_factory=list)

    @field_validator("kind", mode="before")
    @classmethod
    def _kind(cls, v):
        return _or(v, SetKind, "apartment")

    @field_validator("time", mode="before")
    @classmethod
    def _time(cls, v):
        return _or(v, TimeOfDay, "night")

    @field_validator("props", mode="before")
    @classmethod
    def _props(cls, v):
        return _known(v, Prop)


class BrandKit(BaseModel):
    name: str = "Studio"
    handle: str = "@yourhandle"
    primary: str = "#7C5CFF"
    secondary: str = "#00D1B2"
    accent: str = "#FFD166"
    dark: str = "#0E0E1A"
    light: str = "#F7F7FB"
    font_heading: str = "Inter-ExtraBold"
    font_body: str = "Inter-SemiBold"
    caption_style: Literal["pop", "karaoke", "boxed"] = "pop"


class WordTiming(BaseModel):
    word: str
    start: float
    end: float


class SceneTiming(BaseModel):
    index: int
    start: float
    end: float
    audio_path: str
    words: list[WordTiming]


class QAReport(BaseModel):
    passed: bool
    checks: list[dict]
    warnings: list[str] = Field(default_factory=list)


Script.model_rebuild()
