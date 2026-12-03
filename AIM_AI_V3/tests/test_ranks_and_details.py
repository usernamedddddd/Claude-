import json

import pytest

from app.aim_engine import ranks
from app.aim_engine.world import SCENARIOS, Scenario3D, WorldSession, scenario_from_dict, validate3d


def test_rank_from_own_history():
    assert ranks.rank(50, [1, 2, 3])["tier"] == "Unranked"
    assert ranks.rank(50, [1, 2, 3])["needed"] == 2
    hist = [10, 20, 30, 40, 50, 60, 70, 80, 90, 100]
    assert ranks.rank(5, hist)["tier"] == "Bronze"
    assert ranks.rank(35, hist)["tier"] == "Silver"
    assert ranks.rank(65, hist)["tier"] == "Gold"
    assert ranks.rank(85, hist)["tier"] == "Platinum"
    assert ranks.rank(95, hist)["tier"] == "Diamond"
    assert ranks.rank(101, hist)["tier"] == "Master"
    th = ranks.thresholds(hist)
    assert [n for n, _ in th] == ["Silver", "Gold", "Platinum", "Diamond", "Master"]
    assert [v for _, v in th] == sorted(v for _, v in th)


def aim_at(s, t):
    s.look((t.yaw - s.view_yaw) / s.deg_per_count, -(t.pitch - s.view_pitch) / s.deg_per_count)


def test_flick_breakdown_by_distance():
    s = WorldSession(SCENARIOS["w_wide"], 1.0, 1.0, seed=3)
    t = 0
    for _ in range(12):
        t += 400
        s.tick(t)
        aim_at(s, s.targets[0])
        s.click()
    d = s.result()["details"]["flick_ttk_by_distance"]
    assert sum(b["kills"] for b in d.values()) == 12
    assert all(b["avg_ttk_ms"] > 0 for b in d.values())


def test_tracking_after_turn_breakdown():
    s = WorldSession(SCENARIOS["w_reactive"], 1.0, 1.0, seed=4, duration_ms=8000)
    s.fire(True)
    t = 0
    while not s.finished:
        t += 10
        s.tick(t)
        tg = s.visible()[0]
        if not (s._last_turn <= t < s._last_turn + 300):   # bot only tracks when no turn just happened
            aim_at(s, tg)
    d = s.result()["details"]
    assert d["on_target_steady_pct"] > d["on_target_after_turn_pct"]
    assert len(d["error_per_second_deg"]) >= 7


def test_custom_3d_scenario_roundtrip_and_validation():
    base = SCENARIOS["w_smooth"].to_dict()
    data = json.loads(json.dumps(dict(base, name="My Track", key="whatever")))
    sc = scenario_from_dict(data)
    assert sc.key == "c3d:My Track" and sc.strafe_ms == tuple(base["strafe_ms"])
    WorldSession(sc, 1.0, 1.0, seed=1).tick(100)
    for bad in ({"radius": 50}, {"kind": "aimbot"}, {"strafe_ms": [900, 100]}, {"name": " "}, {"targets": 0}):
        with pytest.raises(ValueError):
            scenario_from_dict(dict(data, **bad))
    with pytest.raises(ValueError):
        scenario_from_dict({"name": "x"})
    validate3d(Scenario3D("c3d:x", "x", "click", "d"))


def test_custom_3d_storage_and_files(ctx, tmp_path):
    from dataclasses import replace
    sc = replace(SCENARIOS["w_grid"], key="c3d:Big Grid", name="Big Grid", radius=3.0)
    ctx.playbook.save_scenario3d(sc)
    assert [s.name for s in ctx.playbook.scenarios3d()] == ["Big Grid"]
    assert ctx.playbook.scenarios() == []            # 2D list is not polluted by 3D rows
    f = tmp_path / "big.aimscenario.json"
    ctx.playbook.export_scenario3d(sc, f)
    back = ctx.playbook.read_scenario3d(f)
    assert back.radius == 3.0 and back.key == "c3d:Big Grid"
    f.write_text('{"type": "lineup"}')
    with pytest.raises(ValueError):
        ctx.playbook.read_scenario3d(f)


def test_coach_reads_3d_details(ctx):
    for _ in range(3):
        r = {"exercise": "w_reactive", "duration_s": 60, "shots": 100, "hits": 70, "accuracy": 70,
             "avg_reaction_ms": None, "score": 500, "overshoot_pct": None, "undershoot_pct": None,
             "consistency": None, "tracking_pct": 70}
        ctx.analytics.record_session(r, [], 5, settings={"details": {
            "on_target_after_turn_pct": 40, "on_target_steady_pct": 80,
            "flick_ttk_by_distance": {"short (<10°)": {"kills": 5, "avg_ttk_ms": 300},
                                      "long (>25°)": {"kills": 5, "avg_ttk_ms": 900}}}})
    issues = {w["issue"] for w in ctx.coach.weaknesses()}
    assert {"turns", "long_flicks"} <= issues
    assert ctx.coach.daily_plan()                   # plan still builds with the new issue types
