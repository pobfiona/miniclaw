from __future__ import annotations

from uuid import uuid4

from app.core.security import assert_safe_id
from app.db.database import execute, fetch_all, now_iso


def list_memories(project_id: str) -> list[dict]:
    assert_safe_id(project_id, "project_id")
    return fetch_all(
        "SELECT * FROM memories WHERE project_id = ? ORDER BY updated_at DESC",
        (project_id,),
    )


def create_memory(project_id: str, payload: dict) -> dict:
    assert_safe_id(project_id, "project_id")
    memory_id = uuid4().hex
    ts = now_iso()
    execute(
        """
        INSERT INTO memories (id, project_id, type, title, content, tags, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            memory_id,
            project_id,
            payload.get("type") or "project",
            payload["title"],
            payload["content"],
            payload.get("tags"),
            ts,
            ts,
        ),
    )
    return fetch_all("SELECT * FROM memories WHERE id = ?", (memory_id,))[0]
