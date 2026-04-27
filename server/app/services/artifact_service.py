from __future__ import annotations

from fastapi import HTTPException

from app.core.paths import workspace_file_from_relative
from app.core.security import assert_safe_id
from app.db.database import fetch_all, fetch_one


def list_project_artifacts(project_id: str) -> list[dict]:
    assert_safe_id(project_id, "project_id")
    return fetch_all(
        "SELECT * FROM artifacts WHERE project_id = ? ORDER BY created_at DESC",
        (project_id,),
    )


def list_run_artifacts(run_id: str) -> list[dict]:
    assert_safe_id(run_id, "run_id")
    return fetch_all(
        "SELECT * FROM artifacts WHERE run_id = ? ORDER BY created_at DESC",
        (run_id,),
    )


def get_artifact(artifact_id: str) -> dict:
    assert_safe_id(artifact_id, "artifact_id")
    artifact = fetch_one("SELECT * FROM artifacts WHERE id = ?", (artifact_id,))
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found")
    return artifact


def get_artifact_file(artifact_id: str):
    artifact = get_artifact(artifact_id)
    path = workspace_file_from_relative(artifact["relative_path"])
    if not path.exists() or not path.is_file():
        raise HTTPException(status_code=404, detail="Artifact file not found")
    return artifact, path


def artifact_path_response(artifact_id: str) -> dict:
    artifact = get_artifact(artifact_id)
    return {"artifact_id": artifact_id, "relative_path": artifact["relative_path"]}
