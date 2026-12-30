"""Cost accounting: AI spend, tokens, images, video generation, compute, and cost per published video."""
from __future__ import annotations

import time

from .db import DB

CATEGORY = """CASE WHEN kind='llm' THEN 'llm' WHEN kind LIKE 'tts%' THEN 'tts' WHEN kind='image' THEN 'image'
                   WHEN kind='video' THEN 'video_gen' WHEN provider='compute' THEN 'compute' ELSE kind END"""


def project_cost(db: DB, project_id: int) -> dict:
    rows = db.query(f"SELECT {CATEGORY} cat, SUM(cost_usd) cost, SUM(tokens_in) tin, SUM(tokens_out) tout, SUM(units) units "
                    "FROM usage WHERE project_id=? GROUP BY cat", (project_id,))
    by = {r["cat"]: {"cost": round(r["cost"] or 0, 4), "tokens_in": r["tin"] or 0, "tokens_out": r["tout"] or 0,
                     "units": round(r["units"] or 0, 2)} for r in rows}
    return {"total": round(sum(v["cost"] for v in by.values()), 4), "by_category": by,
            "tokens": sum(v["tokens_in"] + v["tokens_out"] for v in by.values()),
            "compute_seconds": by.get("compute", {}).get("units", 0)}


def report(db: DB, days: int = 30) -> dict:
    since = time.time() - days * 86400
    cats = db.query(f"SELECT {CATEGORY} cat, ROUND(SUM(cost_usd),4) cost, SUM(tokens_in) tokens_in, SUM(tokens_out) tokens_out, "
                    "ROUND(SUM(units),1) units, COUNT(*) calls FROM usage WHERE ts > ? GROUP BY cat ORDER BY cost DESC", (since,))
    models = db.query("SELECT substr(detail,1,instr(detail||' ',' ')-1) model, COUNT(*) calls, SUM(tokens_in) tokens_in, "
                      "SUM(tokens_out) tokens_out, ROUND(SUM(cost_usd),4) cost FROM usage WHERE kind='llm' AND ts > ? "
                      "GROUP BY model ORDER BY cost DESC", (since,))
    total = sum(c["cost"] or 0 for c in cats)
    overhead = db.one("SELECT COALESCE(SUM(cost_usd),0) c FROM usage WHERE project_id IS NULL AND ts > ?", (since,))["c"]
    pub_ids = [r["project_id"] for r in db.query(
        "SELECT DISTINCT project_id FROM publications WHERE status IN ('published','sent_to_inbox') AND updated_at > ?", (since,))]
    produced = [r["id"] for r in db.query("SELECT id FROM projects WHERE video_path IS NOT NULL AND updated_at > ?", (since,))]
    direct = [project_cost(db, p)["total"] for p in pub_ids]
    per_video = [project_cost(db, p)["total"] for p in produced]
    return {
        "days": days,
        "total_usd": round(total, 4),
        "by_category": cats,
        "by_model": models,
        "tokens": {"in": sum(c["tokens_in"] or 0 for c in cats), "out": sum(c["tokens_out"] or 0 for c in cats)},
        "overhead_usd": round(overhead, 4),  # research, ideation: not tied to one video
        "published": len(pub_ids),
        "produced": len(produced),
        "avg_direct_cost_per_video": round(sum(per_video) / len(per_video), 4) if per_video else None,
        # all-in: every dollar spent in the window divided by what actually got published
        "cost_per_published_video": round(total / len(pub_ids), 4) if pub_ids else None,
        "avg_direct_cost_per_published": round(sum(direct) / len(direct), 4) if direct else None,
    }
