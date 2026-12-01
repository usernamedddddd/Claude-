"""Offline content bank and template writer.

Used when no Claude API key is configured, so the whole pipeline still runs end to
end. Facts here are well-established and phrased conservatively. With a Claude key,
the LLM writers replace this for original, trend-driven scripts.
"""
from __future__ import annotations

import hashlib
import random
import re

from ..models import Concept, Scene, Script

BANK: dict[str, list[dict]] = {
    "science facts": [
        {"topic": "Octopuses", "fact": "An octopus has three hearts and blue blood.", "detail": "Two hearts pump blood to the gills, and the third pumps it to the rest of the body.", "env": "ocean"},
        {"topic": "Honey", "fact": "Honey can stay edible for thousands of years.", "detail": "Its low water content and natural acidity make it very hard for bacteria to survive.", "env": "history"},
        {"topic": "Bananas", "fact": "Bananas are slightly radioactive.", "detail": "They contain potassium-40, but you would need to eat millions at once for it to matter.", "env": "lab"},
        {"topic": "Lightning", "fact": "A lightning bolt is about five times hotter than the surface of the Sun.", "detail": "It can reach roughly thirty thousand kelvin for a split second.", "env": "city"},
        {"topic": "Your body", "fact": "Your stomach gets a new lining every few days.", "detail": "Cells are replaced constantly so the acid does not digest you.", "env": "lab"},
        {"topic": "Sharks", "fact": "Sharks existed before trees.", "detail": "Sharks appear in the fossil record over four hundred million years ago, before the first trees.", "env": "ocean"},
    ],
    "space": [
        {"topic": "Venus", "fact": "A day on Venus is longer than its year.", "detail": "Venus spins so slowly that one rotation takes longer than one orbit around the Sun.", "env": "space"},
        {"topic": "Neutron stars", "fact": "A teaspoon of neutron star would weigh billions of tons.", "detail": "Its matter is packed so tightly that atoms are crushed together.", "env": "space"},
        {"topic": "Footprints", "fact": "The footprints on the Moon could last for millions of years.", "detail": "There is no wind or rain on the Moon to wipe them away.", "env": "space"},
        {"topic": "Sunlight", "fact": "The sunlight you see is about eight minutes old.", "detail": "Light needs around eight minutes to travel from the Sun to Earth.", "env": "space"},
    ],
    "history mysteries": [
        {"topic": "Cleopatra", "fact": "Cleopatra lived closer in time to the Moon landing than to the building of the Great Pyramid.", "detail": "The Great Pyramid was already over two thousand years old in her lifetime.", "env": "history"},
        {"topic": "Oxford", "fact": "Oxford University is older than the Aztec Empire.", "detail": "Teaching at Oxford began around 1096, while Tenochtitlan was founded in 1325.", "env": "history"},
        {"topic": "Napoleon", "fact": "Napoleon was not actually short.", "detail": "He was around average height for his time; the myth came partly from unit confusion and propaganda.", "env": "history"},
        {"topic": "Vikings", "fact": "Viking helmets almost certainly did not have horns.", "detail": "The horned look was popularised by nineteenth century costume designers.", "env": "history"},
    ],
    "productivity": [
        {"topic": "Two-minute rule", "fact": "If a task takes less than two minutes, do it right now.", "detail": "Small tasks pile up and cost more mental energy than doing them.", "env": "room"},
        {"topic": "Time blocking", "fact": "Scheduling focused blocks beats endless to-do lists.", "detail": "Giving a task a fixed time slot makes you far more likely to start it.", "env": "room"},
        {"topic": "Phone distance", "fact": "Just having your phone in sight can pull your focus.", "detail": "Put it in another room during deep work and notice the difference.", "env": "room"},
        {"topic": "Eat the frog", "fact": "Do your hardest task first.", "detail": "Your willpower is usually strongest early in the day.", "env": "city"},
    ],
    "animals": [
        {"topic": "Cows", "fact": "Cows have best friends.", "detail": "Studies found cows show lower stress when kept with a preferred companion.", "env": "nature"},
        {"topic": "Sea otters", "fact": "Sea otters hold hands while they sleep.", "detail": "It keeps them from drifting apart on the water.", "env": "ocean"},
        {"topic": "Crows", "fact": "Crows can recognise human faces.", "detail": "They remember people who threatened them and warn other crows.", "env": "city"},
        {"topic": "Wombats", "fact": "Wombats produce cube-shaped poop.", "detail": "Their intestines have sections of different stiffness that shape it.", "env": "nature"},
    ],
    "motivation": [
        {"topic": "One percent", "fact": "Getting one percent better each day adds up fast.", "detail": "Small improvements compound, just like interest.", "env": "nature"},
        {"topic": "Starting", "fact": "You do not need motivation to start, starting creates motivation.", "detail": "Action comes first, and the feeling follows.", "env": "desert"},
        {"topic": "Failure", "fact": "Every expert was once a beginner who refused to quit.", "detail": "The difference is not talent, it is repetition.", "env": "city"},
    ],
}
NICHE_ALIASES = {"science": "science facts", "history": "history mysteries", "motivational": "motivation", "facts": "science facts"}

HOOKS = [
    "You won't believe this about {topic}.",
    "Nobody told you this about {topic}.",
    "Here's something weird about {topic}.",
    "Stop scrolling. This fact about {topic} is wild.",
    "Wait until you hear this about {topic}.",
]


def niche_bank(niche: str) -> list[dict]:
    key = NICHE_ALIASES.get(niche.lower(), niche.lower())
    if key in BANK:
        return BANK[key]
    for k, v in BANK.items():
        if any(w in key for w in k.split()):
            return v
    return BANK["science facts"]


def _rnd(*parts) -> random.Random:
    return random.Random(int(hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:8], 16))


def offline_concepts(niches: list[str], formats: list[str], used_titles: set[str], n: int, seed: str = "") -> list[Concept]:
    out: list[Concept] = []
    pool = []
    for niche in niches:
        for item in niche_bank(niche):
            pool.append((niche, item))
    rnd = _rnd("concepts", seed, len(used_titles))
    rnd.shuffle(pool)
    motivation = [("motivation", it) for it in BANK["motivation"]]
    rnd.shuffle(motivation)
    i = 0
    for k in range(len(pool) + len(motivation)):
        if len(out) >= n:
            break
        fmt = formats[i % len(formats)] if formats else "facts"
        if fmt == "motivational" and motivation:
            niche, item = motivation.pop()
        elif pool:
            niche, item = pool.pop()
        else:
            break
        title = _title_for(fmt, item, niche)
        if title.lower() in used_titles:
            continue
        hook = rnd.choice(HOOKS).format(topic=item["topic"].lower() if fmt != "top_list" else niche)
        out.append(Concept(title=title, format=fmt, niche=niche, hook=hook, angle=item["fact"]))
        used_titles.add(title.lower())
        i += 1
    return out


def _title_for(fmt, item, niche):
    if fmt == "top_list":
        return f"Top 3 {niche.removesuffix(' facts')} facts that sound fake"
    if fmt == "motivational":
        return f"{item['topic']}: the mindset shift"
    if fmt in ("animated_story", "story_time", "cartoon", "comedy", "character"):
        return f"The day I learned about {item['topic'].lower()}"
    return f"The truth about {item['topic'].lower()}"


def match_topic(text: str) -> tuple[str, dict] | None:
    """Find the bank entry whose topic best matches free text (used for user-supplied titles)."""
    words = {w.rstrip("s") for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 3}
    best, hits = None, 0
    for niche, items in BANK.items():
        for it in items:
            topic = {w.rstrip("s") for w in re.findall(r"[a-z]+", (it["topic"] + " " + it["fact"]).lower()) if len(w) > 3}
            h = len(words & topic) + (2 if it["topic"].lower().rstrip("s") in text.lower() else 0)
            if h > hits:
                best, hits = (niche, it), h
    return best


def offline_script(concept: dict, characters: list[str], handle: str) -> Script:
    fmt, niche = concept["format"], concept.get("niche", "science facts")
    bank = niche_bank(niche)
    rnd = _rnd("script", concept["title"])
    host = characters[0] if characters else "Host"
    side = characters[1] if len(characters) > 1 else host
    item = next((b for b in bank if b["fact"] == concept.get("angle")), None)
    if item is None:
        m = match_topic(" ".join([concept["title"], concept.get("hook") or "", concept.get("angle") or ""]))
        if m:
            niche, item = m
            bank = niche_bank(niche) if item in niche_bank(niche) else BANK[niche]
            if item in bank:
                bank = [item] + [b for b in bank if b is not item]
        else:
            item = rnd.choice(bank)
    env = item.get("env", "abstract")
    hook = concept.get("hook") or HOOKS[0].format(topic=item["topic"].lower())
    scenes: list[Scene] = [Scene(narration=hook, on_screen_text=_short(hook), layout="title", expression="excited",
                                 action="point", environment=env, camera="push_in", effect="sparkles", transition="cut",
                                 emphasis_words=[item["topic"].split()[0]])]
    if fmt == "top_list":
        picks = [item] + rnd.sample([b for b in bank if b is not item], k=min(2, len(bank) - 1))
        picks = picks[::-1]  # the matched / strongest fact lands at #1
        for n, p in zip(range(len(picks), 0, -1), picks):
            scenes.append(Scene(narration=f"Number {n}. {p['fact']}", on_screen_text=_short(p["fact"]), layout="list_item",
                                list_number=n, expression="surprised" if n == 1 else "excited", action="point",
                                environment=p.get("env", env), camera=rnd.choice(["zoom_in", "pan_left", "pan_right"]),
                                effect="sparkles" if n == 1 else "none", transition="whip"))
            scenes.append(Scene(narration=p["detail"], on_screen_text="", layout="character", expression="happy",
                                action="talk", environment=p.get("env", env), camera="zoom_out", transition="zoom"))
    elif fmt in ("animated_story", "story_time", "cartoon", "comedy", "character"):
        scenes += [
            Scene(narration=f"So, {side}, did you know this?", speaker=host, layout="dialogue", expression="smug", action="talk",
                  environment=env, camera="pan_right", transition="whip"),
            Scene(narration="Know what?", speaker=side, layout="dialogue", expression="thinking", action="shrug",
                  environment=env, camera="pan_left", transition="cut"),
            Scene(narration=item["fact"], speaker=host, on_screen_text=_short(item["fact"]), layout="dialogue",
                  expression="excited", action="point", environment=env, camera="zoom_in", effect="sparkles", transition="flash"),
            Scene(narration="No way. That can't be real.", speaker=side, layout="dialogue", expression="surprised", action="facepalm",
                  environment=env, camera="shake", transition="cut"),
            Scene(narration=item["detail"], speaker=host, layout="fact_card", on_screen_text=_short(item["detail"], 9),
                  expression="happy", action="talk", environment=env, camera="zoom_out", transition="slide_up"),
        ]
    elif fmt == "motivational":
        scenes += [
            Scene(narration=item["fact"], on_screen_text=_short(item["fact"]), layout="quote", expression="smug", action="talk",
                  environment=env, camera="tilt_up", effect="embers", transition="fade"),
            Scene(narration=item["detail"], layout="character", expression="happy", action="point", environment=env,
                  camera="push_in", effect="dust", transition="fade"),
            Scene(narration="So start today. Not tomorrow. Today.", on_screen_text="START TODAY", layout="title",
                  expression="excited", action="celebrate", environment=env, camera="zoom_in", effect="sparkles", transition="flash"),
        ]
    else:  # facts / educational / trending
        scenes += [
            Scene(narration=item["fact"], on_screen_text=_short(item["fact"]), layout="fact_card", expression="surprised",
                  action="talk", environment=env, camera="zoom_in", effect="sparkles", transition="whip"),
            Scene(narration="Here's why.", on_screen_text="HERE'S WHY", layout="character", expression="thinking", action="shrug",
                  environment=env, camera="shake", transition="zoom"),
            Scene(narration=item["detail"], layout="character", on_screen_text=_short(item["detail"], 5), expression="happy",
                  action="talk", environment=env, camera="pan_right", effect="dust", transition="slide_up"),
        ]
    cta = f"Follow {handle} for a new one every day."
    scenes.append(Scene(narration=cta, on_screen_text="FOLLOW FOR MORE", layout="outro", expression="happy", action="wave",
                        environment="abstract", camera="zoom_in", effect="confetti", transition="flash"))
    tags = [niche.replace(" ", ""), item["topic"].replace(" ", "").lower(), "learnontiktok", "didyouknow", "fyp"]
    return Script(title=concept["title"], format=fmt, hook=hook, scenes=scenes, cta=cta,
                  caption=f"{item['fact']} 🤯", hashtags=tags[:6],
                  music_mood={"motivational": "emotional", "top_list": "upbeat", "comedy": "funny"}.get(fmt, "upbeat" if env != "history" else "mysterious"),
                  characters=[host, side] if side != host else [host])


def _short(text: str, n: int = 6) -> str:
    words = text.replace(",", "").replace(".", "").split()
    return " ".join(words[:n]) + ("…" if len(words) > n else "")
