from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import FileResponse

from app.services import artifact_service, project_service, run_service


router = APIRouter(tags=["artifacts"])


@router.get("/runs/{run_id}/artifacts")
def list_run_artifacts(run_id: str):
    run_service.get_run(run_id)
    return artifact_service.list_run_artifacts(run_id)


@router.get("/projects/{project_id}/artifacts")
def list_project_artifacts(project_id: str):
    project_service.get_project(project_id)
    return artifact_service.list_project_artifacts(project_id)


@router.get("/artifacts/{artifact_id}/download")
def download_artifact(artifact_id: str):
    artifact, path = artifact_service.get_artifact_file(artifact_id)
    return FileResponse(path, filename=artifact["name"])


@router.get("/artifacts/{artifact_id}/path")
def artifact_path(artifact_id: str):
    return artifact_service.artifact_path_response(artifact_id)
