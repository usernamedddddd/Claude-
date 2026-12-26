"""Short way to write FilmScripts: see films/src/*.py. Each writes films/<slug>.json when run from tiktok_studio."""
import json
from pathlib import Path

from studio.film.models import FilmScript

YOU = dict(name="You", skin="#EDEDED", shirt="#EDEDED", pants="#E2E2E2", shoes="#D8D8D8", hair_style="bald")


def shot(s: str) -> dict:
    """"set|Name,action,expression,look_at;Name2...|type,move,subject|lighting|effect,effect|monster" (last two optional)."""
    st, ch, cam, light, *rest = s.split("|")
    chars = []
    for c in filter(None, ch.split(";")):
        name, action, expr, look = (c.split(",") + ["", "", ""])[:4]
        chars.append(dict(name=name, action=action or "idle", expression=expr or "neutral", look_at=look))
    kind, move, subject = (cam.split(",") + [""])[:3]
    return dict(set=st, characters=chars, camera=dict(type=kind, move=move, subject=subject), lighting=light,
                effects=rest[0].split(",") if rest and rest[0] else [], monster=rest[1] if len(rest) > 1 else "")


def film(slug: str, lines: list, sets: dict, monsters=(), style="lowpoly", **meta) -> FilmScript:
    """lines: (narration, [emphasis words], [sfx], [shot strings]); sets: {id: kind}."""
    rows = [dict(narration=n, emphasis=e, sfx=x, shots=[shot(s) for s in ss]) for n, e, x, ss in lines]
    f = FilmScript(style=style, lines=rows, sets=[dict(id=i, kind=k) for i, k in sets.items()], monsters=list(monsters), **meta)
    Path(f"films/{slug}.json").write_text(json.dumps(f.model_dump(), indent=1, ensure_ascii=False))
    print(slug, sum(len(r["narration"].split()) for r in rows), "words", sum(len(r["shots"]) for r in rows), "shots")
    return f
