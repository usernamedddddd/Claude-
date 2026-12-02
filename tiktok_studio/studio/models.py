"""Structured data the agents exchange. Every agent reads and writes these shapes."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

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
Transition = Literal["cut", "whip", "zoom", "slide_up", "flash", "fade"]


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


class CharacterSpec(BaseModel):
    name: str
    skin: str = "#F2C7A5"
    hair: str = "#2B1B17"
    hair_style: Literal["short", "long", "spiky", "bun", "bald", "curly"] = "short"
    outfit: str = "#5B5BF7"
    accent: str = "#FFD166"
    eye: str = "#1D1D2B"
    body: Literal["round", "tall", "small"] = "round"
    accessory: Literal["none", "glasses", "cap", "headphones", "crown", "bow", "shako"] = "none"
    species: Literal["human", "robot", "blob", "cat"] = "human"
    face: Literal["classic", "dots"] = "classic"  # "dots": storybook look, black dot eyes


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
