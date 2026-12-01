"""Adapt a map's community playbook to the team the user is actually playing.

Pure logic: compares the user's agents with the sourced comps, suggests swaps,
and sorts the playbook tips by whether the user's team can run them. Nothing
here invents strategy; it only filters and re-orders sourced items.
"""
from __future__ import annotations

import re

from app.maps.knowledge import PLAYBOOK_SECTIONS
from app.strategies.repo import composition_warnings, role_balance


def _mentions(text: str, name: str) -> bool:
    return re.search(rf"(?<![\w/]){re.escape(name)}(?![\w/])", text, re.IGNORECASE) is not None


def validate_team(team: list[str], agents: dict) -> list[str]:
    picked = [t for t in team if t]
    if len(picked) > 5:
        raise ValueError("a team has at most five agents")
    if len(picked) != len(set(picked)):
        raise ValueError("an agent can only be picked once")
    unknown = [t for t in picked if t.lower().replace("/", "") not in agents]
    if unknown:
        raise ValueError(f"unknown agents: {', '.join(unknown)}")
    return picked


def adapt(team: list[str], map_data: dict, agents: dict) -> dict:
    team = validate_team(team, agents)
    by_name = {a["name"]: a for a in agents.values()}
    role_of = {n: a["role"] for n, a in by_name.items()}
    pb = map_data.get("playbook") or {}
    comps = pb.get("comps", [])

    matches = []
    for comp in comps:
        overlap = [a for a in comp["agents"] if a in team]
        missing = [a for a in comp["agents"] if a not in team]
        extra = [a for a in team if a not in comp["agents"]]
        matches.append({"comp": comp, "overlap": overlap, "missing": missing, "extra": extra,
                        "swaps": _swaps(missing, extra, role_of)})
    matches.sort(key=lambda m: -len(m["overlap"]))

    # map fit: how many sourced comps each of your agents appears in
    fit = {a: sum(a in c["agents"] for c in comps) for a in team}
    popular = {}
    for c in comps:
        for a in c["agents"]:
            if a not in team:
                popular[a] = popular.get(a, 0) + 1

    yours, general, needs = [], [], []
    names = list(by_name)
    for key, title in PLAYBOOK_SECTIONS:
        for item in pb.get(key, []):
            mentioned = [n for n in names if _mentions(item["text"], n)]
            entry = {**item, "section": title, "agents": mentioned}
            if not mentioned:
                general.append(entry)
            elif any(n in team for n in mentioned):
                yours.append(entry)
            else:
                needs.append(entry)

    return {
        "team": team,
        "roles": role_balance([{"agent": a} for a in team], agents),
        "warnings": composition_warnings([{"agent": a} for a in team], agents),
        "best": matches[0] if matches else None,
        "matches": matches,
        "fit": fit,
        "popular_missing": sorted(popular.items(), key=lambda kv: -kv[1]),
        "tips_for_team": yours,
        "tips_general": general,
        "tips_need_other_agents": needs,
    }


def _swaps(missing: list[str], extra: list[str], role_of: dict) -> list[dict]:
    """Pair each comp agent you lack with one of your off-comp agents, same role first."""
    out, free = [], list(extra)
    for want in missing:
        same = [e for e in free if role_of.get(e) == role_of.get(want)]
        pick = (same or free or [None])[0]
        if pick:
            free.remove(pick)
        out.append({"replace": pick, "with": want, "same_role": bool(same),
                    "role": role_of.get(want)})
    return out


def to_markdown(result: dict, map_name: str) -> str:
    lines = [f"# {map_name}: plan for {', '.join(result['team']) or 'no team set'}", ""]
    r = result["roles"]
    lines.append("Roles: " + ", ".join(f"{k} {v}" for k, v in r.items()))
    lines += [f"- ⚠ {w}" for w in result["warnings"]]
    best = result["best"]
    if best:
        c = best["comp"]
        lines += ["", f"## Closest sourced comp ({len(best['overlap'])}/5 shared)",
                  f"{', '.join(c['agents'])} — {c['label']} ({c['source']})"]
        for s in best["swaps"]:
            lines.append(f"- Swap {s['replace'] or '(open slot)'} → {s['with']}"
                         + (" (same role)" if s["same_role"] else f" (brings {'an' if (s['role'] or 'x')[0] in 'AEIOU' else 'a'} {s['role']})"))
    for title, key in (("Tips your team can run", "tips_for_team"),
                       ("General tips", "tips_general"),
                       ("Tips that need agents you don't have", "tips_need_other_agents")):
        items = result[key]
        if items:
            lines += ["", f"## {title}"]
            lines += [f"- [{i['section']}] {i['text']} ({i['source']})" for i in items]
    return "\n".join(lines) + "\n"
