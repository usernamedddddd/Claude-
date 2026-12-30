"""Film script: a story as narration lines, each shown by 1-4 directed shots (trust boundary)."""
from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, Field, model_validator

from ..models import CharacterSpec

ShotType = Literal["wide", "medium", "close", "extreme_close", "over_shoulder", "low_angle", "aerial", "pov", "insert"]
CameraMove = Literal["hold", "push_in", "pull_out", "dolly", "orbit", "track", "tilt_reveal", "crash_zoom", "shake"]
LightingPreset = Literal["night_blue", "warm_interior", "lab_white", "alarm_red", "golden_hour", "horror_dark", "portal_glow"]
Effect = Literal["fog", "light_pillars", "portal", "glowing_eyes", "sparks", "smoke", "explosion", "shake", "aura", "energy_beam",
                 "rain", "confetti", "money", "dust"]  # this row: music style only
FilmAction = Literal["idle", "walk", "run", "talk", "point", "look_around", "recoil", "fall", "sleep", "type", "carried", "fly", "power",
                     "hips", "sing", "rap", "faders", "headphones", "sad", "sit", "phone", "reach", "unmask", "cover", "celebrate", "dance"]  # music style only
FilmExpression = Literal["neutral", "happy", "scared", "shocked", "angry", "sad", "sleeping", "glowing", "smug"]
SetKind = Literal["bedroom", "apartment", "corridor", "lab", "control_room", "silo", "street", "town_night", "plain",
                  "studio", "stage", "penthouse", "vinyl", "dream"]  # this row: music style only
HERO = ("record", "split", "tape", "heart", "broken", "bin", "ring", "mask", "paper", "question", "big")  # cartoon/src/music.ts


class CharInShot(BaseModel):
    name: str
    action: FilmAction = "idle"
    expression: FilmExpression = "neutral"
    look_at: str = ""
    look: str = ""  # a key of FilmScript.looks[name]: outfit and details at this point of the story
    behind: bool = False  # stands a few metres behind the others


class CameraSpec(BaseModel):
    type: ShotType = "medium"
    move: CameraMove = "push_in"
    subject: str = Field("", description="Character name, monster id or prop name; '' = set centre.")


class Shot(BaseModel):
    set: str
    characters: list[CharInShot] = Field(default_factory=list)
    camera: CameraSpec = Field(default_factory=CameraSpec)
    lighting: LightingPreset = "warm_interior"
    effects: list[Effect] = Field(default_factory=list)
    beat: Literal["", "hold", "reveal", "slow_mo"] = ""
    monster: str = ""
    hero: str = ""  # music only: a 3D thing that carries the story, "tape: MONSTER / 2014"
    card: str = ""  # drama only: a close-up instead of a scene, "paper|phone|screen: heading / line / !STAMP"


class Line(BaseModel):
    narration: str = Field(min_length=1)
    claim: Literal["fact", "theory", "take"] = "fact"  # music: theory = critics or fans say so, take = our own reading; both are labelled on screen
    speaker: str = ""  # a cast member with an entry in FilmScript.voices; "" = the narrator
    shots: list[Shot] = Field(min_length=1, max_length=4)
    emphasis: list[str] = Field(default_factory=list)
    sfx: list[str] = Field(default_factory=list)


class FilmSet(BaseModel):
    id: str
    kind: SetKind
    palette: list[str] = Field(default_factory=list)
    props: list[str] = Field(default_factory=list)


class Monster(BaseModel):
    id: str
    kind: Literal["giant", "crawler", "shadow", "eyes"]
    color: str = "#3a2a20"
    glow: str = "#ffb020"
    scale: float = Field(1.0, gt=0, le=20)


class FilmScript(BaseModel):
    title: str
    series_id: str = ""
    part: int = Field(1, ge=1)
    parts: int = Field(1, ge=1)
    hook: str
    cast: list[CharacterSpec]
    looks: dict[str, dict[str, dict]] = Field(default_factory=dict)  # name -> look -> CharacterSpec fields it changes
    sets: list[FilmSet] = Field(min_length=1)
    monsters: list[Monster] = Field(default_factory=list)
    lines: list[Line] = Field(min_length=1)
    caption: str
    hashtags: list[str]
    music_mood: str = "mysterious"
    song: str = ""
    artist: str = ""
    sources: list[str] = Field(default_factory=list)  # music: where every fact comes from, at least two
    voices: dict[str, str] = Field(default_factory=dict)  # cast name -> Kokoro voice, for spoken lines
    style: Literal["blocky", "toon", "lowpoly", "cartoon", "drama", "music"] = "blocky"  # music: song breakdowns with 3D cartoon people (cartoon/src/music.ts), sources required; drama: the cartoon people in a 16:9 panel on a sunburst sheet, with spoken dialogue, up to 3 minutes; cartoon: flat inked people in a painted 3D world (cartoon/); lowpoly: faceted, full screen, 30 fps; toon: cel-shaded 16:9 panel in a torn-paper frame

    def dressed(self, name: str, look: str = "") -> CharacterSpec:
        """The character as they look at this point of the story."""
        base = next(c for c in self.cast if c.name == name).model_dump()
        return CharacterSpec(**base | (self.looks[name][look] if look else {}))

    @model_validator(mode="after")
    def _refs(self):
        if self.part > self.parts:
            raise ValueError(f"part {self.part} > parts {self.parts}")
        chars = {c.name for c in self.cast}
        if self.style == "music" and not (self.song and self.artist and len(set(self.sources)) >= 2):
            raise ValueError("a song breakdown needs song, artist and at least two sources")
        sets = {s.id for s in self.sets}
        mons = {m.id for m in self.monsters}
        for li, line in enumerate(self.lines):
            if line.speaker and (line.speaker not in chars or line.speaker not in self.voices):
                raise ValueError(f"line {li}: speaker '{line.speaker}' needs a cast entry and a voice")
            for si, shot in enumerate(line.shots):
                where = f"line {li} shot {si}"
                if shot.hero and (self.style != "music" or shot.hero.split(":")[0] not in HERO):
                    raise ValueError(f"{where}: unknown hero prop '{shot.hero}'")
                if shot.card and (self.style != "drama" or not re.match(r"(paper|phone|screen): .", shot.card)):
                    raise ValueError(f"{where}: a card needs style drama and 'paper|phone|screen: text'")
                if shot.set not in sets:
                    raise ValueError(f"{where}: unknown set '{shot.set}'")
                if shot.monster and shot.monster not in mons:
                    raise ValueError(f"{where}: unknown monster '{shot.monster}'")
                for c in shot.characters:
                    if c.name not in chars:
                        raise ValueError(f"{where}: unknown character '{c.name}'")
                    if c.look and c.look not in self.looks.get(c.name, {}):
                        raise ValueError(f"{where}: unknown look '{c.look}' for '{c.name}'")
                    if c.look_at and c.look_at not in chars | mons:
                        raise ValueError(f"{where}: unknown look_at '{c.look_at}'")
                subj = shot.camera.subject
                props = next(s.props for s in self.sets if s.id == shot.set)
                if subj and subj not in chars | mons | set(props):
                    raise ValueError(f"{where}: unknown camera subject '{subj}'")
        for name, looks in self.looks.items():
            for look, fields in looks.items():
                if name not in chars or not set(fields) <= set(CharacterSpec.model_fields) - {"name"}:
                    raise ValueError(f"look '{look}' of '{name}': unknown character or field")
                self.dressed(name, look)
        return self
