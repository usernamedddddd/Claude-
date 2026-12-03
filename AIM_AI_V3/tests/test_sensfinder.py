import math

import pytest

from app.aim_engine.camera import CameraSession, angle_between, vertical_fov
from app.aim_engine.sensfinder import SensFinder
from app.aim_engine.sensitivity import GAME_YAW


def test_counts_turn_exactly_like_a_game():
    s = CameraSession(0.5, GAME_YAW["valorant"], seed=1)
    counts_per_360 = 360 / (0.5 * 0.07)
    s.look(counts_per_360, 0)
    assert s.view_yaw == pytest.approx(360)
    s.look(0, -1e9)
    assert s.view_pitch == 89  # clamped


def test_hit_by_turning_onto_target():
    s = CameraSession(0.4, 0.07, seed=2)
    s.tick(300)
    t = s.target
    s.look((t.yaw - s.view_yaw) / s.deg_per_count, -(t.pitch - s.view_pitch) / s.deg_per_count)
    ev = s.click()
    assert ev.hit and ev.reaction_ms == pytest.approx(300)
    assert s.target is not t


def test_overshoot_detected_in_angle_space():
    s = CameraSession(1.0, 1.0, seed=3)
    t = s.target
    s.look(t.yaw * 1.5, 0)  # 50 % past the target horizontally
    s.view_pitch = t.pitch
    ev = s.click()
    assert not ev.hit and ev.miss_kind == "over"


def test_projection_centre_and_edge():
    s = CameraSession(1.0, 1.0, hfov=90, seed=4)
    assert s.project(0, 0, 1000, 600) == pytest.approx((500, 300))
    x, _ = s.project(45, 0, 1000, 600)  # half hFOV lands on the screen edge
    assert x == pytest.approx(1000)
    assert s.project(180, 0, 1000, 600) is None
    assert vertical_fov(90, 1600, 900) < 90
    assert angle_between((0, 0), (90, 0)) == pytest.approx(90)


def test_score_rewards_speed_and_accuracy():
    from app.aim_engine.camera import score
    assert score(10, 10, [], 10000) > score(10, 20, [], 10000)
    assert score(20, 20, [], 10000) > score(10, 10, [], 10000)


def test_finder_converges_on_true_optimum():
    """Simulated player whose score peaks at 0.437; the finder must land within its precision."""
    best = 0.437
    f = SensFinder(0.40, rounds=10, trials_per_side=2)
    assert f.order == ["low", "high", "high", "low"]
    while not f.done:
        while not f.round_ready:
            _side, sens = f.current()
            f.record(100 - abs(math.log(sens / best)) * 50)
        f.decide()
    assert f.precision < 0.4 * 0.001  # better than ±0.1 %
    assert abs(f.estimate - best) <= f.precision + 0.0005
    assert f.total_trials == 40


def test_override_and_validation():
    f = SensFinder(1.0, rounds=2, trials_per_side=1)
    f.record(10)   # low
    f.record(5)    # high
    assert f.suggested_winner() == "low"
    r = f.decide(override="high")
    assert r.overridden and f.lo == pytest.approx(math.sqrt(0.5 * 1.5))
    with pytest.raises(RuntimeError):
        f.decide()
    for bad in ({"base": 0}, {"base": 1, "rounds": 0}, {"base": 1, "spread": 1.2}):
        with pytest.raises(ValueError):
            SensFinder(**bad)


def test_finder_progress_roundtrip():
    import json
    f = SensFinder(0.4, rounds=6, trials_per_side=2)
    for score in (10, 12, 11, 9):
        f.record(score)
    f.decide()
    f.record(5)
    saved = json.loads(json.dumps(f.to_dict()))
    g = SensFinder.from_dict(saved)
    assert (g.lo, g.hi, g._trial, len(g.history)) == (f.lo, f.hi, f._trial, 1)
    assert g.current() == f.current()
    bad = dict(saved, lo=0.5, hi=0.1)
    with pytest.raises(ValueError):
        SensFinder.from_dict(bad)
