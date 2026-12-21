"""SQLAlchemy base, engine, and session management."""
from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import get_settings

settings = get_settings()
DATABASE_URL = settings.database_url

# Ensure SQLite directory exists
if DATABASE_URL.startswith("sqlite"):
    # sqlite:///./data/cart3r_creator.db  →  data/
    path_part = DATABASE_URL.replace("sqlite:///", "", 1)
    if path_part.startswith("./"):
        path_part = path_part[2:]
    db_path = Path(path_part)
    if db_path.parent and str(db_path.parent) not in (".", ""):
        db_path.parent.mkdir(parents=True, exist_ok=True)

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create tables if they do not exist. Prefer Alembic in production."""
    from app.models import subscriber, draft, payment, activity, order  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _add_missing_columns()


def _add_missing_columns() -> None:
    """Add columns introduced after v2.0 to existing databases.

    shortcut: additive-only ALTER TABLE, upgrade to Alembic revisions before renaming or dropping columns.
    """
    insp = inspect(engine)
    with engine.begin() as conn:
        for table in Base.metadata.sorted_tables:
            if not insp.has_table(table.name):
                continue
            existing = {c["name"] for c in insp.get_columns(table.name)}
            for col in table.columns:
                if col.name in existing:
                    continue
                ddl_type = col.type.compile(dialect=engine.dialect)
                default = ""
                if col.default is not None and not callable(col.default.arg):
                    val = col.default.arg
                    default = f" DEFAULT {str(val).upper() if isinstance(val, bool) else repr(val)}"
                conn.execute(text(f'ALTER TABLE {table.name} ADD COLUMN {col.name} {ddl_type}{default}'))
                if col.unique or col.index:
                    unique = "UNIQUE " if col.unique else ""
                    conn.execute(
                        text(f"CREATE {unique}INDEX IF NOT EXISTS ix_{table.name}_{col.name} ON {table.name} ({col.name})")
                    )
