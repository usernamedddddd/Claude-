"""Agent 1 — Trend Researcher, Agent 2 — Content Strategist."""
from __future__ import annotations

import datetime as dt
import math
import re
import time
import xml.etree.ElementTree as ET

from ..models import FORMATS, ConceptBatch, TrendItem
from .base import Agent
from .offline import BANK, niche_bank, offline_concepts

NICHE_KEYWORDS = {
    "science facts": ["science", "study", "research", "scientist", "chemistry", "physics", "biology", "dna", "brain", "virus"],
    "space": ["nasa", "space", "moon", "mars", "star", "planet", "galaxy", "rocket", "spacex", "comet", "eclipse", "asteroid"],
    "history mysteries": ["history", "ancient", "war", "king", "queen", "empire", "pyramid", "archaeolog", "medieval", "titanic"],
    "productivity": ["productivity", "habit", "focus", "work", "career", "study", "ai", "app", "time"],
    "animals": ["animal", "dog", "cat", "bird", "whale", "shark", "zoo", "wildlife", "species"],
    "motivation": ["motivation", "success", "olympic", "record", "champion", "comeback", "goal"],
}
STOP_TITLES = re.compile(r"^(Main_Page|Special:|Wikipedia:|File:|Portal:|Help:|Talk:|-$|Cleopatra_\(disambiguation\))")


def classify_niche(title: str, niches: list[str]) -> str:
    t = title.lower()
    best, hits = "", 0
    for niche in niches:
        kws = NICHE_KEYWORDS.get(niche, niche.lower().split())
        h = sum(1 for k in kws if k in t)
        if h > hits:
            best, hits = niche, h
    return best


class TrendResearcher(Agent):
    name = "trend_researcher"
    title = "Trend Researcher"
    description = "Pulls trending topics from public sources and scores them against your niches."

    def execute(self, project_id=None, force: bool = False):
        last = self.db.get_setting("trends_fetched_at", 0)
        if not force and time.time() - last < 6 * 3600:
            return {"skipped": "fresh", "count": len(self.recent())}
        niches = self.ctx.ops("niches", [])
        sources = self.ctx.ops("trend_sources", ["evergreen"])
        found: list[TrendItem] = []
        errors = {}
        for src in sources:
            fn = getattr(self, f"_src_{src}", None)
            if not fn:
                continue
            try:
                found += fn()
            except Exception as e:  # one failing source must not stop research
                errors[src] = f"{type(e).__name__}: {e}"[:200]
                self.log(f"source {src} failed: {errors[src]}", "warning")
        stored = 0
        now = time.time()
        for item in found:
            item.niche = item.niche or classify_niche(item.title, niches)
            self.db.execute(
                "INSERT INTO trends(source,title,url,score,niche,fetched_at) VALUES(?,?,?,?,?,?) "
                "ON CONFLICT(source,title) DO UPDATE SET score=excluded.score, fetched_at=excluded.fetched_at, niche=excluded.niche",
                (item.source, item.title, item.url, item.score, item.niche, now))
            stored += 1
        self.db.set_setting("trends_fetched_at", now)
        return {"stored": stored, "errors": errors}

    def recent(self, hours: float = 48) -> list[dict]:
        return self.db.query("SELECT * FROM trends WHERE fetched_at > ? ORDER BY score DESC LIMIT 200", (time.time() - hours * 3600,))

    # ---- sources ----------------------------------------------------------
    def _src_google_trends(self) -> list[TrendItem]:
        with self.ctx.http() as c:
            r = c.get("https://trends.google.com/trending/rss", params={"geo": "US"})
            r.raise_for_status()
        root = ET.fromstring(r.content)
        ns = {"ht": "https://trends.google.com/trending/rss"}
        out = []
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            traffic = it.findtext("ht:approx_traffic", default="", namespaces=ns) or ""
            n = int(re.sub(r"\D", "", traffic) or 0) * (1000 if "K" in traffic else 1_000_000 if "M" in traffic else 1)
            if title:
                out.append(TrendItem(source="google_trends", title=title, url=it.findtext("link") or "",
                                     score=round(min(100, 20 * math.log10(max(n, 10))), 1)))
        return out

    def _src_wikipedia(self) -> list[TrendItem]:
        day = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=1)
        url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{day:%Y/%m/%d}"
        with self.ctx.http() as c:
            r = c.get(url)
            r.raise_for_status()
        arts = r.json()["items"][0]["articles"]
        out = []
        for a in arts[:60]:
            name = a["article"]
            if STOP_TITLES.match(name):
                continue
            out.append(TrendItem(source="wikipedia", title=name.replace("_", " "),
                                 url=f"https://en.wikipedia.org/wiki/{name}",
                                 score=round(min(100, 15 * math.log10(max(a["views"], 10))), 1)))
        return out[:40]

    def _src_hackernews(self) -> list[TrendItem]:
        with self.ctx.http() as c:
            ids = c.get("https://hacker-news.firebaseio.com/v0/topstories.json").json()[:15]
            out = []
            for i in ids:
                it = c.get(f"https://hacker-news.firebaseio.com/v0/item/{i}.json").json() or {}
                if it.get("title"):
                    out.append(TrendItem(source="hackernews", title=it["title"], url=it.get("url", ""),
                                         score=round(min(100, 25 * math.log10(max(it.get("score", 1), 10))), 1),
                                         niche=""))
        return out

    def _src_evergreen(self) -> list[TrendItem]:
        out = []
        for niche in self.ctx.ops("niches", []) or list(BANK):
            for item in niche_bank(niche):
                out.append(TrendItem(source="evergreen", title=item["topic"], score=30, niche=niche))
        return out


HOOK_PATTERNS = {
    "question": re.compile(r"\?$"),
    "number": re.compile(r"\b\d+\b|\b(three|five|ten)\b", re.I),
    "curiosity": re.compile(r"\b(nobody|secret|never|won't believe|truth|weird|hidden|actually|wait)\b", re.I),
    "direct": re.compile(r"\byou(r)?\b", re.I),
    "command": re.compile(r"^(stop|don't|never|watch)\b", re.I),
}


def hook_types(hook: str) -> list[str]:
    return [k for k, p in HOOK_PATTERNS.items() if p.search(hook.strip())]


def hook_score(hook: str) -> float:
    words = len(hook.split())
    s = 0.45
    s += 0.15 if 5 <= words <= 14 else -0.1
    s += 0.1 * len(hook_types(hook))
    return max(0.0, min(1.0, s))


STOP = {"the", "a", "an", "of", "about", "to", "is", "that", "and", "in", "on", "for", "you", "your"}


def _terms(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower())) - STOP


def novelty(title: str, past: list[str]) -> float:
    a = _terms(title)
    if not a or not past:
        return 1.0
    sim = max(len(a & (b := _terms(p))) / max(1, len(a | b)) for p in past)
    return round(1 - sim, 3)


class ContentStrategist(Agent):
    name = "strategist"
    title = "Content Strategist"
    description = "Generates original concepts from trends + niches, scores them and fills the calendar slots."

    def execute(self, project_id=None, account_id: int = 1, count: int = 6, formats: list[str] | None = None):
        niches = self.ctx.ops("niches", [])
        formats = formats or [s.get("format", "facts") for s in self.ctx.ops("slots", [])] or ["facts"]
        formats = [f for f in formats if f in FORMATS] or ["facts"]
        past = [r["title"] for r in self.db.query("SELECT title FROM concepts WHERE account_id=? ORDER BY id DESC LIMIT 300", (account_id,))]
        trends = self.db.query("SELECT * FROM trends WHERE fetched_at > ? ORDER BY score DESC LIMIT 40", (time.time() - 48 * 3600,))
        insights = self.ctx.ops("learned_weights", {}) or {}

        if self.ctx.llm:
            concepts = self._llm_concepts(niches, formats, trends, past, insights, count)
            source = "claude"
        else:
            concepts = [c.model_dump() for c in offline_concepts(niches, formats, {p.lower() for p in past}, count,
                                                                 seed=str(time.time() // 3600))]
            source = "offline"

        trend_by_title = {t["title"].lower(): t for t in trends}
        ids = []
        for c in concepts:
            tr = trend_by_title.get((c.get("trend_title") or "").lower())
            breakdown = self.score(c, tr, past, insights, niches)
            score = round(100 * sum(breakdown[k] * w for k, w in WEIGHTS.items()), 1)
            ids.append(self.db.insert("concepts", account_id=account_id, trend_id=tr["id"] if tr else None,
                                      title=c["title"], format=c["format"], niche=c.get("niche", ""), hook=c["hook"],
                                      angle=c.get("angle", ""), score=score, breakdown=breakdown, status="proposed",
                                      created_at=time.time()))
            past.append(c["title"])
        return {"created": len(ids), "source": source, "ids": ids}

    def score(self, c: dict, trend: dict | None, past: list[str], insights: dict, niches: list[str]) -> dict:
        fmt_mult = insights.get("format", {}).get(c["format"], 1.0)
        hook_mult = max([insights.get("hook", {}).get(h, 1.0) for h in hook_types(c["hook"])] or [1.0])
        return {
            "trend": round((trend["score"] / 100) if trend else 0.3, 3),
            "hook": round(min(1.0, hook_score(c["hook"]) * hook_mult), 3),
            "novelty": novelty(c["title"], past),
            "niche_fit": 1.0 if c.get("niche") in niches else 0.5,
            "format_perf": round(min(1.0, 0.6 * fmt_mult), 3),
        }

    def _llm_concepts(self, niches, formats, trends, past, insights, count) -> list[dict]:
        trend_lines = "\n".join(f"- {t['title']} (source {t['source']}, score {t['score']}, niche {t['niche'] or 'none'})" for t in trends[:30])
        system = (
            "You are the content strategist of a TikTok studio that makes original animated short videos. "
            "You turn trends into ORIGINAL concepts: never copy another creator's video, sound or script, and never "
            "depict real private individuals. Avoid medical, legal and financial advice, tragedies, and anything needing "
            "breaking-news accuracy. Prefer evergreen angles a trend makes timely."
        )
        prompt = (
            f"Niches: {', '.join(niches)}\nFormats to cover (one concept each, then repeat): {', '.join(formats)}\n"
            f"Format meanings: animated_story=narrated animated tale; story_time=original first-person story in Reddit style "
            f"(fictional, clearly a story); top_list=countdown list; facts=surprising facts; educational=explainer; "
            f"motivational=mindset; comedy=character skit; character=recurring-character episode; cartoon=cartoon gag.\n"
            f"Trending topics:\n{trend_lines or '- (none fetched; use evergreen topics)'}\n"
            f"Past titles to avoid repeating:\n" + "\n".join(f"- {p}" for p in past[:40]) +
            f"\nPerformance insights (multipliers >1 = performs better): {insights or 'no data yet'}\n\n"
            f"Write {count} concepts. Each needs a hook (first spoken line, <= 14 words, creates curiosity in under 2 seconds), "
            f"an angle (the core payoff / fact / story beat), and trend_title set to the exact trending topic title used, or ''."
        )
        batch = self.ctx.llm.structured(system, prompt, ConceptBatch, effort="low", fast=True)
        return [c.model_dump() for c in batch.concepts[:count]]


WEIGHTS = {"trend": 0.25, "hook": 0.25, "novelty": 0.2, "niche_fit": 0.15, "format_perf": 0.15}
