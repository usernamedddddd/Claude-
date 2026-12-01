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
