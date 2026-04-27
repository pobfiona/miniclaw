from __future__ import annotations

from uuid import uuid4

from fastapi import HTTPException

from app.core.security import assert_safe_id, without_secret_api_key
from app.db.database import execute, fetch_all, fetch_one, now_iso


def _mask_many(rows: list[dict]) -> list[dict]:
    return [without_secret_api_key(row) for row in rows]


def list_models(project_id: str, mask_keys: bool = True) -> list[dict]:
    assert_safe_id(project_id, "project_id")
    rows = fetch_all(
        "SELECT * FROM model_configs WHERE project_id = ? ORDER BY is_default DESC, updated_at DESC",
        (project_id,),
    )
    return _mask_many(rows) if mask_keys else rows


def get_model(project_id: str, model_id: str | None, mask_key: bool = True) -> dict | None:
    assert_safe_id(project_id, "project_id")
    if model_id:
        assert_safe_id(model_id, "model_id")
        row = fetch_one(
            "SELECT * FROM model_configs WHERE project_id = ? AND id = ?",
            (project_id, model_id),
        )
    else:
        row = fetch_one(
            "SELECT * FROM model_configs WHERE project_id = ? ORDER BY is_default DESC, updated_at DESC LIMIT 1",
            (project_id,),
        )
    if not row:
        return None
    return without_secret_api_key(row) if mask_key else row


def create_model(project_id: str, payload: dict) -> dict:
    assert_safe_id(project_id, "project_id")
    model_id = uuid4().hex
    ts = now_iso()
    is_default = 1 if payload.get("is_default") else 0
    if is_default:
        execute("UPDATE model_configs SET is_default = 0 WHERE project_id = ?", (project_id,))
    execute(
        """
        INSERT INTO model_configs
        (id, project_id, name, provider, base_url, model_name, api_key, temperature, max_tokens, is_default, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            model_id,
            project_id,
            payload["name"],
            payload.get("provider") or "openai-compatible",
            payload.get("base_url"),
            payload.get("model_name"),
            payload.get("api_key"),
            payload.get("temperature", 0.3),
            payload.get("max_tokens", 8192),
            is_default,
            ts,
            ts,
        ),
    )
    return get_model(project_id, model_id)


def update_model(project_id: str, model_id: str, payload: dict) -> dict:
    assert_safe_id(project_id, "project_id")
    assert_safe_id(model_id, "model_id")
    existing = get_model(project_id, model_id, mask_key=False)
    if not existing:
        raise HTTPException(status_code=404, detail="Model config not found")
    data = dict(existing)
    data.update({key: value for key, value in payload.items() if value is not None})
    is_default = 1 if data.get("is_default") else 0
    if is_default:
        execute(
            "UPDATE model_configs SET is_default = 0 WHERE project_id = ? AND id != ?",
            (project_id, model_id),
        )
    ts = now_iso()
    execute(
        """
        UPDATE model_configs
        SET name = ?, provider = ?, base_url = ?, model_name = ?, api_key = ?,
            temperature = ?, max_tokens = ?, is_default = ?, updated_at = ?
        WHERE project_id = ? AND id = ?
        """,
        (
            data["name"],
            data["provider"],
            data.get("base_url"),
            data.get("model_name"),
            data.get("api_key"),
            data.get("temperature", 0.3),
            data.get("max_tokens", 8192),
            is_default,
            ts,
            project_id,
            model_id,
        ),
    )
    return get_model(project_id, model_id)
