"""Training history storage and analytics built from real stored sessions."""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta

from app.aim_engine import metrics
from app.database.db import Database, now_iso

SESSION_FIELDS = ("exercise", "difficulty", "duration_s", "shots", "hits", "accuracy",
                  "avg_reaction_ms", "score", "overshoot_pct", "undershoot_pct",
                  "consistency", "tracking_pct")


class Analytics:
    def __init__(self, db: Database):
        self.db = db

    # ---- writes -----------------------------------------------------------
    def record_session(self, result: dict, events: list, difficulty: int,
                       settings: dict | None = None, started_at: str | None = None) -> int:
        row = {k: result.get(k) for k in SESSION_FIELDS if k != "difficulty"}
        row.update(difficulty=difficulty, started_at=started_at or now_iso(),
                   settings_json=json.dumps(settings or {}))
        sid = self.db.insert("training_sessions", row)
        with self.db.conn:
            self.db.conn.executemany(
                "INSERT INTO shot_events (session_id, t_ms, dx, dy, x, y, hit, reaction_ms, miss_kind)"
                " VALUES (?,?,?,?,?,?,?,?,?)",
                [(sid, e.t_ms, e.dx, e.dy, e.x, e.y, int(e.hit), e.reaction_ms, e.miss_kind)
                 for e in events])
        return sid

    def delete_session(self, session_id: int) -> None:
        self.db.delete("training_sessions", session_id)

    # ---- reads ------------------------------------------------------------
    def sessions(self, exercise: str | None = None, days: int | None = None,
                 limit: int | None = None) -> list[dict]:
        sql, args = "SELECT * FROM training_sessions WHERE 1=1", []
        if exercise:
            sql += " AND exercise = ?"
            args.append(exercise)
        if days:
            sql += " AND started_at >= ?"
            args.append((datetime.now() - timedelta(days=days)).isoformat(timespec="seconds"))
        sql += " ORDER BY started_at DESC, id DESC"
        if limit:
            sql += f" LIMIT {int(limit)}"
        return self.db.query(sql, args)

    def session(self, session_id: int) -> dict | None:
        return self.db.one("SELECT * FROM training_sessions WHERE id = ?", [session_id])

    def shots(self, session_id: int | None = None, exercise: str | None = None,
              days: int | None = None) -> list[dict]:
        sql = ("SELECT e.* FROM shot_events e JOIN training_sessions s ON s.id = e.session_id"
               " WHERE 1=1")
        args: list = []
        if session_id:
            sql += " AND e.session_id = ?"
            args.append(session_id)
        if exercise:
            sql += " AND s.exercise = ?"
            args.append(exercise)
        if days:
            sql += " AND s.started_at >= ?"
            args.append((datetime.now() - timedelta(days=days)).isoformat(timespec="seconds"))
        return self.db.query(sql, args)

    def heatmap(self, session_id: int | None = None, exercise: str | None = None,
                days: int | None = None):
        """Click offsets. Tracking samples and reaction clicks are excluded unless
        that exercise is asked for explicitly (they are not aimed clicks)."""
        sql = ("SELECT e.dx, e.dy FROM shot_events e JOIN training_sessions s ON s.id = e.session_id"
               " WHERE 1=1")
        args: list = []
        if session_id:
            sql += " AND e.session_id = ?"
            args.append(session_id)
        if exercise:
            sql += " AND s.exercise = ?"
            args.append(exercise)
        else:
            sql += " AND s.exercise NOT IN ('tracking', 'reaction')"
        if days:
            sql += " AND s.started_at >= ?"
            args.append((datetime.now() - timedelta(days=days)).isoformat(timespec="seconds"))
        # Plain tuples straight from the cursor: no per-row dicts for 100k+ shots.
        cur = self.db.conn.cursor()
        cur.row_factory = None
        return metrics.heatmap(cur.execute(sql, args).fetchall())

    def session_count(self) -> int:
        return self.db.one("SELECT COUNT(*) AS c FROM training_sessions")["c"]

    def summary(self, days: int | None = None, exercise: str | None = None) -> dict:
        rows = self.sessions(exercise=exercise, days=days)
        return _summarise(rows)

    def per_exercise(self, days: int | None = 30) -> dict[str, dict]:
        out: dict[str, list] = {}
        for r in self.sessions(days=days):
            out.setdefault(r["exercise"], []).append(r)
        return {k: _summarise(v) for k, v in out.items()}

    def daily_series(self, metric: str, exercise: str | None = None,
                     days: int = 30) -> list[tuple[str, float]]:
        if metric not in SESSION_FIELDS:
            raise ValueError(metric)
        sql = (f"SELECT substr(started_at, 1, 10) AS day, AVG({metric}) AS v"
               " FROM training_sessions WHERE started_at >= ? AND " + metric + " IS NOT NULL")
        args: list = [(datetime.now() - timedelta(days=days)).isoformat(timespec="seconds")]
        if exercise:
            sql += " AND exercise = ?"
            args.append(exercise)
        sql += " GROUP BY day ORDER BY day"
        return [(r["day"], r["v"]) for r in self.db.query(sql, args)]

    def compare(self, a_id: int, b_id: int) -> dict:
        a, b = self.session(a_id), self.session(b_id)
        if not a or not b:
            raise ValueError("session not found")
        keys = ("accuracy", "avg_reaction_ms", "score", "overshoot_pct", "undershoot_pct",
                "consistency", "tracking_pct")
        return {k: {"a": a[k], "b": b[k],
                    "delta": (b[k] - a[k]) if a[k] is not None and b[k] is not None else None}
                for k in keys}

    def report(self, period: str = "week", today: date | None = None) -> dict:
        """Weekly or monthly report comparing this period with the previous one."""
        today = today or date.today()
        span = 7 if period == "week" else 30
        start = today - timedelta(days=span - 1)
        prev_start = start - timedelta(days=span)

        def window(lo: date, hi: date) -> list[dict]:
            return self.db.query(
                "SELECT * FROM training_sessions WHERE substr(started_at,1,10) BETWEEN ? AND ?",
                [lo.isoformat(), hi.isoformat()])

        cur = _summarise(window(start, today))
        prev = _summarise(window(prev_start, start - timedelta(days=1)))
        return {"period": period, "from": start.isoformat(), "to": today.isoformat(),
                "current": cur, "previous": prev,
                "change": {k: (cur[k] - prev[k]) if cur.get(k) is not None
                           and prev.get(k) is not None else None
                           for k in ("avg_accuracy", "avg_reaction_ms", "avg_score",
                                     "avg_consistency")}}

    def best_score(self, exercise: str, difficulty: int) -> float | None:
        """Personal best for one scenario at one difficulty (scores at different levels don't compare)."""
        row = self.db.one("SELECT MAX(score) AS b FROM training_sessions WHERE exercise=? AND difficulty=?",
                          [exercise, difficulty])
        return row["b"] if row else None

    def score_history(self, exercise: str, difficulty: int, limit: int = 30) -> list[float]:
        rows = self.db.query("SELECT score FROM training_sessions WHERE exercise=? AND difficulty=?"
                             " ORDER BY started_at DESC, id DESC LIMIT ?", [exercise, difficulty, limit])
        return [r["score"] for r in reversed(rows)]

    def personal_records(self) -> dict[str, dict]:
        out = {}
        for r in self.db.query(
                "SELECT exercise, MAX(score) AS best_score, MAX(accuracy) AS best_accuracy,"
                " MIN(avg_reaction_ms) AS best_reaction_ms FROM training_sessions"
                " GROUP BY exercise"):
            out[r["exercise"]] = r
        return out

    def streak(self, today: date | None = None) -> int:
        """Consecutive days (ending today or yesterday) with at least one session."""
        days = {r["d"] for r in self.db.query(
            "SELECT DISTINCT substr(started_at,1,10) AS d FROM training_sessions")}
        today = today or date.today()
        day = today if today.isoformat() in days else today - timedelta(days=1)
        n = 0
        while day.isoformat() in days:
            n += 1
            day -= timedelta(days=1)
        return n


def _avg(rows: list[dict], key: str) -> float | None:
    vals = [r[key] for r in rows if r.get(key) is not None]
    return round(sum(vals) / len(vals), 2) if vals else None  # statistics.mean is ~10x slower


def _summarise(rows: list[dict]) -> dict:
    return {
        "sessions": len(rows),
        "minutes": round(sum(r["duration_s"] for r in rows) / 60, 1),
        "avg_accuracy": _avg(rows, "accuracy"),
        "avg_reaction_ms": _avg(rows, "avg_reaction_ms"),
        "avg_score": _avg(rows, "score"),
        "avg_consistency": _avg(rows, "consistency"),
        "avg_overshoot_pct": _avg(rows, "overshoot_pct"),
        "avg_undershoot_pct": _avg(rows, "undershoot_pct"),
        "avg_tracking_pct": _avg(rows, "tracking_pct"),
    }
