import math

import pytest

from app.aim_engine import metrics, sensitivity
from app.aim_engine.exercises import EXERCISES, ExerciseSpec, scaled, validate
from app.aim_engine.session import REACTION_TRIALS, AimSession


def test_cm360_roundtrip():
    cm = sensitivity.cm_per_360(800, 0.35)
    assert cm == pytest.approx(46.65, abs=0.05)
    assert sensitivity.sens_for_cm(cm, 800) == pytest.approx(0.35)
    assert sensitivity.convert(1.0, "valorant", "cs2") == pytest.approx(0.07 / 0.022)
    with pytest.raises(ValueError):
        sensitivity.cm_per_360(0, 1)


def test_scaling_monotonic():
    base = EXERCISES["moving"]
    easy, hard = scaled(base, 1), scaled(base, 10)
    assert easy.radius > base.radius > hard.radius
    assert easy.speed < hard.speed
    assert scaled(base, 5) == base
    for lvl in range(1, 11):
        for spec in EXERCISES.values():
            validate(scaled(spec, lvl))


def test_spec_validation():
    with pytest.raises(ValueError):
        ExerciseSpec.from_dict({"key": "x", "name": "x", "kind": "click", "description": "",
                                "radius": 0.9})


def test_flick_hits_and_misses():
    s = AimSession(EXERCISES["flick"], 1000, 800, seed=1)
    s.tick(400)
    t = s.targets[0]
    ev = s.click(t.x, t.y)
    assert ev.hit and ev.reaction_ms == pytest.approx(400)
    t = s.targets[0]
    miss = s.click(t.x + t.r * 3, t.y)
    assert not miss.hit and miss.miss_kind in ("over", "under")
    res = s.result()
    assert res["shots"] == 2 and res["hits"] == 1 and res["accuracy"] == 50


def test_overshoot_classification():
    assert metrics.classify_miss((0, 0), (10, 0), (13, 0)) == "over"
    assert metrics.classify_miss((0, 0), (10, 0), (7, 0)) == "under"


def test_consistency_and_heatmap():
    assert metrics.consistency([300, 300, 300]) == 100
    assert metrics.consistency([100, 500, 900]) < 50
    assert metrics.consistency([1, 2]) is None
    h = metrics.heatmap([(0, 0), (0.1, 0.1), (2, 2)])
    assert h.sum() == 3 and h.shape == (21, 21)


def test_tracking_time_on_target():
    s = AimSession(EXERCISES["tracking"], 1000, 800, seed=2, duration_ms=5000)
    t = 0
    while not s.finished:
        t += 16
        tgt = s.targets[0]
        s.move(tgt.x, tgt.y)   # perfect tracking before the tick
        s.tick(t)
    res = s.result()
    assert res["tracking_pct"] > 90
    assert res["shots"] > 10


def test_reaction_flow():
    s = AimSession(EXERCISES["reaction"], 800, 600, seed=3, duration_ms=120000)
    early = s.click(10, 10)
    assert early.miss_kind == "early"
    t = 0
    while not s.finished:
        t += 10
        s.tick(t)
        if s.reaction_state == "go" and t - s.go_at_ms >= 180:
            s.click(10, 10)
    res = s.result()
    assert s.trials == REACTION_TRIALS
    assert 180 <= res["avg_reaction_ms"] < 200


def test_moving_targets_expire_and_stay_in_bounds():
    s = AimSession(EXERCISES["moving"], 900, 600, seed=4, duration_ms=8000)
    t = 0
    while not s.finished:
        t += 16
        s.tick(t)
        for tg in s.targets:
            assert tg.r - 1e-6 <= tg.x <= 900 - tg.r + 1e-6
            assert tg.r - 1e-6 <= tg.y <= 600 - tg.r + 1e-6
    assert s.expired > 0
    assert len(s.targets) == EXERCISES["moving"].targets


def test_microflick_spawns_near_previous():
    s = AimSession(EXERCISES["microflick"], 1000, 1000, seed=5)
    for _ in range(20):
        t = s.targets[0]
        s.click(t.x, t.y)
        n = s.targets[0]
        assert math.hypot(n.x - t.x, n.y - t.y) <= 1000 * 0.12 * math.sqrt(2) + 1
