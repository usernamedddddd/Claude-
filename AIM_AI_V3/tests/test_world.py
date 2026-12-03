import pytest

from app.aim_engine.world import SCENARIOS, WorldSession, exercise_name, scaled


def aim_at(s, t):
    s.look((t.yaw - s.view_yaw) / s.deg_per_count, -(t.pitch - s.view_pitch) / s.deg_per_count)


def test_turn_matches_game_sensitivity():
    s = WorldSession(SCENARIOS["w_wide"], 0.4, 0.07, seed=1)
    s.look(360 / (0.4 * 0.07), 0)          # one full cm/360 worth of counts
    assert s.view_yaw == pytest.approx(360)


def test_grid_keeps_three_targets_on_free_cells():
    s = WorldSession(SCENARIOS["w_grid"], 0.4, 0.07, seed=2)
    for i in range(30):
        s.tick(100 * (i + 1))
        cells = [t.cell for t in s.targets]
        assert len(cells) == 3 and len(set(cells)) == 3
        last = s.targets[0].cell
        aim_at(s, s.targets[0])
        assert s.click().hit
        assert last not in [t.cell for t in s.targets]  # killed cell not reused at once
    r = s.result()
    assert r["hits"] == 30 and r["accuracy"] == 100 and r["score"] > 0


def test_click_miss_and_overshoot():
    s = WorldSession(SCENARIOS["w_wide"], 1.0, 1.0, seed=3)
    t = s.target
    s.look(t.yaw * 1.5 if abs(t.yaw) > 2 else t.yaw + 5, -(t.pitch - s.view_pitch))
    ev = s.click()
    assert not ev.hit and ev.miss_kind in ("over", "under")
    assert s.result()["accuracy"] == 0


def test_tracking_requires_hold_fire_and_hp_kills():
    s = WorldSession(SCENARIOS["w_switch_track"], 1.0, 1.0, seed=4)
    assert s.click() is None                  # clicks don't score in tracking
    t = 0
    for _ in range(50):                       # aimed but not firing: nothing counts
        t += 10
        aim_at(s, s.targets[0])
        s.tick(t)
    assert s.firing_ms == 0
    s.fire(True)
    while s.kills < 2 and t < 10000:
        t += 10
        aim_at(s, s.targets[0])
        s.tick(t)
    r = s.result()
    assert s.kills == 2 and r["tracking_pct"] > 90 and r["avg_reaction_ms"] is not None


def test_strafing_stays_in_bounds_and_reflex_expires():
    sc = SCENARIOS["w_reactive"]
    s = WorldSession(sc, 1.0, 1.0, seed=5, duration_ms=8000)
    t = 0
    while not s.finished:
        t += 16
        s.tick(t)
        for tg in s.targets:
            assert abs(tg.yaw) <= sc.yaw_range + 1e-9 and abs(tg.pitch) <= sc.pitch_range + 1e-9
    r = WorldSession(SCENARIOS["w_reflex"], 1.0, 1.0, seed=6, duration_ms=6000)
    assert r.visible() == [] or r.targets[0].visible_at == 0
    t = 0
    while not r.finished:
        t += 20
        r.tick(t)
    assert r.expired >= 2 and r.result()["accuracy"] == 0


def test_scaling_and_names():
    base = SCENARIOS["w_switch_track"]
    assert scaled(base, 1).radius > base.radius > scaled(base, 10).radius
    assert scaled(base, 10).hp_ms > base.hp_ms
    assert exercise_name("w_grid") == "Wall Grid" and exercise_name("flick") == "Flick"
    assert exercise_name("custom:Mine") == "Mine"
    with pytest.raises(ValueError):
        WorldSession(base, 0, 0.07)
