import pytest

from app.strategies.adapter import adapt, to_markdown, validate_team


def test_adapt_bind_team(ctx):
    k = ctx.knowledge
    team = ["Jett", "Brimstone", "Sova", "Cypher", "Raze"]
    r = adapt(team, k.maps["bind"], k.agents)
    assert r["roles"] == {"Duelist": 2, "Controller": 1, "Initiator": 1, "Sentinel": 1}
    best = r["best"]
    assert len(best["overlap"]) >= 3
    # every agent the best comp needs is paired with one of ours, same role preferred
    assert len(best["swaps"]) == len(best["missing"])
    for s in best["swaps"]:
        assert s["replace"] in team
    sova_swap = [s for s in best["swaps"] if s["replace"] == "Sova"]
    if sova_swap:
        assert sova_swap[0]["same_role"]
    # tips are partitioned with no item lost
    total = sum(len(v) for kk, v in k.maps["bind"]["playbook"].items() if kk != "comps")
    assert len(r["tips_for_team"]) + len(r["tips_general"]) + len(r["tips_need_other_agents"]) == total
    assert any("Brimstone" in t["text"] for t in r["tips_for_team"])
    assert all(not any(a in team for a in t["agents"]) for t in r["tips_need_other_agents"])
    assert r["fit"]["Brimstone"] >= 3
    md = to_markdown(r, "Bind")
    assert "Closest sourced comp" in md and "Swap" in md


def test_partial_team_and_kayo_matching(ctx):
    k = ctx.knowledge
    r = adapt(["KAY/O", "Omen"], k.maps["ascent"], k.agents)
    assert any(len(m["overlap"]) == 2 for m in r["matches"])
    # open slots are filled with "None" replacements
    assert any(s["replace"] is None for s in r["best"]["swaps"])


def test_team_validation(ctx):
    a = ctx.knowledge.agents
    with pytest.raises(ValueError):
        validate_team(["Jett", "Jett"], a)
    with pytest.raises(ValueError):
        validate_team(["Nobody"], a)
    with pytest.raises(ValueError):
        validate_team(["Jett", "Raze", "Omen", "Sova", "Sage", "Viper"], a)
    assert validate_team(["Jett", "", None], a) == ["Jett"]
