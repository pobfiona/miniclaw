from __future__ import annotations

import json
from uuid import uuid4

from fastapi import HTTPException

from app.core.security import assert_safe_id
from app.db.database import execute, fetch_all, fetch_one, now_iso


def create_run(project_id: str, task: str, model_config_id: str | None, skill_id: str | None) -> dict:
    assert_safe_id(project_id, "project_id")
    if model_config_id:
        assert_safe_id(model_config_id, "model_config_id")
    if skill_id:
        assert_safe_id(skill_id, "skill_id")
    run_id = uuid4().hex
    ts = now_iso()
    execute(
        """
        INSERT INTO runs (id, project_id, task, model_config_id, skill_id, status, started_at, finished_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (run_id, project_id, task, model_config_id, skill_id, "queued", ts, None),
    )
    return get_run(run_id)


def get_run(run_id: str) -> dict:
    assert_safe_id(run_id, "run_id")
    run = fetch_one("SELECT * FROM runs WHERE id = ?", (run_id,))
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    return run


def list_runs(project_id: str) -> list[dict]:
    assert_safe_id(project_id, "project_id")
    return fetch_all(
        "SELECT * FROM runs WHERE project_id = ? ORDER BY started_at DESC",
        (project_id,),
    )


def update_run_status(run_id: str, status: str, finished: bool = False) -> None:
    assert_safe_id(run_id, "run_id")
    if finished:
        execute(
            "UPDATE runs SET status = ?, finished_at = ? WHERE id = ?",
            (status, now_iso(), run_id),
        )
    else:
        execute("UPDATE runs SET status = ? WHERE id = ?", (status, run_id))


def add_run_event(
    run_id: str,
    event_type: str,
    status: str,
    title: str,
    message: str | None = None,
    payload: dict | None = None,
) -> dict:
    assert_safe_id(run_id, "run_id")
    event_id = uuid4().hex
    execute(
        """
        INSERT INTO run_events (id, run_id, event_type, status, title, message, payload, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            run_id,
            event_type,
            status,
            title,
            message,
            json.dumps(payload or {}, ensure_ascii=False),
            now_iso(),
        ),
    )
    return fetch_one("SELECT * FROM run_events WHERE id = ?", (event_id,))


def list_run_events(run_id: str) -> list[dict]:
    assert_safe_id(run_id, "run_id")
    return fetch_all(
        "SELECT * FROM run_events WHERE run_id = ? ORDER BY created_at ASC",
        (run_id,),
    )


def add_generic_agent_log(run_id: str, stream: str, content: str) -> dict:
    assert_safe_id(run_id, "run_id")
    log_id = uuid4().hex
    execute(
        """
        INSERT INTO generic_agent_logs (id, run_id, stream, content, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (log_id, run_id, stream, content, now_iso()),
    )
    return fetch_one("SELECT * FROM generic_agent_logs WHERE id = ?", (log_id,))


def list_run_logs(run_id: str) -> list[dict]:
    assert_safe_id(run_id, "run_id")
    return fetch_all(
        "SELECT * FROM generic_agent_logs WHERE run_id = ? ORDER BY created_at ASC",
        (run_id,),
    )
