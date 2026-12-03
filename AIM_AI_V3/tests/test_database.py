import json
import sqlite3

import pytest

from app.aim_engine.exercises import EXERCISES
from app.aim_engine.session import AimSession
from app.database.db import MIGRATIONS, Database


def play(ctx, ex="flick", n=10, seed=0, started_at=None):
    s = AimSession(EXERCISES[ex], 1000, 800, seed=seed)
    t = 0
    for i in range(n):
        t += 300
        s.tick(t)
        tg = s.targets[0]
        if i % 4 == 3:
            s.click(tg.x + tg.r * 2.5, tg.y)
        else:
            s.click(tg.x, tg.y)
    res = s.result()
    return ctx.analytics.record_session(res, s.events, 5, started_at=started_at), res


def test_migrations_create_schema(tmp_path):
    db = Database(tmp_path / "a.db")
    assert db.version == len(MIGRATIONS)
    db.close()
    db = Database(tmp_path / "a.db")  # reopening is idempotent
    assert db.version == len(MIGRATIONS)


def test_refuses_newer_database(tmp_path):
    p = tmp_path / "n.db"
    with sqlite3.connect(p) as c:
        c.execute("PRAGMA user_version = 99")
    with pytest.raises(RuntimeError):
        Database(p)


def test_session_persists_after_restart(ctx, tmp_path):
    sid, res = play(ctx)
    path = ctx.db.path
    ctx.db.close()
    db = Database(path)
    row = db.one("SELECT * FROM training_sessions WHERE id=?", [sid])
    assert row["accuracy"] == res["accuracy"]
    assert db.one("SELECT COUNT(*) c FROM shot_events WHERE session_id=?", [sid])["c"] == 10
    db.close()
    ctx.db = Database(path)


def test_backup_export_import_merge(ctx, tmp_path):
    play(ctx)
    ctx.lineups.create({"title": "T", "map": "Bind", "agent": "Sova"})
    backup = ctx.db.backup(tmp_path / "b.sqlite3")
    assert backup.exists()
    out = ctx.db.export_json(tmp_path / "e.json")
    data = json.loads(out.read_text())
    assert len(data["tables"]["training_sessions"]) == 1
    counts = ctx.db.import_json(out)  # merge duplicates everything with new ids
    assert counts["training_sessions"] == 1 and counts["shot_events"] == 10
    assert ctx.db.one("SELECT COUNT(*) c FROM shot_events")["c"] == 20
    assert len(ctx.lineups.search()) == 2
    ctx.db.import_json(out, replace=True)
    assert ctx.db.one("SELECT COUNT(*) c FROM training_sessions")["c"] == 1


def test_import_rejects_garbage(ctx, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"hello": 1}')
    with pytest.raises(ValueError):
        ctx.db.import_json(bad)


def test_generic_helpers_reject_unknown_table(ctx):
    with pytest.raises(ValueError):
        ctx.db.insert("sqlite_master; DROP", {"a": 1})


def test_corrupt_database_is_moved_aside_not_deleted(tmp_path):
    p = tmp_path / "aimai.sqlite3"
    p.write_bytes(b"this is not sqlite" * 50)
    db = Database(p)
    assert db.version == len(MIGRATIONS)
    assert db.recovered_from and db.recovered_from.exists()
    assert db.recovered_from.read_bytes().startswith(b"this is not sqlite")
    db.insert("xp_events", {"at": "now", "source": "t", "amount": 1})
    db.close()


def test_corrupt_settings_twice_keeps_starting(tmp_path):
    from app.core.config import Config
    p = tmp_path / "settings.json"
    for _ in range(2):  # second time an old .broken.json already exists
        p.write_text("{broken")
        c = Config(p)
        assert c.get("mouse", "dpi") == 800
    assert (tmp_path / "settings.broken.json").exists()


def test_unopenable_database_is_reported_not_treated_as_corrupt(tmp_path):
    import sqlite3 as _sq
    with pytest.raises(_sq.OperationalError):
        Database(tmp_path / "missing-folder" / "aimai.sqlite3")
    assert not list(tmp_path.glob("**/*.corrupt-*"))


def test_context_creates_its_folder(tmp_path):
    from app.core.context import AppContext
    ctx = AppContext.create(tmp_path / "new" / "home")
    assert (tmp_path / "new" / "home" / "aimai.sqlite3").exists()
    ctx.db.close()
