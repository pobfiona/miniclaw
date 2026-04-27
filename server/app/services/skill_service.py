from __future__ import annotations

from uuid import uuid4

from fastapi import HTTPException

from app.core.security import assert_safe_id
from app.db.database import execute, fetch_all, fetch_one, now_iso


ALLOWED_SOURCES = {"local", "generic_agent", "clawhub_imported"}
ALLOWED_RISKS = {"low", "medium", "high"}


def list_skills(project_id: str) -> list[dict]:
    assert_safe_id(project_id, "project_id")
    return fetch_all(
        "SELECT * FROM skills WHERE project_id = ? OR project_id IS NULL ORDER BY enabled DESC, updated_at DESC",
        (project_id,),
    )


def get_skill(project_id: str, skill_id: str | None) -> dict | None:
    assert_safe_id(project_id, "project_id")
    if not skill_id:
        return fetch_one(
            "SELECT * FROM skills WHERE (project_id = ? OR project_id IS NULL) AND enabled = 1 ORDER BY updated_at DESC LIMIT 1",
            (project_id,),
        )
    assert_safe_id(skill_id, "skill_id")
    return fetch_one(
        "SELECT * FROM skills WHERE id = ? AND (project_id = ? OR project_id IS NULL)",
        (skill_id, project_id),
    )


def create_skill(project_id: str, payload: dict) -> dict:
    assert_safe_id(project_id, "project_id")
    source = payload.get("source") or "local"
    risk = payload.get("risk_level") or "low"
    if source not in ALLOWED_SOURCES:
        raise HTTPException(status_code=400, detail="Unsupported skill source")
    if risk not in ALLOWED_RISKS:
        raise HTTPException(status_code=400, detail="Unsupported risk level")
    skill_id = uuid4().hex
    ts = now_iso()
    enabled = 1 if payload.get("enabled", True) else 0
    execute(
        """
        INSERT INTO skills
        (id, project_id, name, display_name, source, path, enabled, risk_level, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            skill_id,
            project_id,
            payload["name"],
            payload.get("display_name"),
            source,
            payload.get("path"),
            enabled,
            risk,
            ts,
            ts,
        ),
    )
    return get_skill(project_id, skill_id)


def update_skill(project_id: str, skill_id: str, payload: dict) -> dict:
    assert_safe_id(project_id, "project_id")
    assert_safe_id(skill_id, "skill_id")
    existing = get_skill(project_id, skill_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Skill not found")
    data = dict(existing)
    data.update({key: value for key, value in payload.items() if value is not None})
    source = data.get("source") or "local"
    risk = data.get("risk_level") or "low"
    if source not in ALLOWED_SOURCES:
        raise HTTPException(status_code=400, detail="Unsupported skill source")
    if risk not in ALLOWED_RISKS:
        raise HTTPException(status_code=400, detail="Unsupported risk level")
    ts = now_iso()
    execute(
        """
        UPDATE skills
        SET name = ?, display_name = ?, source = ?, path = ?, enabled = ?, risk_level = ?, updated_at = ?
        WHERE id = ? AND project_id = ?
        """,
        (
            data["name"],
            data.get("display_name"),
            source,
            data.get("path"),
            1 if data.get("enabled") else 0,
            risk,
            ts,
            skill_id,
            project_id,
        ),
    )
    return get_skill(project_id, skill_id)
