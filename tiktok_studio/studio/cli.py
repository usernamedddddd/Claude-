"""Command line: ``studio serve | produce | plan | worker | research | keygen``."""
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
    sub.add_parser("plan", help="Fill today's/tomorrow's slots with projects")
    sub.add_parser("research", help="Refresh trends and generate concepts")
    sub.add_parser("worker", help="Run only the background worker (no web UI)")
    sub.add_parser("keygen", help="Print a new STUDIO_SECRET_KEY")
    a = ap.parse_args(argv)

    if a.cmd == "keygen":
        from cryptography.fernet import Fernet
        print(Fernet.generate_key().decode())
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


if __name__ == "__main__":
    main()
