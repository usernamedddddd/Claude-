import random

import pytest

from app.agents.counterplay import COUNTER_TIPS, answering_abilities, counterplay, matchup, matchup_ref
from app.aim_engine.world import SCENARIOS, WorldSession
from app.gamesense.drills import MoverRound, ReconRound, SmokeScene, seg_circle_hit, summary
from app.gamesense.sounds import SoundLibrary


def test_recon_matching_is_order_independent():
    r = ReconRound([(0.2, 0.2), (0.8, 0.8), (0.5, 0.1)], 800)
    s = r.score([(0.81, 0.79), (0.5, 0.12), (0.21, 0.2)])
    assert s["found"] == 3 and s["accuracy"] == 100
    s = r.score([(0.2, 0.2)])
    assert s["found"] == 1 and s["guesses"] == 1
    for d in (1, 5, 10):
        g = ReconRound.generate(d, random.Random(d))
        assert 2 <= len(g.enemies) <= 5 and g.reveal_ms >= 400
    assert ReconRound.generate(10).reveal_ms < ReconRound.generate(1).reveal_ms


def test_smoke_geometry_and_greedy_benchmark():
    assert seg_circle_hit((0, 0.5), (1, 0.5), (0.5, 0.52), 0.05)
    assert not seg_circle_hit((0, 0.5), (1, 0.5), (0.5, 0.7), 0.05)
    sc = SmokeScene.generate(5, random.Random(3))
    best, cov = sc.greedy_best()
    assert len(best) == sc.smokes_allowed and 0 < cov <= 100
    assert sc.coverage([]) == 0
    assert cov >= sc.coverage([(0.5, 0.5)] * sc.smokes_allowed)


def test_mover_prediction():
    m = MoverRound((0.1, 0.5), (0.2, 0.0), 1000, 1000)
    assert m.answer == pytest.approx((0.5, 0.5))
    assert m.score((0.5, 0.5))["hit"] and m.score((0.9, 0.5))["points"] == 0
    for seed in range(30):
        g = MoverRound.generate(5, random.Random(seed))
        lo, hi = g.cover
        assert lo <= g.answer[0] <= hi                       # hidden the whole time


def test_flash_dodge_and_head_line():
    s = WorldSession(SCENARIOS["w_flash"], 1.0, 1.0, seed=1, duration_ms=20000)
    t = 0
    turned = False
    while not s.finished:
        t += 10
        s.tick(t)
        if s.visible() and not turned and s.flashes % 2 == 0:
            o = s.visible()[0]
            s.look(o.yaw + 180 - s.view_yaw, 0)   # turn fully away on every other orb
            turned = True
        if not s.visible():
            turned = False
    r = s.result()
    assert s.flashes >= 4 and 0 < s.dodges < s.flashes
    assert r["accuracy"] == pytest.approx(100 * s.dodges / s.flashes, abs=0.01)
    assert s.click() is None

    h = WorldSession(SCENARIOS["w_headline"], 1.0, 1.0, seed=2, duration_ms=10000)
    h.look(0, 10)            # crosshair 10° below the head line
    t = 0
    while not h.finished:
        t += 10
        h.tick(t)
        for tg in h.visible():
            assert tg.pitch == 0.0
    r = h.result()
    assert r["placement_err_deg"] == pytest.approx(10, abs=0.01)


def test_counterplay_and_matchups(ctx):
    k = ctx.knowledge
    cp = counterplay(k.agent_by_name("Breach"), k.agents)
    assert any(t == "blind" for row in cp for t, _ in row["tips"])
    ans = answering_abilities(k.agents)
    assert any("KAY/O" in x for x in ans["suppress"]) and any("Veto" in x for x in ans["anti-utility"])
    assert all("Veto" in x for x in ans["anti-utility"])  # only Interceptor destroys utility
    m = matchup(k.agent_by_name("KAY/O"), k.agent_by_name("Sova"))
    assert m["a_answers_b"] and all(t in COUNTER_TIPS for t, _ in m["play_around_b"])
    assert matchup_ref("kayo", "sova") == "kayo>sova"


def test_sound_library(ctx, tmp_path):
    lib = SoundLibrary(ctx.db, tmp_path / "clips")
    assert lib.question(ctx.knowledge) is None
    wav = tmp_path / "a.wav"
    wav.write_bytes(b"RIFF....WAVE")
    with pytest.raises(ValueError):
        lib.add(str(wav), "", "")
    with pytest.raises(ValueError):
        lib.add(str(tmp_path / "x.exe"), "Sova", "Recon Bolt")
    cid = lib.add(str(wav), "Sova", "Recon Bolt")
    q = lib.question(ctx.knowledge, random.Random(1))
    assert q["answer"] == "Sova – Recon Bolt" and q["answer"] in q["choices"] and len(set(q["choices"])) == 4
    lib.delete(cid)
    assert lib.clips() == []


def test_utility_quiz(ctx):
    rng = random.Random(4)
    for _ in range(40):
        q = ctx.progression.quiz_question("utility", rng)
        assert q["answer"] in q["choices"] and len(set(q["choices"])) == 4
        agent = q["answer"].split(" – ")[0]
        assert agent not in q["question"]


def test_summary_is_storable(ctx):
    r = summary("Recon Recall", "gs_recon", 3, 4, 75, 12.0, 0.03)
    ctx.analytics.record_session(r, [], 5)
    assert ctx.analytics.sessions(exercise="gs_recon")[0]["accuracy"] == 75
