"""Agent 3 — Scriptwriter, Agent 4 — Art Director."""
from __future__ import annotations

import hashlib
import random
import time

from ..models import BrandKit, CharacterSpec, Script, SetSpec
from ..render.cinematic import SETS as ENV_SETS
from .base import Agent
from .offline import offline_script

# Every video tells one complete story, whatever the format. Shared with the Clip Factory page and its worker.
STORY_ARC = """Story arc (every format, facts and lists included):
1. Hook: a question, conflict or surprising claim within 2 seconds. No greeting.
2. Setup: who or what, where and when, in one or two scenes.
3. Rising action: 2-4 beats that build on each other; each one raises the stakes or deepens the mystery.
4. Turn: a reveal, twist or the key insight.
5. Payoff: answer the hook's question directly and show why it matters.
6. Outro: a short callback to the hook, then the follow call to action (layout "outro").
Scenes connect with cause and effect ("so", "but", "then"), never as a loose list of facts.
Keep the same characters and a consistent world from start to end; no loose ends."""

SCRIPT_SYSTEM = """You are the head writer of an animated TikTok channel. You write 45-65 second vertical videos
(110-160 spoken words, every format) that each tell one complete story and maximise retention:
""" + STORY_ARC + """
- Every scene adds new information or a twist; every open loop is closed before the outro.
- Short spoken sentences (<= 16 words). Natural, conversational, energetic.
- 9 to 16 scenes. The last scene is the call to action with layout "outro".
- Visual hook: scene 1 has at most 12 spoken words, starts mid-action and shows the conflict (shot close or establishing,
  camera push_in or shake, sfx impact or riser); never a greeting or a plain title card.
- Every story has a real ending: the last story scene before the outro resolves it with the final reveal or twist and
  says what happened to the main character. Never stop on a cliffhanger, "to be continued", "part 2" or an unanswered question.
- Only when a story truly cannot fit in 65 seconds, split it into parts (at most 3): set part and parts on each script.
  Every part is its own 45-65 second video with a hook; a non-final part ends on a cliffhanger and its outro says the
  next part is coming; the last part resolves everything as above. The title and caption say "Part N".
- on_screen_text is a punchy headline of at most 7 words (may be empty for pure dialogue scenes).
- Choose layout per scene: title (big statement), list_item (countdowns; set list_number), fact_card (a key fact),
  quote (motivational line), dialogue (two characters talking; set speaker), character (host talks), outro.
- Pick expression/action/camera/effect/transition that match the emotion of each beat; vary the camera.
- Use effect to add motion that fits the beat (rain for sad or tense scenes, embers for danger, sparkles for wins, dust in old rooms, stars at night); change the environment when the story moves so the background keeps changing.
- environment = where this beat happens, matching the story: street (city street at night), bedroom, office (desk and screens), creepy (dark hallway, for horror), space (Moon/space), ocean (beach/sea), desert, forest, mountain, snow, castle (medieval), history (old town/bridge), night (city at night), city, nature (countryside), lab, room (indoors), abstract (plaza). Change it when the story moves.
- Only state facts you are highly confident are true; prefer well-established facts and soften uncertain ones.
- Never imitate real creators, use copyrighted characters or lyrics, or depict real private people.
- Variety: no two scenes in a row may share the same layout AND environment; alternate wide shots (character, dialogue) with
  cinematic shots (stat, counter, clock, phone, closeup, title), never use the same cinematic shot twice in a row, and use at least
  2 sets, 3 shot types and 4 different layouts per video. Every video must feel new: a different premise, hook style, twist,
  opening line, opening environment and side characters from the channel's recent videos.
- Story bible (required). cast = every character in this story, invented for it (protagonist first; "You" in second-person stories),
  at most 6: name, role, personality, outfit_type (tee, hoodie, suit, dress, uniform, jacket), outfit and accent colours (#RRGGBB),
  hair_style, body (round, tall, small), accessory. Fit the look to the role (a nurse in a uniform, a lawyer in a suit) and make every
  cast member look different from the others. sets = 2-5 locations the story visits: id, kind (apartment, bedroom, restaurant, school,
  office, mall, street, parking_lot, car_interior, police_station, hospital, creepy, skyline, house, outdoor, space), optional wall,
  floor and accent colours (#RRGGBB), time (day, dusk, night, neon) and props (phone, laptop, door, window, bed, desk, table, car,
  shelf, lamp, money, documents, keys, backpack, food, tv, plant).
- Direct every scene: set (a sets id), shot (establishing when the story arrives somewhere, wide, medium, close for reactions and
  reveals, ots for conversations), props (what is in hand or in focus; it must be in that set's props), sfx (0-2 of footsteps, door,
  phone, impact, riser, whoosh, silence, only where the story makes the sound; silence drops the music for a beat before a reveal)
  and transition (cut, whip, zoom, slide_up, flash, fade, door, focus, match; door when someone enters, match between two moments
  of the same thing, focus for a memory or a realisation). speaker is always a cast name ("" for the narrator); dialogue scenes show
  the speaker with the last other character who spoke. Keep environment as the nearest fallback for older renderers.
- story_time scripts are clearly fictional first-person stories written by you (do not reuse real Reddit posts).
- reddit_story format: an ORIGINAL first-person story written by you in the style of a popular subreddit (AITA, TIFU, petty or pro revenge,
  malicious compliance, entitled people, relationship or roommate drama, workplace stories, creepy encounters). Never copy, paraphrase or retell a
  real post, and never use real usernames, real private people or identifiable places.
  Open with the conflict in one line ("My sister banned me from her wedding over a cake."), escalate with specific, believable details,
  land a satisfying turn, and end with a verdict question to the viewer ("So... am I the jerk?"). Use phone, closeup and dialogue shots.
horror format: an ORIGINAL horror story (NoSleep style): ordinary setting, one rule or strange detail, slow escalation, a final line that
  reframes everything. Dread over gore: no graphic violence, no self-harm, no real tragedies, places or people.
  Use the creepy set kind or a night set for the scariest beats, camera "shake" or "push_in", and close shots for reactions.
Both are fiction: say so in the caption (e.g. "Fictional story.") and use the tags storytime and fiction.
- Cinematic shots (use one every 2-3 scenes to carry the story; on_screen_text parts are split by "|"):
  stat "5 MINUTES|INSIDE|5 YEARS|OUTSIDE" (big|small|big|small, the 2nd pair is optional), counter "BALANCE|$3,000,000|03:00" (label|amount|sub),
  clock "06:00", phone "MOM|Where have you been?" (sender|message), closeup (the speaker's face, huge; expression matters), title "ONE MINUTE|ONE MILLION DOLLARS".
  In character/dialogue scenes on_screen_text is the small running number on the wall screen (e.g. "$5,000,000") or empty.
- what_if format: a second-person "what if" story ("You wake up in a room...").
  One simple rule or offer, a running counter or clock that escalates, temptations and warnings, then a twist that reframes everything
  (a hidden cost, time passing differently, a catch in the rules). End on a question to the viewer ("Would you stay?") before the follow CTA.
  The narrator speaks; the protagonist is "You" (the host). Recurring props (the clock, the door, the screen) return at the end.
- caption: <= 150 characters, no hashtags. hashtags: 4-6, lowercase, no '#'.
- image_prompt: only for scenes that clearly benefit from a detailed background illustration; otherwise ''."""


class Scriptwriter(Agent):
    name = "scriptwriter"
    title = "Scriptwriter"
    description = "Writes the hook, scenes, dialogue and call to action as a structured script."

    def execute(self, project_id=None, **_):
        p = self.db.get("projects", project_id)
        concept = self.db.get("concepts", p["concept_id"]) if p.get("concept_id") else {
            "title": p["title"], "format": p["format"], "niche": p["niche"], "hook": "", "angle": ""}
        ArtDirector(self.ctx).ensure_identity(p["account_id"])  # characters must exist before writing dialogue
        chars = [c["name"] for c in self.db.query("SELECT name FROM characters WHERE account_id=? ORDER BY id", (p["account_id"],))]
        acct = self.db.get("accounts", p["account_id"]) or {}
        handle = (acct.get("brand") or {}).get("handle") or acct.get("handle") or "@yourhandle"
        if self.ctx.llm:
            prompt = (
                f"Concept title: {concept['title']}\nFormat: {concept['format']}\nNiche: {concept.get('niche')}\n"
                f"Hook idea: {concept.get('hook')}\nAngle / payoff: {concept.get('angle')}\n"
                f"Recurring characters (use these exact names; the first is the host): {', '.join(chars) or 'Host'}\n"
                f"Channel handle for the CTA: {handle}\nWrite the full script."
            )
            script = self.ctx.llm.structured(SCRIPT_SYSTEM, prompt, Script, effort="medium", project_id=project_id)
            source = "claude"
        else:
            script = offline_script(concept, chars, handle)
            source = "offline"
            from .offline import match_topic
            if p.get("concept_id") and concept.get("score", 1) == 0 and not match_topic(concept["title"] + " " + (concept.get("hook") or "")):
                self.log("Offline writer has no facts for this custom topic; set ANTHROPIC_API_KEY for original scripts.",
                         "warning", project_id)
        script = self._normalise(script, chars)
        self.db.update("projects", project_id, script=script.model_dump(), title=script.title,
                       caption=script.caption, hashtags=script.hashtags)
        return {"scenes": len(script.scenes), "source": source, "words": sum(len(s.narration.split()) for s in script.scenes)}

    @staticmethod
    def _normalise(script: Script, chars: list[str]) -> Script:
        # Story characters ("Mom", "The Boss") are kept and cast; only the cast size is capped.
        chars = [c.name for c in script.cast] or chars  # a story bible brings its own cast
        cast = list(dict.fromkeys(chars + [s.speaker.strip() for s in script.scenes if s.speaker.strip()]))
        keep = set(cast[:len(chars) + MAX_EXTRA_CAST])
        for s in script.scenes:
            s.speaker = s.speaker.strip()
            if s.speaker and s.speaker not in keep:
                s.speaker = chars[0] if chars else ""
        if script.scenes and script.scenes[-1].layout != "outro":
            script.scenes[-1].layout = "outro"
        script.hashtags = [h.lstrip("#").replace(" ", "").lower() for h in script.hashtags][:6]
        script.caption = script.caption[:150]
        return repair_bible(script)


def repair_bible(script: Script) -> Script:
    """Close continuity gaps in a story bible: every speaker is cast, every scene's set exists, every scene prop is in its set."""
    if not (script.cast or script.sets):
        return script  # an old script: nothing to repair
    names = {c.name for c in script.cast}
    for s in script.scenes:
        if s.speaker and s.speaker not in names:
            script.cast.append(cast_spec(s.speaker))
            names.add(s.speaker)
    sets = {x.id: x for x in script.sets}
    for s in script.scenes:
        if s.set not in sets:
            sid = s.set or f"env_{s.environment}"
            if sid not in sets:
                sets[sid] = SetSpec(id=sid, kind=ENV_SETS.get(s.environment, "apartment"))
                script.sets.append(sets[sid])
            s.set = sid
        for p in s.props:
            if p not in sets[s.set].props:
                sets[s.set].props.append(p)
    return script


PALETTES = [
    ("#7C5CFF", "#00D1B2", "#FFD166"), ("#FF5D8F", "#3A86FF", "#FFBE0B"), ("#06D6A0", "#118AB2", "#FFD166"),
    ("#F72585", "#4CC9F0", "#FEE440"), ("#FB5607", "#8338EC", "#FFBE0B"),
]
MAX_EXTRA_CAST = 4
CAST_OUTFITS = ["#D98BB8", "#E07A5F", "#81B29A", "#F2CC8F", "#6D597A", "#3D5A80", "#B56576", "#90BE6D", "#577590", "#C9ADA7"]
FEMME_HINTS = ("mom", "mother", "sister", "girl", "woman", "wife", "grandma", "aunt", "lady", "queen", "she", "her", "mrs", "ms ", "miss")


def cast_spec(name: str) -> CharacterSpec:
    """A stable look for a story character, derived from its name: same name, same character, every video."""
    h = int(hashlib.sha1(name.lower().encode()).hexdigest()[:8], 16)
    low = name.lower()
    femme = any(k in low for k in FEMME_HINTS)
    hair = ["long", "bun"][h % 2] if femme else ["short", "spiky", "curly", "short"][h % 4]
    acc = ["none", "none", "glasses", "cap", "headphones"][(h >> 4) % 5] if not femme else ["none", "glasses", "bow"][(h >> 4) % 3]
    if any(k in low for k in ("grand", "old")):
        acc = "glasses"
        hair = "bun" if femme else "bald"
    body = "small" if any(k in low for k in ("kid", "child", "son", "daughter", "boy", "girl", "baby")) else ["round", "tall", "round"][(h >> 8) % 3]
    return CharacterSpec(name=name, outfit=CAST_OUTFITS[(h >> 12) % len(CAST_OUTFITS)], hair_style=hair, accessory=acc, body=body)


# Storybook soldiers: round heads, dot eyes, tall shako hats (pairs with the "world3d" art style).
HOST_POOL = [
    dict(name="Captain Pip", face="dots", accessory="shako", outfit="#C8102E", accent="#F2C14E", hair="#3B2A20", body="small"),
    dict(name="Sergeant Bram", face="dots", accessory="shako", outfit="#1F4E9C", accent="#F2C14E", hair="#2B1B17",
         body="small", skin="#D9A07A"),
    dict(name="Corporal Wren", face="dots", accessory="shako", outfit="#2E6B3A", accent="#E9E2C8", hair="#6B3E26", body="small"),
]
SIDEKICK_POOL = [
    dict(name="Private Tuck", face="dots", accessory="shako", outfit="#1F4E9C", accent="#E9E2C8", hair="#1E1E1E", body="small",
         skin="#C98E6B"),
    dict(name="Drummer Moss", face="dots", accessory="shako", outfit="#C8102E", accent="#E9E2C8", hair="#8A5A2B", body="small"),
]


STATIC_CARDS = {"title", "fact_card", "quote", "stat", "counter", "list_item"}


class ArtDirector(Agent):
    name = "art_director"
    title = "Art Director"
    description = "Owns the brand kit and recurring characters; turns the script into a storyboard."

    def ensure_identity(self, account_id: int) -> tuple[BrandKit, list[CharacterSpec]]:
        acct = self.db.get("accounts", account_id)
        rnd = random.Random(int(hashlib.sha1(acct["name"].encode()).hexdigest()[:8], 16))
        brand = acct.get("brand") or {}
        if not brand.get("primary"):
            p, s, a = rnd.choice(PALETTES)
            brand = BrandKit(name=acct["name"], handle=acct.get("handle") or f"@{acct['name'].lower().replace(' ', '')}",
                             primary=p, secondary=s, accent=a).model_dump()
            self.db.update("accounts", account_id, brand=brand)
        rows = self.db.query("SELECT * FROM characters WHERE account_id=? ORDER BY id", (account_id,))
        if not rows:
            for spec in (rnd.choice(HOST_POOL), rnd.choice(SIDEKICK_POOL)):
                cs = CharacterSpec(**spec)
                self.db.insert("characters", account_id=account_id, name=cs.name, spec=cs.model_dump(), created_at=time.time())
            rows = self.db.query("SELECT * FROM characters WHERE account_id=? ORDER BY id", (account_id,))
        return BrandKit(**brand), [CharacterSpec(**r["spec"]) for r in rows]

    def execute(self, project_id=None, **_):
        p = self.db.get("projects", project_id)
        brand, chars = self.ensure_identity(p["account_id"])
        script = repair_bible(Script(**p["script"]))
        if script.cast:  # the story's own cast replaces the channel's recurring characters
            chars = list(script.cast)
        known = {c.name for c in chars}
        for name in dict.fromkeys(s.speaker for s in script.scenes if s.speaker):
            if name not in known:  # cast the story's own characters
                chars.append(cast_spec(name))
                known.add(name)
        boards = []
        for i, s in enumerate(script.scenes):
            # keep the opening scene visually loud and the camera varied
            if i == 0 and s.camera == "static":
                s.camera = "push_in"
            if i == 0 and s.layout in STATIC_CARDS:  # a text card loses viewers in the first second: open on a face
                s.layout = "character"
                s.shot = "close" if s.shot == "auto" else s.shot
            prev = script.scenes[i - 1] if i else None
            same_place = (s.set, s.environment, s.shot) == (prev.set, prev.environment, prev.shot) if prev else False
            if prev and s.layout == prev.layout and same_place and s.layout in ("character", "dialogue"):
                s.layout = "closeup"  # never two identical wide shots in a row
            if i > 0 and s.camera == script.scenes[i - 1].camera and s.camera != "shake":
                s.camera = {"zoom_in": "pan_right", "pan_right": "zoom_out", "zoom_out": "pan_left"}.get(s.camera, "zoom_in")
            boards.append({
                "index": i, "layout": s.layout, "speaker": s.speaker or chars[0].name, "environment": s.environment,
                "camera": s.camera, "effect": s.effect, "transition": s.transition if i else "cut",
                "expression": s.expression, "action": s.action, "text": s.on_screen_text,
                "use_ai_image": bool(s.image_prompt) and bool(self.ctx.settings.image_provider),
            })
            s.transition = boards[-1]["transition"]
        self.db.update("projects", project_id, script=script.model_dump(),
                       storyboard={"brand": brand.model_dump(), "characters": [c.model_dump() for c in chars],
                                   "host": chars[0].name, "scenes": boards, "music_mood": script.music_mood})
        return {"scenes": len(boards), "host": chars[0].name, "palette": brand.primary}
