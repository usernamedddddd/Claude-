"""Command line: ``studio serve | produce | film | song | mindset | plan | worker | research | keygen``."""
from __future__ import annotations

import argparse
import json


def main(argv=None):
    ap = argparse.ArgumentParser(prog="studio", description="Autonomous TikTok content studio")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve", help="Run the dashboard + background worker")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    s.add_argument("--no-worker", action="store_true")
    p = sub.add_parser("produce", help="Produce one video now (no publishing)")
    p.add_argument("--title")
    p.add_argument("--format", default="facts")
    p.add_argument("--niche", default="science facts")
    p.add_argument("--script", help="Script JSON written by Claude (skips the scriptwriter; no API key needed)")
    p.add_argument("--style", choices=["cinematic", "world3d", "flat"], help="Art style preset for this video")
    p.add_argument("--tone", choices=["energetic", "calm", "dramatic", "funny"], help="Voice delivery preset")
    p.add_argument("--voices", help="Comma-separated Kokoro voices: host[,sidekick], e.g. am_michael,af_heart")
    f = sub.add_parser("film", help="Render a blocky 3D film from a FilmScript JSON (resumable)")
    f.add_argument("script", help="FilmScript JSON written by Claude")
    f.add_argument("--clips-dir", help="Where finished shot clips are cached (default: <data>/film_clips)")
    f.add_argument("--max-seconds", type=float, help="Stop starting new shots after this many seconds")
    f.add_argument("--resume", type=int, help="Project id of an earlier partial run")
    t = sub.add_parser("fantasy", help="Make an In This Town fantasy episode from an Episode JSON (resumable)")
    t.add_argument("script", help="Episode JSON, or the finished episode's folder with --approve")
    t.add_argument("--out", help="Output folder root (default: out_fantasy)")
    t.add_argument("--workers", type=int, default=2, help="Shots drawn at the same time")
    t.add_argument("--preview", action="store_true", help="Only one still per shot, on a contact sheet")
    t.add_argument("--check", action="store_true", help="Test every frame in 3D for clipping, floating, jumps and blocked faces, without drawing")
    t.add_argument("--draft", action="store_true", help="Half size, for a quick look at motion and timing")
    t.add_argument("--approve", action="store_true", help="Mark a finished, checked episode as approved for posting")
    b = sub.add_parser("batch", help="Render several stories, songs, films and mindset shorts at the same time")
    b.add_argument("scripts", nargs="+", help="Any mix of script JSON files; the kind is read from the file")
    b.add_argument("--at-once", type=int, default=3, help="How many videos render at the same time")
    b.add_argument("--logs", default="out_batch", help="Folder for one log per video")
    st = sub.add_parser("status", help="Print what every fantasy episode is drawing right now, as JSON")
    st.add_argument("--out", default="out_fantasy")
    g = sub.add_parser("song", help="Render a 2D story-behind-the-song video from a SongStory JSON")
    g.add_argument("script", help="SongStory JSON written by Claude")
    g.add_argument("--out", help="Output folder root (default: out_songs)")
    m = sub.add_parser("mindset", help="Render a wordless mindset short from a MindsetShort JSON (music only)")
    m.add_argument("script", help="MindsetShort JSON written by Claude")
    m.add_argument("--out", help="Output folder root (default: out_mindset)")
    sub.add_parser("plan", help="Fill today's/tomorrow's slots with projects")
    sub.add_parser("research", help="Refresh trends and generate concepts")
    sub.add_parser("worker", help="Run only the background worker (no web UI)")
    sub.add_parser("keygen", help="Print a new STUDIO_SECRET_KEY")
    a = ap.parse_args(argv)

    if a.cmd == "keygen":
        from cryptography.fernet import Fernet
        print(Fernet.generate_key().decode())
        return
    if a.cmd == "batch":
        from pathlib import Path

        from .batch import run_batch
        raise SystemExit(run_batch([Path(s) for s in a.scripts], a.at_once, Path(a.logs)))
    if a.cmd == "status":
        from pathlib import Path

        from .film.fantasy import status
        print(json.dumps({d.name: s for d in sorted(Path(a.out).glob("*")) if (s := status(d))}, ensure_ascii=False))
        return
    if a.cmd == "serve":
        import uvicorn

        from .api import create_app
        uvicorn.run(create_app(start_worker=not a.no_worker), host=a.host, port=a.port)
        return

    from .agents.base import Context
    from .agents.research import ContentStrategist, TrendResearcher
    from .config import Settings
    from .pipeline import Orchestrator
    ctx = Context.create(Settings.from_env())
    orch = Orchestrator(ctx)
    acct = orch.default_account()
    if a.cmd == "produce":  # presets are saved settings, so the dashboard shows what was used last
        if a.style:
            ctx.db.set_setting("art_style", a.style)
        if a.tone or a.voices:
            v = dict(ctx.ops("voice", {}) or {})
            v.update({k: val for k, val in (("style", a.tone), ("voices", a.voices and a.voices.split(","))) if val})
            ctx.db.set_setting("voice", v)
    if a.cmd == "film":
        from pathlib import Path

        from .film.pipeline import produce_film
        clips = Path(a.clips_dir) if a.clips_dir else ctx.settings.data_dir / "film_clips"
        print(json.dumps(produce_film(ctx, orch, acct, a.script, clips, a.max_seconds, a.resume)))
        return
    if a.cmd == "fantasy":
        from pathlib import Path

        from .film.fantasy import approve, produce_episode
        if a.approve:
            print(json.dumps(approve(Path(a.script))))
            return
        res = produce_episode(ctx, Path(a.script), Path(a.out or "out_fantasy"), a.workers, a.preview, a.draft, a.check)
        print(json.dumps(res))
        if not res["ok"]:
            raise SystemExit(1)
        return
    if a.cmd == "mindset":
        from pathlib import Path

        from .mindset.render import produce_mindset
        print(json.dumps(produce_mindset(a.script, Path(a.out or "out_mindset"))))
        return
    if a.cmd == "song":
        from pathlib import Path

        from .songstory.render import produce_song
        print(json.dumps(produce_song(ctx, a.script, Path(a.out or "out_songs"))))
        return
    if a.cmd == "produce" and a.script:
        print(json.dumps(produce_script(ctx, orch, acct, a.script)))
        return
    if a.cmd == "produce":
        if a.title:
            import time
            cid = ctx.db.insert("concepts", account_id=acct, title=a.title, format=a.format, niche=a.niche, hook="", angle="",
                                score=0, status="proposed", created_at=time.time())
        else:
            ContentStrategist(ctx).run(account_id=acct, count=1, formats=[a.format])
            cid = ctx.db.one("SELECT id FROM concepts WHERE status='proposed' ORDER BY id DESC LIMIT 1")["id"]
        pid = orch.create_project(cid, enqueue=False)
        print(json.dumps(orch.produce(pid)))
        print(ctx.db.get("projects", pid)["video_path"])
    elif a.cmd == "plan":
        print(orch.plan())
    elif a.cmd == "research":
        print(TrendResearcher(ctx).run(force=True))
        print(ContentStrategist(ctx).run(account_id=acct, count=6))
    elif a.cmd == "worker":
        import time
        orch.start()
        try:
            while True:
                time.sleep(3600)
        except KeyboardInterrupt:
            orch.stop()


def produce_script(ctx, orch, acct: int, path: str) -> dict:
    """Render a ready-made script and report the files to upload (used by the claude.ai studio worker)."""
    import time

    from .agents.creative import ArtDirector, Scriptwriter
    from .models import Script
    script = Script.model_validate_json(open(path).read())  # trust boundary: validate before rendering
    _, chars = ArtDirector(ctx).ensure_identity(acct)
    script = Scriptwriter._normalise(script, [c.name for c in chars])
    cid = ctx.db.insert("concepts", account_id=acct, title=script.title, format=script.format, niche="", hook=script.hook,
                        angle="", score=0, status="selected", created_at=time.time())
    pid = orch.create_project(cid, enqueue=False)
    ctx.db.update("projects", pid, script=script.model_dump(), caption=script.caption, hashtags=script.hashtags,
                  stage="storyboard")
    status = orch.produce(pid)["status"]
    p = ctx.db.get("projects", pid)
    stories = ctx.db.query("SELECT kind, media_path, caption, notes FROM stories WHERE project_id=?", (pid,))
    return {"project_id": pid, "status": status, "qa_passed": bool((p.get("qa") or {}).get("passed")),
            "failed_checks": [c["name"] for c in (p.get("qa") or {}).get("checks", []) if not c["ok"]],
            "video": p.get("video_path"), "thumb": p.get("thumb_path"), "duration": (p.get("timeline") or {}).get("duration"),
            "cast_sheet": next((a["path"] for a in p.get("assets") or [] if a.get("kind") == "cast_sheet"), None),
            "stories": stories}


if __name__ == "__main__":
    main()
