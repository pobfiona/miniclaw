from __future__ import annotations

from fastapi import APIRouter

from app.schemas.dto import ModelConfigCreate, ModelConfigUpdate
from app.services import model_config_service, project_service


router = APIRouter(prefix="/projects/{project_id}/models", tags=["models"])


@router.get("")
def list_models(project_id: str):
    project_service.get_project(project_id)
    return model_config_service.list_models(project_id)


@router.post("")
def create_model(project_id: str, payload: ModelConfigCreate):
    project_service.get_project(project_id)
    return model_config_service.create_model(project_id, payload.model_dump())


@router.put("/{model_id}")
def update_model(project_id: str, model_id: str, payload: ModelConfigUpdate):
    project_service.get_project(project_id)
    return model_config_service.update_model(
        project_id,
        model_id,
        payload.model_dump(exclude_unset=True),
    )
