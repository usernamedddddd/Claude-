"""AI Coach: rule-based analysis that always works, plus an optional local LLM
for conversational answers grounded in the user's stats and the knowledge base.
"""
from __future__ import annotations

from datetime import date

from app.aim_engine.exercises import EXERCISES
from app.aim_engine.world import exercise_name
from app.analytics.service import Analytics
from app.database.db import Database, now_iso
from app.maps.knowledge import Knowledge

from .llm import LLMError, OllamaClient

# thresholds used to flag weaknesses (per exercise family)
GOOD_ACCURACY = {"flick": 75, "microflick": 70, "precision": 65, "switching": 70, "moving": 60}
GOOD_TRACKING = 55
GOOD_REACTION_MS = 230
GOOD_CONSISTENCY = 70
OVERSHOOT_GAP = 8  # percentage points more over than under (or vice versa)

SYSTEM_PROMPT = (
    "You are AIM.AI Coach, a concise aim-training and tactical coach running locally. "
    "Use only the player statistics and knowledge snippets provided. If the knowledge "
    "does not cover a question, say so instead of guessing game mechanics. Never suggest "
    "cheats, macros, scripts or any software that interacts with the game."
)


class Coach:
    def __init__(self, db: Database, analytics: Analytics, knowledge: Knowledge,
                 ai_config: dict | None = None):
        self.db = db
        self.analytics = analytics
        self.knowledge = knowledge
        self.ai_config = ai_config or {}

    # ---- analysis ---------------------------------------------------------
    def weaknesses(self, days: int = 30) -> list[dict]:
        per = self.analytics.per_exercise(days=days)
        found: list[dict] = []
        for ex, s in per.items():
            if s["sessions"] == 0:
                continue
            name = exercise_name(ex)
            if ex in GOOD_ACCURACY and s["avg_accuracy"] is not None \
                    and s["avg_accuracy"] < GOOD_ACCURACY[ex]:
                found.append({"exercise": ex, "issue": "accuracy", "severity":
                              GOOD_ACCURACY[ex] - s["avg_accuracy"],
                              "text": f"{name} accuracy is {s['avg_accuracy']:.0f}% "
                                      f"(target {GOOD_ACCURACY[ex]}%)."})
            if ex == "tracking" and s["avg_tracking_pct"] is not None \
                    and s["avg_tracking_pct"] < GOOD_TRACKING:
                found.append({"exercise": ex, "issue": "tracking",
                              "severity": GOOD_TRACKING - s["avg_tracking_pct"],
                              "text": f"Time on target while tracking is {s['avg_tracking_pct']:.0f}% "
                                      f"(target {GOOD_TRACKING}%)."})
            if ex == "reaction" and s["avg_reaction_ms"] and s["avg_reaction_ms"] > GOOD_REACTION_MS:
                found.append({"exercise": ex, "issue": "reaction",
                              "severity": (s["avg_reaction_ms"] - GOOD_REACTION_MS) / 5,
                              "text": f"Average reaction time is {s['avg_reaction_ms']:.0f} ms "
                                      f"(target under {GOOD_REACTION_MS} ms)."})
            if s["avg_consistency"] is not None and s["avg_consistency"] < GOOD_CONSISTENCY \
                    and s["sessions"] >= 2:
                found.append({"exercise": ex, "issue": "consistency",
                              "severity": (GOOD_CONSISTENCY - s["avg_consistency"]) / 2,
                              "text": f"{name} consistency is {s['avg_consistency']:.0f}/100: "
                                      "your speed varies a lot between targets."})
            over, under = s["avg_overshoot_pct"], s["avg_undershoot_pct"]
            if over is not None and under is not None:
                if over - under >= OVERSHOOT_GAP:
                    found.append({"exercise": ex, "issue": "overshoot", "severity": over - under,
                                  "text": f"In {name} you overshoot ({over:.0f}% of shots) far more "
                                          f"than you undershoot ({under:.0f}%)."})
                elif under - over >= OVERSHOOT_GAP:
                    found.append({"exercise": ex, "issue": "undershoot", "severity": under - over,
                                  "text": f"In {name} you undershoot ({under:.0f}% of shots) far more "
                                          f"than you overshoot ({over:.0f}%)."})
        found += self.detail_weaknesses(days)
        return sorted(found, key=lambda w: -w["severity"])

    def detail_weaknesses(self, days: int = 30) -> list[dict]:
        """Rules on the 3D breakdowns stored with each session (flicks, direction changes)."""
        import json
        gaps, ratios = [], []
        for r in self.analytics.sessions(days=days, limit=60):
            try:
                d = json.loads(r["settings_json"]).get("details") or {}
            except ValueError:
                continue
            a, s = d.get("on_target_after_turn_pct"), d.get("on_target_steady_pct")
            if a is not None and s is not None:
                gaps.append(s - a)
            bins = d.get("flick_ttk_by_distance") or {}
            short = next((v["avg_ttk_ms"] for k, v in bins.items() if k.startswith("short")), None)
            long_ = next((v["avg_ttk_ms"] for k, v in bins.items() if k.startswith("long")), None)
            if short and long_:
                ratios.append(long_ / short)
        out = []
        if len(gaps) >= 2 and sum(gaps) / len(gaps) >= 15:
            g = sum(gaps) / len(gaps)
            out.append({"exercise": "w_reactive", "issue": "turns", "severity": g,
                        "text": f"In 3D tracking you are on target {g:.0f} points less in the 0.3 s "
                                "after a target changes direction than while it moves steadily."})
        if len(ratios) >= 2 and sum(ratios) / len(ratios) >= 2.2:
            q = sum(ratios) / len(ratios)
            out.append({"exercise": "w_wide", "issue": "long_flicks", "severity": (q - 1) * 10,
                        "text": f"Long flicks (>25°) take {q:.1f}× as long to kill as short ones (<10°)."})
        return out

    EXPLAIN = {
        "accuracy": "Slow down until you hit 80% or more, then add speed back. Accuracy built at "
                    "low speed carries over; speed built on misses does not.",
        "tracking": "Keep the crosshair glued to the target's centre and match its speed with "
                    "your arm, not your wrist. Anticipate direction changes rather than react late.",
        "reaction": "Rest your finger on the button, stay relaxed and focus on the centre of the "
                    "screen. Fatigue raises reaction time quickly; train in short blocks.",
        "consistency": "Aim for the same rhythm on every target. Uneven times usually mean "
                       "hesitating before clicking or rushing some flicks.",
        "overshoot": "You move past targets. Your sensitivity may be high for your control, or you "
                     "are tensing up. Try a slightly slower flick and let the crosshair settle.",
        "turns": "Watch the target's body, not your crosshair, and react to the change instead of "
                 "anticipating it. Reactive Track at a lower difficulty builds this.",
        "long_flicks": "Big flicks need your arm, not just your wrist. Practise Wide Flicks slowly, "
                       "then add speed; check your sensitivity isn't too low for large turns.",
        "undershoot": "You stop short of targets. Commit to the full flick, then micro-correct. "
                      "If it persists, your sensitivity may be too low for your arm movement.",
    }

    PLAN_FOR = {"accuracy": "precision", "tracking": "tracking", "reaction": "reaction",
                "consistency": "flick", "overshoot": "microflick", "undershoot": "flick",
                "turns": "tracking", "long_flicks": "flick"}

    def daily_plan(self, today: date | None = None) -> list[dict]:
        """5-step plan (~15 minutes) built from the current weaknesses."""
        plan = [{"exercise": "reaction", "minutes": 1, "why": "Warm-up and alertness check."}]
        used = {"reaction"}
        for w in self.weaknesses():
            ex = self.PLAN_FOR[w["issue"]]
            if w["exercise"] in EXERCISES and w["issue"] in ("accuracy", "consistency"):
                ex = w["exercise"]
            if ex not in used:
                plan.append({"exercise": ex, "minutes": 3, "why": w["text"]})
                used.add(ex)
            if len(plan) >= 4:
                break
        for ex in ("flick", "tracking", "switching", "microflick", "precision", "moving"):
            if len(plan) >= 5:
                break
            if ex not in used:
                plan.append({"exercise": ex, "minutes": 2, "why": "General maintenance."})
                used.add(ex)
        return plan

    def recommendations(self) -> list[str]:
        total = self.analytics.summary()["sessions"]
        if total == 0:
            return ["No training data yet. Start with one session of each Aim Lab exercise so "
                    "the coach can find your weak spots."]
        recs = [f"{w['text']} {self.EXPLAIN[w['issue']]}" for w in self.weaknesses()[:3]]
        rep = self.analytics.report("week")
        ch = rep["change"]
        if ch["avg_accuracy"] is not None:
            trend = "up" if ch["avg_accuracy"] >= 0 else "down"
            recs.append(f"Average accuracy is {trend} {abs(ch['avg_accuracy']):.1f} points "
                        "compared with last week.")
        if self.analytics.streak() == 0:
            recs.append("You have not trained today or yesterday. A short session keeps your streak.")
        return recs or ["No clear weakness right now. Raise the difficulty one level."]

    def long_term(self) -> str:
        m = self.analytics.report("month")
        cur, prev = m["current"], m["previous"]
        if not cur["sessions"]:
            return "No sessions in the last 30 days."
        parts = [f"Last 30 days: {cur['sessions']} sessions, {cur['minutes']} minutes."]
        if cur["avg_accuracy"] is not None:
            parts.append(f"Average accuracy {cur['avg_accuracy']:.1f}%")
        if prev["sessions"] and m["change"]["avg_accuracy"] is not None:
            parts.append(f"({m['change']['avg_accuracy']:+.1f} vs the 30 days before).")
        return " ".join(parts)

    # ---- question answering ----------------------------------------------
    def stats_context(self) -> str:
        s = self.analytics.summary(days=30)
        lines = [f"Sessions (30d): {s['sessions']}, avg accuracy {s['avg_accuracy']}, "
                 f"avg reaction {s['avg_reaction_ms']} ms, consistency {s['avg_consistency']}."]
        lines += [w["text"] for w in self.weaknesses()[:4]]
        return "\n".join(lines)

    def offline_answer(self, question: str) -> str:
        q = question.lower()
        if any(w in q for w in ("weak", "improve", "mistake", "wrong", "bad at")):
            ws = self.weaknesses()
            if not ws:
                return "I don't see a clear weakness in your stored sessions yet. " + \
                       " ".join(self.recommendations())
            return "\n".join(f"• {w['text']} {self.EXPLAIN[w['issue']]}" for w in ws[:4])
        if any(w in q for w in ("plan", "today", "routine", "what should i train")):
            return "Today's plan:\n" + "\n".join(
                f"{i}. {EXERCISES[p['exercise']].name} – {p['minutes']} min: {p['why']}"
                for i, p in enumerate(self.daily_plan(), 1))
        if any(w in q for w in ("progress", "improv", "trend", "month")):
            return self.long_term()
        snippets = self.knowledge.search(question)
        if snippets:
            return "From the local knowledge base:\n" + "\n".join(f"• {s}" for s in snippets)
        return ("I can answer questions about your training data (weaknesses, plans, progress) "
                "and about agents and maps in the local database. Try naming an agent, ability "
                "or map. For free-form answers, enable a local model in Settings.")

    def ask(self, question: str) -> tuple[str, str]:
        """Return (answer, source) where source is 'llm' or 'offline'. Never raises."""
        self._log("user", question)
        answer, source = None, "offline"
        if self.ai_config.get("llm_enabled"):
            try:
                client = OllamaClient.from_config(self.ai_config)
                kb = "\n".join(self.knowledge.search(question)) or "(no matching entries)"
                history = self.db.query(
                    "SELECT role, content FROM coach_messages ORDER BY id DESC LIMIT 7")[1:][::-1]
                messages = [{"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "system", "content": f"Player stats:\n{self.stats_context()}"
                                                          f"\n\nKnowledge:\n{kb}"}]
                messages += [{"role": h["role"], "content": h["content"]} for h in history]
                messages.append({"role": "user", "content": question})
                answer, source = client.chat(messages), "llm"
            except LLMError as exc:
                answer = f"(Local model not used: {exc}. Answering with the offline coach.)\n\n" + \
                         self.offline_answer(question)
        if answer is None:
            answer = self.offline_answer(question)
        self._log("assistant", answer)
        return answer, source

    def history(self, limit: int = 50) -> list[dict]:
        return self.db.query("SELECT * FROM coach_messages ORDER BY id DESC LIMIT ?", [limit])[::-1]

    def _log(self, role: str, content: str) -> None:
        self.db.insert("coach_messages", {"at": now_iso(), "role": role, "content": content})
