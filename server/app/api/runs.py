from __future__ import annotations

import asyncio

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.core.paths import project_path
from app.schemas.dto import RunCreate
from app.services import (
    file_service,
    model_config_service,
    project_service,
    run_service,
    skill_service,
)
from app.services.generic_agent_runner import MockGenericAgentRunner
from app.services.log_stream_service import stream_run_events


router = APIRouter(tags=["runs"])


@router.post("/projects/{project_id}/runs")
async def create_run(project_id: str, payload: RunCreate):
    project_service.get_project(project_id)
    run = run_service.create_run(
        project_id,
        payload.task,
        payload.model_config_id,
        payload.skill_id,
    )
    model = model_config_service.get_model(project_id, payload.model_config_id, mask_key=False)
    skill = skill_service.get_skill(project_id, payload.skill_id)
    files = file_service.list_files(project_id)
    runner = MockGenericAgentRunner()
    asyncio.create_task(
        runner.run(
            project_id=project_id,
            run_id=run["id"],
            task=payload.task,
            workspace_path=str(project_path(project_id)),
            model_config=model,
            skill_config=skill,
            uploaded_files=files,
        )
    )
    return run


@router.get("/projects/{project_id}/runs")
def list_project_runs(project_id: str):
    project_service.get_project(project_id)
    return run_service.list_runs(project_id)


@router.get("/runs/{run_id}")
def get_run(run_id: str):
    return run_service.get_run(run_id)


@router.get("/runs/{run_id}/events")
def list_run_events(run_id: str):
    run_service.get_run(run_id)
    return run_service.list_run_events(run_id)


@router.get("/runs/{run_id}/logs")
def list_run_logs(run_id: str):
    run_service.get_run(run_id)
    return run_service.list_run_logs(run_id)


@router.get("/runs/{run_id}/stream")
def stream_run(run_id: str):
    run_service.get_run(run_id)
    return StreamingResponse(
        stream_run_events(run_id),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
