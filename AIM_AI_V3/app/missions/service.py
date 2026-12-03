"""Daily missions, quizzes, XP, levels and achievements."""
from __future__ import annotations

import json
import random
from datetime import date

from app.aim_engine.exercises import EXERCISES
from app.analytics.service import Analytics
from app.database.db import Database, now_iso
from app.maps.knowledge import Knowledge

XP_PER_SESSION = 20
XP_PER_QUIZ_CORRECT = 10


def xp_for_level(level: int) -> int:
    """Total XP needed to reach `level` (level 1 = 0 XP)."""
    return 50 * (level - 1) * level


def level_for_xp(xp: int) -> tuple[int, int, int]:
    """(level, xp into level, xp needed for next level)."""
    lvl = 1
    while xp >= xp_for_level(lvl + 1):
        lvl += 1
    return lvl, xp - xp_for_level(lvl), xp_for_level(lvl + 1) - xp_for_level(lvl)


ACHIEVEMENTS = {
    "first_session": ("First Steps", "Complete your first Aim Lab session."),
    "ten_sessions": ("Regular", "Complete 10 sessions."),
    "hundred_sessions": ("Dedicated", "Complete 100 sessions."),
    "sharpshooter": ("Sharpshooter", "Finish a click exercise with 90%+ accuracy (20+ shots)."),
    "lightning": ("Lightning", "Average under 200 ms in a Reaction Test."),
    "glued": ("Glued On", "Keep 70%+ time on target in Tracking."),
    "streak_3": ("On a Roll", "Train three days in a row."),
    "streak_7": ("Week Warrior", "Train seven days in a row."),
    "scholar": ("Scholar", "Answer 25 quiz questions correctly."),
    "lineup_author": ("Lineup Author", "Save five lineups."),
    "strategist": ("Strategist", "Save a strategy."),
    "level_10": ("Veteran", "Reach level 10."),
}


class Progression:
    def __init__(self, db: Database, analytics: Analytics, knowledge: Knowledge):
        self.db = db
        self.analytics = analytics
        self.knowledge = knowledge

    # ---- XP ---------------------------------------------------------------
    def add_xp(self, amount: int, source: str, note: str = "") -> None:
        if amount > 0:
            self.db.insert("xp_events", {"at": now_iso(), "source": source,
                                         "amount": int(amount), "note": note})

    def total_xp(self) -> int:
        return self.db.one("SELECT COALESCE(SUM(amount), 0) AS t FROM xp_events")["t"]

    def level(self) -> tuple[int, int, int]:
        return level_for_xp(self.total_xp())

    # ---- missions ---------------------------------------------------------
    def missions(self, day: date | None = None) -> list[dict]:
        day = day or date.today()
        key = day.isoformat()
        rows = self.db.query("SELECT * FROM missions WHERE date = ? ORDER BY key", [key])
        if rows:
            return [dict(r, params=json.loads(r.pop("params_json"))) for r in rows]
        rng = random.Random(key)  # same missions all day, different each day
        click_ex = rng.choice(["flick", "microflick", "switching", "precision", "moving"])
        target_acc = {"precision": 55, "moving": 55}.get(click_ex, 70)
        generated = [
            ("a_sessions", f"Complete {rng.choice([3, 4, 5])} Aim Lab sessions", "sessions",
             rng.choice([3, 4, 5]), 40, {}),
            ("b_accuracy", f"Reach {target_acc}% accuracy in {EXERCISES[click_ex].name}",
             "accuracy", 1, 50, {"exercise": click_ex, "min": target_acc}),
            ("c_agent_quiz", "Answer 3 agent quiz questions correctly", "quiz_agent", 3, 30, {}),
            ("d_map_quiz", "Answer 3 map quiz questions correctly", "quiz_map", 3, 30, {}),
            ("e_lineup", "Practise or create a lineup", "lineup", 1, 25, {}),
        ]
        generated[0] = (generated[0][0], f"Complete {generated[0][3]} Aim Lab sessions",
                        *generated[0][2:])
        with self.db.conn:
            for k, title, kind, target, xp, params in generated:
                self.db.conn.execute(
                    "INSERT OR IGNORE INTO missions (date, key, title, kind, target, xp, params_json)"
                    " VALUES (?,?,?,?,?,?,?)", [key, k, title, kind, target, xp, json.dumps(params)])
        return self.missions(day)

    def _advance(self, kind: str, amount: float = 1, check=None, day: date | None = None) -> list[str]:
        done = []
        for m in self.missions(day):
            if m["kind"] != kind or m["completed_at"]:
                continue
            if check and not check(m["params"]):
                continue
            progress = min(m["target"], m["progress"] + amount)
            completed = now_iso() if progress >= m["target"] else None
            self.db.execute("UPDATE missions SET progress = ?, completed_at = ? WHERE date = ? AND key = ?",
                            [progress, completed, m["date"], m["key"]])
            if completed:
                self.add_xp(m["xp"], "mission", m["title"])
                done.append(m["title"])
        return done

    # ---- event hooks ------------------------------------------------------
    def on_session(self, result: dict) -> dict:
        self.add_xp(XP_PER_SESSION, "session", result["exercise"])
        done = self._advance("sessions")
        done += self._advance("accuracy", 1, lambda p: p.get("exercise") == result["exercise"]
                              and result["shots"] >= 10 and result["accuracy"] >= p["min"])
        return {"missions_completed": done, "achievements": self.check_achievements(result)}

    def on_quiz(self, kind: str, correct: bool) -> list[str]:
        self.db.insert("quiz_results", {"at": now_iso(), "kind": kind,
                                        "correct": int(correct), "total": 1})
        if not correct:
            return []
        self.add_xp(XP_PER_QUIZ_CORRECT, "quiz", kind)
        done = self._advance(f"quiz_{kind}")
        self.check_achievements()
        return done

    def on_lineup(self) -> list[str]:
        done = self._advance("lineup")
        self.check_achievements()
        return done

    def on_strategy(self) -> None:
        self.check_achievements()

    # ---- achievements -----------------------------------------------------
    def unlocked(self) -> dict[str, str]:
        return {r["key"]: r["unlocked_at"] for r in self.db.query("SELECT * FROM achievements")}

    def check_achievements(self, last: dict | None = None) -> list[str]:
        have = self.unlocked()
        n_sessions = self.analytics.summary()["sessions"]
        quiz_ok = self.db.one("SELECT COALESCE(SUM(correct),0) AS c FROM quiz_results")["c"]
        n_lineups = self.db.one("SELECT COUNT(*) AS c FROM lineups")["c"]
        n_strats = self.db.one("SELECT COUNT(*) AS c FROM strategies")["c"]
        streak = self.analytics.streak()
        cond = {
            "first_session": n_sessions >= 1,
            "ten_sessions": n_sessions >= 10,
            "hundred_sessions": n_sessions >= 100,
            "streak_3": streak >= 3,
            "streak_7": streak >= 7,
            "scholar": quiz_ok >= 25,
            "lineup_author": n_lineups >= 5,
            "strategist": n_strats >= 1,
            "level_10": self.level()[0] >= 10,
        }
        if last:
            from app.aim_engine.world import SCENARIOS
            spec = EXERCISES.get(last["exercise"]) or SCENARIOS.get(last["exercise"])
            kind = spec.kind if spec else "click"
            cond["sharpshooter"] = kind == "click" and last["shots"] >= 20 and last["accuracy"] >= 90
            cond["lightning"] = last["exercise"] == "reaction" and bool(last.get("avg_reaction_ms")) \
                and last["avg_reaction_ms"] < 200 and last["hits"] >= 5
            cond["glued"] = kind == "tracking" and (last.get("tracking_pct") or 0) >= 70
        new = []
        for k, ok in cond.items():
            if ok and k not in have:
                self.db.execute("INSERT OR IGNORE INTO achievements (key, unlocked_at) VALUES (?,?)",
                                [k, now_iso()])
                self.add_xp(50, "achievement", k)
                new.append(ACHIEVEMENTS[k][0])
        return new

    # ---- quizzes (generated from the bundled knowledge) -------------------
    def quiz_question(self, kind: str, rng: random.Random | None = None) -> dict:
        rng = rng or random.Random()
        agents = list(self.knowledge.agents.values())
        maps = list(self.knowledge.maps.values())
        if kind == "agent":
            a = rng.choice(agents)
            style = rng.choice(["role", "ability", "ultimate"])
            if style == "role":
                return {"question": f"What role is {a['name']}?",
                        "choices": ["Duelist", "Controller", "Initiator", "Sentinel"],
                        "answer": a["role"]}
            pool = [ab for ab in a["abilities"] if (ab["slot"] == "ultimate") == (style == "ultimate")
                    and ab["slot"] != "passive"]
            ab = rng.choice(pool)
            others = rng.sample([x for x in agents if x["id"] != a["id"]], 3)
            choices = [a["name"]] + [o["name"] for o in others]
            rng.shuffle(choices)
            label = "ultimate" if style == "ultimate" else "ability"
            return {"question": f"Which agent has the {label} '{ab['name']}'?",
                    "choices": choices, "answer": a["name"]}
        if kind == "map":
            style = rng.choice(["sites", "pool", "mechanic"])
            m = rng.choice(maps)
            if style == "sites":
                return {"question": f"How many Spike sites does {m['name']} have?",
                        "choices": ["2", "3"], "answer": str(len(m["sites"]))}
            if style == "pool":
                return {"question": f"Is {m['name']} in the current Competitive map pool "
                                    f"(snapshot {self.knowledge.maps_data['snapshot_date']})?",
                        "choices": ["Yes", "No"], "answer": "Yes" if m["competitive"] else "No"}
            # only maps whose description is distinctive enough to identify them
            m = rng.choice([x for x in maps if not x["mechanics"].startswith("Two-site")])
            others = rng.sample([x for x in maps if x["id"] != m["id"]], 3)
            choices = [m["name"]] + [o["name"] for o in others]
            rng.shuffle(choices)
            return {"question": f"Which map is this? “{m['mechanics']}”",
                    "choices": choices, "answer": m["name"]}
        if kind == "utility":
            # recognise an ability from its description (defensive utility weighted higher)
            pool = [(a, ab) for a in agents for ab in a["abilities"] if ab["slot"] != "passive"]
            defensive = [p for p in pool if p[0]["role"] == "Sentinel" or
                         set(p[1].get("tactical_tags", [])) & {"trap", "wall", "smoke", "anti-utility"}]
            a, ab = rng.choice(defensive if rng.random() < 0.7 else pool)
            answer = f"{a['name']} – {ab['name']}"
            others = set()
            while len(others) < 3:
                oa, oab = rng.choice(pool)
                label_ = f"{oa['name']} – {oab['name']}"
                if label_ != answer:
                    others.add(label_)
            choices = [answer] + sorted(others)
            rng.shuffle(choices)
            desc = ab["description"].replace(a["name"], "this agent")  # don't give the answer away
            return {"question": f"Which ability is this? “{desc}”",
                    "choices": choices, "answer": answer}
        raise ValueError("quiz kind must be agent, map or utility")
