import time
from pathlib import Path

from studio.agents.qa import ffprobe
from studio.agents.research import ContentStrategist, TrendResearcher
from studio.pipeline import Orchestrator


def test_full_offline_production(produced):
    ctx, orch, pid, result, _ = produced
    assert result == {"status": "awaiting_approval"}
    p = ctx.db.get("projects", pid)
    assert p["stage"] == "done" and p["progress"] == 1.0
    info = ffprobe(p["video_path"])
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    assert (v["width"], v["height"]) == (270, 480)  # 1080x1920 at scale 0.25
    assert any(s["codec_type"] == "audio" for s in info["streams"])
    assert p["qa"]["passed"], [c for c in p["qa"]["checks"] if not c["ok"]]
    assert Path(p["thumb_path"]).is_file() and Path(p["srt_path"]).read_text().startswith("1\n")
    # every scene has a storyboard frame and word timings
    assert all(Path(b["thumb"]).is_file() for b in p["storyboard"]["scenes"])
    assert all(s["words"] for s in p["timeline"]["scenes"])
    # same characters as the account owns (consistency)
    names = {c["name"] for c in ctx.db.query("SELECT name FROM characters WHERE account_id=?", (p["account_id"],))}
    assert {c["name"] for c in p["storyboard"]["characters"]} == names
    kinds = {s["kind"] for s in ctx.db.query("SELECT kind FROM stories WHERE project_id=?", (pid,))}
    assert kinds == {"teaser", "countdown", "poll", "behind_the_scenes", "announcement", "follow_reminder"}
    licences = {a["kind"] for a in p["assets"]}
    assert {"voice", "music", "art", "sfx"} <= licences
    runs = {r["agent"] for r in ctx.db.query("SELECT agent FROM agent_runs WHERE project_id=? AND status='ok'", (pid,))}
    assert runs >= {"scriptwriter", "art_director", "voice", "animator", "editor", "qa", "story_designer"}


def test_checkpoint_resume_only_reruns_remaining_stages(produced):
    ctx, orch, pid, _, _ = produced
    before = ctx.db.one("SELECT COUNT(*) n FROM agent_runs WHERE agent='scriptwriter'")["n"]
    ctx.db.update("projects", pid, stage="qa", status="queued")
    orch.produce(pid)
    assert ctx.db.one("SELECT COUNT(*) n FROM agent_runs WHERE agent='scriptwriter'")["n"] == before
    assert ctx.db.get("projects", pid)["status"] == "awaiting_approval"


def test_research_and_strategy_offline(ctx, orch):
    assert TrendResearcher(ctx).run(force=True)["stored"] > 0
    out = ContentStrategist(ctx).run(account_id=1, count=4, formats=["facts", "top_list", "motivational", "animated_story"])
    assert out["created"] == 4
    rows = ctx.db.query("SELECT * FROM concepts ORDER BY id")
    assert {r["format"] for r in rows} == {"facts", "top_list", "motivational", "animated_story"}
    assert all(0 < r["score"] <= 100 and set(r["breakdown"]) >= {"trend", "hook", "novelty"} for r in rows)
    mot = next(r for r in rows if r["format"] == "motivational")
    assert mot["niche"] == "motivation"


def test_learned_weights_change_scores(ctx):
    s = ContentStrategist(ctx)
    c = {"title": "x", "format": "facts", "niche": "science facts", "hook": "Nobody told you this?"}
    base = s.score(c, None, [], {}, ["science facts"])
    boosted = s.score(c, None, [], {"format": {"facts": 1.5}, "hook": {"question": 1.3}}, ["science facts"])
    assert boosted["format_perf"] > base["format_perf"] and boosted["hook"] >= base["hook"]


def test_job_retry_backoff_and_stale_recovery(ctx, orch):
    jid = orch.enqueue("produce", 999)  # project does not exist → fails
    job = orch.claim()
    assert job["id"] == jid and job["status"] == "running"
    orch.run_job(job)
    j = ctx.db.get("jobs", jid)
    assert j["status"] == "pending" and j["run_after"] > time.time() + 30 and j["last_error"]
    # simulate a crash mid-job
    ctx.db.update("jobs", jid, status="running", locked_at=time.time() - 3600)
    assert orch.recover() == 1
    assert ctx.db.get("jobs", jid)["status"] == "pending"


def test_plan_fills_future_slots_once(ctx, orch):
    ctx.db.set_setting("daily_volume", 2)
    ctx.db.set_setting("slots", [{"time": "10:00", "label": "a", "format": "facts"}, {"time": "18:00", "label": "b", "format": "top_list"}])
    now = time.time()
    first = orch.plan(now=now)
    assert 1 <= len(first) <= 2
    assert orch.plan(now=now) == []  # no duplicates for the same slots
    assert all(ctx.db.get("projects", p)["slot_at"] > now for p in first)


def test_paused_worker_does_not_produce(ctx, orch):
    ctx.db.set_setting("paused", True)
    cid = ctx.db.insert("concepts", account_id=1, title="t", format="facts", niche="", hook="", angle="", score=1,
                        status="proposed", created_at=time.time())
    orch.create_project(cid)
    orch.tick()
    assert ctx.db.one("SELECT status FROM jobs WHERE kind='produce'")["status"] == "pending"


def test_script_edit_revalidates_and_requeues(produced):
    ctx, orch, pid, _, _ = produced
    p = ctx.db.get("projects", pid)
    script = p["script"]
    script["scenes"][0]["narration"] = "Edited hook line."
    o2 = Orchestrator(ctx)
    o2.update_script(pid, script)
    p2 = ctx.db.get("projects", pid)
    assert p2["stage"] == "storyboard" and p2["status"] == "queued" and p2["video_path"] is None
    assert ctx.db.one("SELECT id FROM jobs WHERE kind='produce' AND project_id=? AND status='pending'", (pid,))
    o2.produce(pid)  # restore for other tests
