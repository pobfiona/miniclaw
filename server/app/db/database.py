from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from app.core.paths import DATABASE_PATH, ensure_base_directories


def now_iso() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat()


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    if row is None:
        return None
    return dict(row)


def rows_to_dicts(rows: list[sqlite3.Row]) -> list[dict]:
    return [dict(row) for row in rows]


def get_connection() -> sqlite3.Connection:
    ensure_base_directories()
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def db_connection() -> Iterator[sqlite3.Connection]:
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    ensure_base_directories()
    schema_path = Path(__file__).with_name("schema.sql")
    with db_connection() as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))


def fetch_one(query: str, params: tuple[Any, ...] = ()) -> dict | None:
    with db_connection() as conn:
        return row_to_dict(conn.execute(query, params).fetchone())


def fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict]:
    with db_connection() as conn:
        return rows_to_dicts(conn.execute(query, params).fetchall())


def execute(query: str, params: tuple[Any, ...] = ()) -> None:
    with db_connection() as conn:
        conn.execute(query, params)
