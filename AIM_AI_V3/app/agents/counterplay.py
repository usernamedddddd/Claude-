"""Counterplay and matchup hints derived only from ability tags and the status glossary.

Nothing here states game numbers or agent-specific mechanics beyond what each ability's
description already says. Advice is general player behaviour per effect type and is
labelled "derived" in the UI. Users add their own matchup notes on top.
"""
from __future__ import annotations

# General ways to play around each effect type.
COUNTER_TIPS = {
    "blind": "Turn away or break line of sight before it pops; listen for the throw and hold a closer angle.",
    "concuss": "Back off behind cover and wait it out; avoid taking duels while concussed.",
    "decay": "Leave the area quickly; heal if your team can, and avoid trading at low health.",
    "deafen": "Lean on visual information and teammate calls while sound is cut.",
    "detain": "Stay outside the marked radius or destroy the device if the description says it can be destroyed.",
    "hinder": "Don't commit through the area; wait for it to end or go another way.",
    "nearsight": "Hold close angles and fall back until your vision returns.",
    "reveal": "Expect to be pushed or shot: reposition right after being revealed.",
    "slow": "Avoid walking through the field; jump spots and wide swings become predictable.",
    "suppress": "Have a gun-only plan: abilities are off while suppressed.",
    "vulnerable": "You take more damage: avoid fights until it wears off.",
    "displacement": "Stay away from walls, edges and teammates when it lands near you.",
    "smoke": "Don't dry-peek through it; use information utility or wait for it to fade.",
    "wall": "Expect the site to be split; watch the side you can still see and play for trades.",
    "trap": "Clear likely trap spots with utility or gunfire before walking in.",
    "teleport": "Expect sudden repositions: check the teleport destination and listen for activation.",
    "recon": "Stay out of its line of sight, or destroy it where the description says it can be destroyed.",
    "damage": "Leave the damage zone; don't hold a position inside it.",
    "heal": "Commit damage quickly; healed targets can come back into the fight.",
    "revive": "Clear the body area and keep an eye on revived players.",
    "anti-utility": "Throw utility after its window ends, or bait it out with cheap abilities first.",
}

ANSWERS = {  # tag on the answering ability -> what it answers (all from the glossary/descriptions)
    "suppress": "can suppress (switch off) abilities of affected players",
    "anti-utility": "can destroy qualifying utility that enters its radius",
}


def counterplay(agent: dict, agents: dict) -> list[dict]:
    """Per ability: its tags with general counter tips."""
    out = []
    for ab in agent["abilities"]:
        tips = [(t, COUNTER_TIPS[t]) for t in ab.get("tactical_tags", []) if t in COUNTER_TIPS]
        if tips:
            out.append({"ability": ab["name"], "key": ab["key"], "tips": tips})
    return out


def answering_abilities(agents: dict, exclude: str | None = None) -> dict[str, list[str]]:
    """Abilities across the roster whose tags answer utility in general."""
    found: dict[str, list[str]] = {}
    for a in agents.values():
        if a["id"] == exclude:
            continue
        for ab in a["abilities"]:
            for tag in ab.get("tactical_tags", []):
                if tag in ANSWERS:
                    found.setdefault(tag, []).append(f"{a['name']} – {ab['name']}")
    return found


def matchup(a: dict, b: dict) -> dict:
    """Derived interactions between two agents' kits (both directions)."""
    def side(x: dict, y: dict) -> list[str]:
        lines = []
        y_util = [ab["name"] for ab in y["abilities"] if ab["slot"] != "passive"]
        for ab in x["abilities"]:
            for tag in ab.get("tactical_tags", []):
                if tag in ANSWERS and y_util:
                    lines.append(f"{x['name']}'s {ab['name']} {ANSWERS[tag]} — relevant to "
                                 f"{y['name']}'s {', '.join(y_util[:3])}.")
        return list(dict.fromkeys(lines))

    def effects(x: dict) -> list[str]:
        return sorted({t for ab in x["abilities"] for t in ab.get("tactical_tags", []) if t in COUNTER_TIPS})

    return {"a_answers_b": side(a, b), "b_answers_a": side(b, a),
            "play_around_b": [(t, COUNTER_TIPS[t]) for t in effects(b)],
            "play_around_a": [(t, COUNTER_TIPS[t]) for t in effects(a)]}


def matchup_ref(a_id: str, b_id: str) -> str:
    """Notes key for 'A vs B' (directional: your agent first)."""
    return f"{a_id}>{b_id}"
