from __future__ import annotations

from uuid import uuid4

from fastapi import HTTPException

from app.core.paths import project_artifacts_path, project_input_path, project_path, project_runs_path
from app.core.security import assert_safe_id
from app.db.database import execute, fetch_all, fetch_one, now_iso


def _ensure_project_dirs(project_id: str) -> None:
    for path in [
        project_path(project_id),
        project_input_path(project_id),
        project_runs_path(project_id),
        project_artifacts_path(project_id),
    ]:
        path.mkdir(parents=True, exist_ok=True)


def list_projects() -> list[dict]:
    return fetch_all("SELECT * FROM projects ORDER BY updated_at DESC")


def get_project(project_id: str) -> dict:
    assert_safe_id(project_id, "project_id")
    project = fetch_one("SELECT * FROM projects WHERE id = ?", (project_id,))
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    _ensure_project_dirs(project_id)
    return project


def create_project(name: str, description: str | None = None) -> dict:
    project_id = uuid4().hex
    ts = now_iso()
    execute(
        """
        INSERT INTO projects (id, name, description, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (project_id, name, description, ts, ts),
    )
    _ensure_project_dirs(project_id)
    return get_project(project_id)


def delete_project(project_id: str) -> dict:
    project = get_project(project_id)
    execute("DELETE FROM projects WHERE id = ?", (project_id,))
    return project


def seed_default_project() -> dict:
    projects = list_projects()
    if projects:
        for project in projects:
            _ensure_project_dirs(project["id"])
        return projects[0]
    project = create_project("默认项目", "Mini Harness v0.1 本地默认项目")
    _seed_project_defaults(project["id"])
    return project


def _seed_project_defaults(project_id: str) -> None:
    ts = now_iso()
    model_id = uuid4().hex
    skill_id = uuid4().hex
    memory_id = uuid4().hex
    execute(
        """
        INSERT INTO model_configs
        (id, project_id, name, provider, base_url, model_name, api_key, temperature, max_tokens, is_default, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            model_id,
            project_id,
            "OpenAI Compatible",
            "openai-compatible",
            "https://api.openai.com/v1",
            "gpt-4.1-mini",
            None,
            0.3,
            8192,
            1,
            ts,
            ts,
        ),
    )
    execute(
        """
        INSERT INTO skills
        (id, project_id, name, display_name, source, path, enabled, risk_level, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            skill_id,
            project_id,
            "general_mock_skill",
            "通用 Mock 技能",
            "local",
            "workspace/global_skills/general_mock_skill",
            1,
            "low",
            ts,
            ts,
        ),
    )
    execute(
        """
        INSERT INTO memories (id, project_id, type, title, content, tags, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            memory_id,
            project_id,
            "project",
            "v0.1 原则",
            "Mini Harness v0.1 只实现 Web/Core 外壳和 MockGenericAgentRunner，不真实调用 GenericAgent。",
            "v0.1,mock,generic-agent",
            ts,
            ts,
        ),
    )
