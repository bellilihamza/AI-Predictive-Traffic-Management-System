"""Database engine and session setup (SQLite by default, any SQLAlchemy URL works)."""

from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from src.config import PROJECT_ROOT
from src.database.models import Base

DEFAULT_DB_PATH = PROJECT_ROOT / "datasets" / "traffic.db"


def database_url(url: str | None = None, network: str | None = None) -> str:
    """Explicit URL, else DATABASE_URL env var, else the project SQLite file.

    Each network keeps its own default file (datasets/traffic.db for the single
    intersection, datasets/traffic_<network>.db otherwise), so histories of
    different networks can never be mixed in training.
    """
    if url:
        return url
    if os.environ.get("DATABASE_URL"):
        return os.environ["DATABASE_URL"]
    path = DEFAULT_DB_PATH if network in (None, "", "single") else DEFAULT_DB_PATH.with_name(f"traffic_{network}.db")
    return f"sqlite:///{path.as_posix()}"


def get_engine(url: str | None = None, network: str | None = None) -> Engine:
    url = database_url(url, network)
    if url.startswith("sqlite:///"):
        Path(url.removeprefix("sqlite:///")).parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(url, future=True)
    if url.startswith("sqlite"):
        @event.listens_for(engine, "connect")
        def _sqlite_pragmas(dbapi_conn, _record):  # pragma: no cover - trivial
            cur = dbapi_conn.cursor()
            cur.execute("PRAGMA foreign_keys=ON")
            cur.execute("PRAGMA journal_mode=WAL")
            cur.close()
    return engine


def init_db(engine: Engine) -> None:
    """Create all tables that do not exist yet."""
    Base.metadata.create_all(engine)


@contextmanager
def session_scope(engine: Engine) -> Iterator[Session]:
    """Transactional session: commit on success, roll back on error."""
    session = sessionmaker(bind=engine, future=True)()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
