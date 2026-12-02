import numpy as np
from fastapi.testclient import TestClient

from studio.agents.research import hook_score, hook_types, novelty
from studio.api import create_app
from studio.integrations.tts import _words_from_chars, estimate_word_times, syllables
from studio.models import CharacterSpec
from studio.render import audio as A
from studio.render import characters as ch
from tests.conftest import make_settings


def test_hook_heuristics():
    assert "question" in hook_types("Did you know this?")
    assert hook_score("Nobody told you this about octopuses?") > hook_score("Octopus")
    assert novelty("The truth about honey", ["The truth about honey"]) == 0.0
    assert novelty("Sharks are older than trees", ["The truth about honey"]) > 0.8


def test_word_timing_estimation_is_monotonic():
    sr = A.SR
    audio = np.concatenate([np.zeros(sr // 5), np.sin(np.arange(sr * 2) * 0.05) * 0.5, np.zeros(sr // 5)]).astype(np.float32)
    words = estimate_word_times("Hello there, this is wonderful.", audio)
    assert [w["word"] for w in words] == ["Hello", "there", "this", "is", "wonderful."]
    assert words[0]["start"] >= 0.15 and words[-1]["end"] <= 2.3
    assert all(a["end"] <= b["start"] + 1e-6 for a, b in zip(words, words[1:]))
    assert syllables("banana") == 3


def test_elevenlabs_alignment_to_words():
    al = {"characters": list("Hi you"), "character_start_times_seconds": [0, .1, .2, .3, .4, .5],
          "character_end_times_seconds": [.1, .2, .3, .4, .5, .6]}
    assert _words_from_chars(al) == [{"word": "Hi", "start": 0, "end": .2}, {"word": "you", "start": .3, "end": .6}]


def test_character_sprites_render_and_cache():
    spec = CharacterSpec(name="T", species="robot")
    a = ch.sprite(spec, "happy", 2, False, (112, 68), 0, 0.3)
    b = ch.sprite(spec, "happy", 2, False, (112, 68), 0, 0.3)
    assert a is b and a.size == (180, 234)
    for species in ("human", "blob", "cat"):
        ch.sprite(CharacterSpec(name=species, species=species), "surprised", 3, True, (-125, -55), 1, 0.2)


def test_music_and_mix_levels():
    m = A.generate_music("chill", 3.0)
    assert len(m) == 3 * A.SR and 0.3 < np.abs(m).max() <= 0.51
    mix = A.mix_track(3.0, [(0.5, np.ones(A.SR, np.float32) * 0.5)], [(0.1, "pop")], m)
    assert np.abs(mix).max() <= 0.91


def test_api_settings_auth_and_flow(tmp_path):
    s = make_settings(tmp_path, admin_token="sekret")
    app = create_app(s, start_worker=False)
    c = TestClient(app)
    assert c.get("/api/overview").status_code == 401
    h = {"Authorization": "Bearer sekret"}
    o = c.get("/api/overview", headers=h).json()
    assert o["automation"]["paused"] is True and o["automation"]["mode"] == "approval"
    assert c.put("/api/settings", json={"mode": "yolo"}, headers=h).status_code == 400
    assert c.put("/api/settings", json={"slots": [{"time": "09:00", "label": "x", "format": "nope"}]}, headers=h).status_code == 400
    assert c.put("/api/settings", json={"daily_volume": 5, "trend_sources": ["evergreen"]}, headers=h).json()["daily_volume"] == 5
    assert c.post("/api/automation/resume", headers=h).json() == {"paused": False}
    assert c.post("/api/trends/refresh", headers=h).json()["stored"] > 0
    assert c.post("/api/concepts/generate", json={"count": 3}, headers=h).json()["created"] == 3
    cid = c.get("/api/concepts", headers=h).json()[0]["id"]
    pid = c.post(f"/api/concepts/{cid}/produce", headers=h).json()["project_id"]
    assert c.get(f"/api/projects/{pid}", headers=h).json()["status"] == "queued"
    r = c.post(f"/api/projects/{pid}/approve", json={}, headers=h)
    assert r.status_code == 400  # not produced yet
    url = c.get("/api/tiktok/connect?account_id=1", headers=h).json()["url"]
    assert "client_key=ck" in url
    assert c.get("/api/tiktok/callback?code=x&state=forged").status_code == 400  # state is validated
    assert c.get("/media/../studio.db?token=sekret").status_code == 404
    assert len(c.get("/api/agents", headers=h).json()) == 11
    assert c.get("/").status_code == 200


def test_cost_tracking_and_tts_cache(produced):
    from studio.costs import project_cost, report
    from studio.integrations.tts import TTS
    ctx, orch, pid, _, _ = produced
    c = project_cost(ctx.db, pid)
    assert c["compute_seconds"] > 0 and "tts" in c["by_category"]
    ctx.db.record_usage("anthropic", "llm", cost_usd=0.02, detail="claude-haiku-5-5 Script", project_id=pid, tokens_in=900, tokens_out=400)
    r = report(ctx.db)
    assert r["tokens"] == {"in": 900, "out": 400} and r["by_model"][0]["model"] == "claude-haiku-5-5"
    assert r["avg_direct_cost_per_video"] >= 0.02
    # identical narration is served from cache with no new synthesis cost
    tts = TTS(ctx.settings, ctx.db, project_id=pid)
    d = ctx.settings.media_dir
    tts.synth("Cache me if you can.", d / "a.wav")
    res = tts.synth("Cache me if you can.", d / "b.wav")
    assert res.path.exists() and res.words
    assert ctx.db.one("SELECT COUNT(*) n FROM usage WHERE kind='tts_cache_hit'")["n"] >= 1


def test_produce_from_claude_written_script(tmp_path):
    import json as _json

    from studio.agents.base import Context
    from studio.cli import produce_script
    from studio.pipeline import Orchestrator
    ctx = Context.create(make_settings(tmp_path))
    o = Orchestrator(ctx)
    script = {"title": "Why the sky is blue", "format": "facts", "hook": "The sky isn't really blue.",
              "scenes": [{"narration": "The sky isn't really blue.", "on_screen_text": "SKY ISN'T BLUE", "layout": "title", "speaker": "Ghost"},
                         {"narration": "Sunlight hits the air, and tiny gas molecules scatter short blue waves far more than red ones.", "layout": "fact_card", "on_screen_text": "Blue scatters most"},
                         {"narration": "That scattered blue light reaches your eyes from every direction, so the whole sky glows blue.", "layout": "character"},
                         {"narration": "Follow for more.", "layout": "outro"}],
              "cta": "Follow for more.", "caption": "Why the sky looks blue", "hashtags": ["#science", "sky"]}
    f = tmp_path / "s.json"
    f.write_text(_json.dumps(script))
    out = produce_script(ctx, o, o.default_account(), str(f))
    assert out["status"] == "awaiting_approval" and out["qa_passed"], out["failed_checks"]
    assert out["video"].endswith(".mp4") and len(out["stories"]) == 6
    p = ctx.db.get("projects", out["project_id"])
    assert p["hashtags"] == ["science", "sky"]
    # story characters are kept and cast with their own stable look
    assert p["script"]["scenes"][0]["speaker"] == "Ghost"
    assert "Ghost" in [c["name"] for c in p["storyboard"]["characters"]]


def test_cast_specs_are_stable_and_capped():
    from studio.agents.creative import MAX_EXTRA_CAST, Scriptwriter, cast_spec
    from studio.models import Scene, Script
    assert cast_spec("Mom") == cast_spec("Mom") and cast_spec("Mom").hair_style in ("long", "bun")
    assert cast_spec("Little Kid").body == "small" and cast_spec("Mom").outfit != "" and cast_spec("Boss") != cast_spec("Mom")
    names = [f"Extra{i}" for i in range(MAX_EXTRA_CAST + 3)]
    s = Script(title="t", format="facts", hook="h", cta="c", caption="c", hashtags=[],
               scenes=[Scene(narration="x", speaker=n) for n in names] + [Scene(narration="end", layout="outro")])
    out = Scriptwriter._normalise(s, ["Host"])
    assert len({sc.speaker for sc in out.scenes if sc.speaker}) == MAX_EXTRA_CAST + 1  # extras beyond the cap fall back to the host


def test_produce_presets_and_named_voice(tmp_path, monkeypatch):
    from studio.agents.base import Context
    from studio.cli import main
    from studio.integrations import tts as T
    monkeypatch.setenv("STUDIO_DATA_DIR", str(tmp_path))
    monkeypatch.chdir(tmp_path)
    # presets are stored as settings; --title path would render, so stop right after the flags are applied
    monkeypatch.setattr("studio.pipeline.Orchestrator.create_project", lambda *a, **k: (_ for _ in ()).throw(SystemExit))
    try:
        main(["produce", "--title", "x", "--style", "flat", "--tone", "calm", "--voices", "am_adam,af_bella"])
    except SystemExit:
        pass
    ctx = Context.create(make_settings(tmp_path))
    assert ctx.db.get_setting("art_style") == "flat"
    v = ctx.db.get_setting("voice")
    assert v["style"] == "calm" and v["voices"] == ["am_adam", "af_bella"] and v["provider"] == "auto"
    # a named voice is only passed on to Kokoro, and only if it's a known stock voice
    calls = []
    tts = T.TTS(ctx.settings, ctx.db)
    monkeypatch.setattr(tts, "provider", lambda preferred: "kokoro")
    monkeypatch.setattr(tts, "_kokoro", lambda *a: calls.append(a) or (_ for _ in ()).throw(RuntimeError("stop")))
    for name in ("af_bella", "not_a_voice"):
        try:
            tts.synth(f"hi {name}", tmp_path / "o.wav", voice_name=name)
        except RuntimeError:
            pass
    assert calls[0][-1] == "af_bella" and len(calls[1]) == 5


def test_every_environment_has_a_world():
    from typing import get_args

    from studio.models import Environment
    from studio.render import world3d
    assert world3d.self_check()
    for env in get_args(Environment):
        w = world3d.world_for(env, 3, ())
        assert w.preset == world3d.PRESETS[env] and w.quads, env
        img = w.render(world3d.camera_path("static", 0.5, 1.0, 6.0), 0.2, w.preset, [])
        assert img.getbbox()


def test_cinematic_style_renders_every_shot():
    import numpy as np

    from studio.models import CharacterSpec
    from studio.render import cinematic
    from studio.render.compositor import RenderPlan, Renderer, TimedScene
    assert cinematic.self_check()
    chars = {"You": CharacterSpec(name="You"), "Mom": CharacterSpec(name="Mom", hair_style="bun")}
    shots = [("character", "$1,000"), ("dialogue", ""), ("title", "A|B"), ("stat", "5 MIN|IN|5 YRS|OUT"), ("counter", "BALANCE|$3,000|03:00"),
             ("clock", "06:00"), ("phone", "MOM|Hi"), ("closeup", ""), ("outro", ""), ("fact_card", "X")]
    amp = np.zeros(400)
    scenes = [TimedScene(i, i, i + 1, {"layout": l, "on_screen_text": txt, "environment": env, "speaker": "You"},
                         [{"word": "you", "start": i + 0.1, "end": i + 0.4}], amp)
              for i, ((l, txt), env) in enumerate(zip(shots, ["room", "history", "city", "nature", "space", "room", "lab", "room", "room", "desert"]))]
    r = Renderer(RenderPlan(scenes, len(shots), {}, chars, "You", extra={"style": "cinematic"}), scale=0.2)
    for i in range(len(shots)):
        assert r.frame(i + 0.5).size == r.size


def test_no_two_identical_wide_shots_in_a_row(tmp_path):
    from studio.agents.base import Context
    from studio.agents.creative import ArtDirector
    from studio.models import Scene, Script
    from studio.pipeline import Orchestrator
    from studio.render import cinematic
    ctx = Context.create(make_settings(tmp_path))
    acct = Orchestrator(ctx).default_account()
    sc = Script(title="t", format="facts", hook="h", cta="c", caption="c", hashtags=[],
                scenes=[Scene(narration="a", layout="character", environment="room"), Scene(narration="b", layout="character", environment="room"),
                        Scene(narration="c", layout="outro")])
    pid = ctx.db.insert("projects", account_id=acct, title="t", format="facts", niche="", status="queued", stage="storyboard",
                        script=sc.model_dump(), created_at=0, updated_at=0)
    ArtDirector(ctx).execute(project_id=pid)
    layouts = [s["layout"] for s in ctx.db.get("projects", pid)["storyboard"]["scenes"]]
    assert layouts[:2] == ["character", "closeup"]
    assert len({cinematic.set_image("room", 1, 0.1, g).getpixel((5, 5)) for g in range(len(cinematic.GRADES))}) == len(cinematic.GRADES)
