import random
from datetime import date, datetime, timedelta

import pytest

from app.ai_coach.llm import LLMError, OllamaClient
from app.missions.service import level_for_xp, xp_for_level
from tests.test_database import play


def test_analytics_real_data(ctx):
    a = ctx.analytics
    assert a.summary()["sessions"] == 0
    sid1, r1 = play(ctx, seed=1)
    sid2, _ = play(ctx, seed=2)
    s = a.summary()
    assert s["sessions"] == 2 and s["avg_accuracy"] == pytest.approx(r1["accuracy"])
    assert a.heatmap().sum() == 20
    assert a.daily_series("accuracy")[0][1] == pytest.approx(r1["accuracy"])
    cmp = a.compare(sid1, sid2)
    assert cmp["accuracy"]["delta"] == 0
    rep = a.report("week")
    assert rep["current"]["sessions"] == 2 and rep["previous"]["sessions"] == 0
    assert a.personal_records()["flick"]["best_accuracy"] == r1["accuracy"]
    assert a.streak() == 1
    with pytest.raises(ValueError):
        a.daily_series("id; DROP TABLE x")


def test_streak_counts_consecutive_days(ctx):
    today = date.today()
    for d in (0, 1, 2, 4):
        play(ctx, started_at=(datetime.now() - timedelta(days=d)).isoformat(timespec="seconds"))
    assert ctx.analytics.streak(today) == 3


def test_coach_offline(ctx):
    assert "No training data" in ctx.coach.recommendations()[0]
    for i in range(3):
        play(ctx, seed=i)  # 75% accuracy with 2.5r misses
    ws = ctx.coach.weaknesses()
    assert ws, "expected a weakness from 75% flick accuracy with misses"
    plan = ctx.coach.daily_plan()
    assert len(plan) == 5 and plan[0]["exercise"] == "reaction"
    ans, src = ctx.coach.ask("What should I train today?")
    assert src == "offline" and "plan" in ans.lower()
    ans, _ = ctx.coach.ask("Tell me about Viper")
    assert "Toxic Screen" in ans
    assert len(ctx.coach.history()) == 4


def test_coach_survives_missing_llm(ctx):
    ctx.coach.ai_config = {"llm_enabled": True, "endpoint": "http://127.0.0.1:9", "model": "x",
                           "timeout_s": 1}
    ans, src = ctx.coach.ask("my weaknesses?")
    assert src == "offline" and "not used" in ans


def test_llm_local_only():
    with pytest.raises(LLMError):
        OllamaClient("http://example.com:11434", "m")
    OllamaClient("http://example.com:11434", "m", allow_remote=True)
    assert not OllamaClient("http://127.0.0.1:9", "m", timeout_s=1).available()


def test_levels():
    assert xp_for_level(1) == 0
    assert level_for_xp(0) == (1, 0, 100)
    assert level_for_xp(100)[0] == 2
    assert level_for_xp(299)[0] == 2 and level_for_xp(300)[0] == 3


def test_missions_and_xp(ctx):
    pr = ctx.progression
    ms = pr.missions()
    assert len(ms) == 5 and ms == pr.missions()  # stable for the day
    assert pr.missions(date(2030, 1, 1))[0]["date"] == "2030-01-01"
    target = ms[0]["target"]
    for i in range(int(target)):
        _, res = play(ctx, seed=i)
        out = pr.on_session(res)
    assert ms[0]["title"] in out["missions_completed"]
    assert "First Steps" in pr.unlocked() or "first_session" in pr.unlocked()
    assert pr.total_xp() >= 20 * target + ms[0]["xp"]


def test_quizzes_are_answerable(ctx):
    pr = ctx.progression
    rng = random.Random(0)
    for kind in ("agent", "map"):
        for _ in range(40):
            q = pr.quiz_question(kind, rng)
            assert q["answer"] in q["choices"]
            assert len(set(q["choices"])) == len(q["choices"])
    for _ in range(3):
        pr.on_quiz("agent", True)
    m = [x for x in pr.missions() if x["kind"] == "quiz_agent"][0]
    assert m["completed_at"]


def test_model_errors_are_readable(ctx):
    ctx.coach.ai_config = {"llm_enabled": True, "endpoint": "http://127.0.0.1:9", "model": "x",
                           "timeout_s": 1}
    ans, _ = ctx.coach.ask("hi")
    first = ans.splitlines()[0]
    assert first.lower().count("unavailable") <= 1 and "urlopen" not in first and "Errno" not in first
    assert "127.0.0.1:9" in first


def test_import_non_json_is_readable(ctx, tmp_path):
    bad = tmp_path / "x.json"
    bad.write_bytes(b"\xff\xfe not json")
    with pytest.raises(ValueError) as e:
        ctx.db.import_json(bad)
    assert "not a valid" in str(e.value)
    with pytest.raises(ValueError) as e:
        ctx.strategies.import_file(bad)
    assert "not a valid" in str(e.value)


def test_best_score_and_history_per_difficulty(ctx):
    from app.aim_engine.world import SCENARIOS, WorldSession
    a = ctx.analytics
    assert a.best_score("w_grid", 5) is None and a.score_history("w_grid", 5) == []
    for diff, kills, gap in ((5, 3, 600), (5, 6, 300), (9, 10, 200)):  # gap = ms per kill
        s = WorldSession(SCENARIOS["w_grid"], 1.0, 1.0, seed=kills, duration_ms=10000)
        for i in range(kills):
            s.tick(gap * (i + 1))
            t = s.targets[0]
            s.look(t.yaw - s.view_yaw, -(t.pitch - s.view_pitch))
            s.click()
        r = s.result()
        a.record_session(r, s.events, diff)
    hist = a.score_history("w_grid", 5)
    assert len(hist) == 2 and hist[1] > hist[0]
    assert a.best_score("w_grid", 5) == max(hist)
    assert a.best_score("w_grid", 9) > a.best_score("w_grid", 5)
