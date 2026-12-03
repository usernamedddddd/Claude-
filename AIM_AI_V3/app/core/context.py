"""Wires the services together once; UI pages receive this object."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.ai_coach.coach import Coach
from app.analytics.service import Analytics
from app.database.db import Database
from app.lineups.repo import LineupRepo
from app.maps.knowledge import Knowledge
from app.missions.service import Progression
from app.playbook.repo import PlaybookRepo
from app.strategies.repo import StrategyRepo

from . import paths
from .config import Config


@dataclass
class AppContext:
    config: Config
    db: Database
    knowledge: Knowledge
    analytics: Analytics
    lineups: LineupRepo
    strategies: StrategyRepo
    playbook: PlaybookRepo
    progression: Progression
    coach: Coach

    @classmethod
    def create(cls, home: Path | None = None) -> "AppContext":
        user = home or paths.user_dir()
        user.mkdir(parents=True, exist_ok=True)
        config = Config(user / "settings.json")
        db = Database(user / "aimai.sqlite3")
        knowledge = Knowledge(db)
        analytics = Analytics(db)
        return cls(
            config=config, db=db, knowledge=knowledge, analytics=analytics,
            lineups=LineupRepo(db, user / "custom_lineups"),
            strategies=StrategyRepo(db),
            playbook=PlaybookRepo(db),
            progression=Progression(db, analytics, knowledge),
            coach=Coach(db, analytics, knowledge, config.data["ai"]),
        )
