"""Short way to write FilmScripts: see films/src/*.py. Each writes films/<slug>.json when run from tiktok_studio.

CAST is the channel's returning cast. LOOKS is how each of them changes: pick the look that fits the moment, and let
clothes, hair and details follow the story (night clothes in bed, tired after a bad night, something kept from a friend)."""
import json
import re
from pathlib import Path

from studio.film.models import HERO, FilmScript

CAST = {c["name"]: c for c in (
    dict(name="You", skin="#A86B45", hair="#1E1410", hair_style="curly", shirt="#F2A93B", pants="#2C4A6E", shoes="#EDE8DE",
         accent="#D7263D", long_sleeves=True, wear=["scarf", "hood"]),  # the red scarf is the channel's mark
    dict(name="Mia", skin="#E8B48C", hair="#3A1E14", hair_style="long", shirt="#D94F70", pants="#2B3A55", shoes="#3B2A20",
         accent="#F4E3C1"),
    dict(name="Ben", skin="#7A4A2E", hair="#111111", hair_style="short", shirt="#E07A30", pants="#4A3A2A", shoes="#222222",
         accent="#2F6FB0", accessory="cap"),
    dict(name="Doctor", skin="#F0C9A8", hair="#5A3A22", hair_style="bun", pants="#3A4A66", accessory="lab_coat", body="tall",
         accent="#3FA7A0", wear=["glasses"]),
    dict(name="Nora", skin="#F0C9A8", hair="#D8D8D8", hair_style="bun", shirt="#7B5EA7", pants="#3A3A4A", shoes="#222222",
         accent="#F2C14E", long_sleeves=True, wear=["scarf"]),
    dict(name="Sam", skin="#C68E62", hair="#2A1A12", hair_style="curly", shirt="#2F9E6E", pants="#2B3A55", shoes="#3B2A20",
         accent="#3B6FD4", wear=["backpack"]),
    dict(name="Ava", skin="#A86B45", hair="#1E1410", hair_style="long", shirt="#3FA7A0", pants="#2C4A6E", shoes="#EDE8DE",
         accent="#D7263D", long_sleeves=True, wear=["scarf"]),  # your sister: same skin and hair, same red scarf
    dict(name="Other", skin="#A86B45", hair="#1E1410", hair_style="curly", shirt="#4B4F6B", pants="#23263A", shoes="#EDE8DE",
         accent="#15151C", long_sleeves=True, wear=["scarf", "hood"]))}  # the one who lives the days You sold: your face, a black scarf
_PJ = dict(accessory="none", long_sleeves=True, wear=["stripes"])
LOOKS = {
    "You": {
        "pj": _PJ | dict(shirt="#5E86C1", pants="#5E86C1", accent="#E9EEF7", shoes="#A86B45"),
        "worn": dict(shirt="#8A8478", pants="#4B4F58", hair_style="spiky", wear=["scarf", "hood", "tired"]),
        "dream": dict(shirt="#CFE3FF", pants="#8FB0E8", shoes="#CFE3FF", accent="#FF4D5E"),
        "guide": dict(shirt="#FFD766", pants="#3C6FB5", accent="#FF3B4E"),
        "marked": dict(accent="#15151C"),  # the scarf has gone dark: something came back with you
        "sharp": dict(shirt="#24385C", pants="#1C2536", hair_style="short", wear=["scarf", "glasses"]),
        "faded": dict(skin="#8E847E", hair="#3A3836", shirt="#A09A90", pants="#5C6068", shoes="#8E8B86"),  # only the scarf keeps its color
        "gray": dict(skin="#4A484C", hair="#1E1D20", shirt="#4E4C52", pants="#2C2C32", shoes="#3A393E"),
        "power": dict(eye="#9FE8FF", shirt="#FFE08A"),
        "free": dict(shirt="#F3EEE2", pants="#2C4A6E", wear=["hood"])},  # gave the scarf away
    "Mia": {
        "pj": _PJ | dict(shirt="#8ED1B8", pants="#8ED1B8", accent="#FFFFFF"),
        "worn": dict(shirt="#7E6A78", hair_style="bun", long_sleeves=True, wear=["tired"]),
        "gray": dict(skin="#8F8A88", hair="#3C3A3A", shirt="#77747A", pants="#44464C", shoes="#3A393C", accent="#A5A29E"),
        "after": dict(shirt="#2F8F83", pants="#5A4632", long_sleeves=True, wear=["scarf"])},
    "Ben": {
        "pj": _PJ | dict(shirt="#C9A0DC", pants="#C9A0DC", accent="#6B4C8A"),
        "worn": dict(shirt="#6E6258", accessory="none", wear=["tired"]),
        "after": dict(shirt="#F0E6D2", pants="#35506B", accessory="none", wear=["headphones"])},
    "Doctor": {"pj": _PJ | dict(shirt="#B8D8E8", pants="#B8D8E8", accent="#5C8FA8", hair_style="long")},
    "Nora": {
        "pj": _PJ | dict(shirt="#BFD9CF", pants="#BFD9CF", accent="#FFFFFF"),
        "shadow": dict(skin="#0B0B12", hair="#0B0B12", shirt="#0B0B12", pants="#0B0B12", shoes="#0B0B12", accent="#0B0B12",
                       eye="#EAF6FF", hair_style="long"),
        "fading": dict(skin="#6E6480", hair="#77728C", shirt="#33294A", pants="#1D1930", shoes="#14121F", accent="#8C7440",
                       eye="#EAF6FF", hair_style="long")},
    "Other": {"swapped": dict(shirt="#F2A93B", pants="#2C4A6E", accent="#D7263D")},  # now he has your clothes and your red scarf
    "Ava": {
        "shadow": dict(skin="#0B0B12", hair="#0B0B12", shirt="#0B0B12", pants="#0B0B12", shoes="#0B0B12", eye="#EAF6FF")},
    "Sam": {
        "cap": dict(shirt="#4FB3D9", accessory="cap", wear=[]),
        "after": dict(shirt="#2F9E6E", accent="#D7263D", wear=["scarf"])}}  # wearing the scarf You gave him


def shot(s: str) -> dict:
    """"set|Name:look,action,expression,look_at;^Name2...|type,move,subject|lighting|effect,effect|monster"

    ^ puts a character behind the others; look, effects and monster are optional.
    "set|[paper] heading / line / !STAMP" is a close-up of a paper, phone or screen (style="drama").
    style="music": the last field is a story prop instead of a monster, "...|dust|tape: MONSTER / 2014"."""
    if m := re.match(r"(\w+)\|\[(\w+)\] (.+)", s):
        return dict(set=m[1], card=f"{m[2]}: {m[3]}")
    st, ch, cam, light, *rest = s.split("|")
    chars = []
    for c in filter(None, ch.split(";")):
        who, action, expr, at = (c.split(",") + ["", "", ""])[:4]
        name, _, look = who.lstrip("^").partition(":")
        chars.append(dict(name=name, look=look, behind=who[0] == "^", action=action or "idle",
                          expression=expr or "neutral", look_at=at))
    kind, move, subject = (cam.split(",") + [""])[:3]
    return dict(set=st, characters=chars, camera=dict(type=kind, move=move, subject=subject), lighting=light,
                effects=rest[0].split(",") if rest and rest[0] else [],
                **{"hero" if len(rest) > 1 and rest[1].split(":")[0] in HERO else "monster": rest[1].replace(" / ", "/") if len(rest) > 1 else ""})


def film(slug: str, cast: list, lines: list, sets: dict, monsters=(), style="lowpoly", looks=None, **meta) -> FilmScript:
    """cast: names from CAST, or a full dict for a one-off character.
    A line "[theory] ..." or "[take] ..." gets a label on screen (style="music").
    A line "Ben: Hi." is spoken by Ben when ``voices`` has him.
    lines: (narration, [emphasis words], [sfx], [shot strings]); sets: {id: kind}, "street+car" for a set with a prop, "bedroom#7a5c8f" for another wall color."""
    said = lambda n: re.match(r"(\w+): (.+)", n) if n.partition(":")[0] in meta.get("voices", {}) else None  # noqa: E731
    tag = lambda n: re.match(r"\[(theory|take)\] (.+)", n)  # noqa: E731
    claims = [m[1] if (m := tag(n)) else "fact" for n, *_ in lines]
    lines = [((tag(n)[2] if tag(n) else n), *r) for n, *r in lines]
    rows = [dict(narration=m[2] if (m := said(n)) else n, speaker=m[1] if m else "", emphasis=e, sfx=x, shots=[shot(s) for s in ss], claim=c)
            for (n, e, x, ss), c in zip(lines, claims)]
    all_looks = LOOKS | (looks or {})
    people = [CAST[c] if isinstance(c, str) else c for c in cast]
    f = FilmScript(style=style, cast=people, looks={p["name"]: all_looks[p["name"]] for p in people if p["name"] in all_looks},
                   lines=rows, sets=[dict(id=i, kind=k.split("+")[0].split("#")[0], palette=["#" + c for c in k.split("+")[0].split("#")[1:]],
                                           props=k.split("+")[1:]) for i, k in sets.items()], monsters=list(monsters), **meta)
    Path(f"films/{slug}.json").write_text(json.dumps(f.model_dump(), indent=1, ensure_ascii=False))
    print(slug, sum(len(r["narration"].split()) for r in rows), "words", sum(len(r["shots"]) for r in rows), "shots")
    return f
