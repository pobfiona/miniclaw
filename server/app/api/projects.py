from __future__ import annotations

from fastapi import APIRouter

from app.schemas.dto import ProjectCreate
from app.services import project_service


router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("")
def list_projects():
    return project_service.list_projects()


@router.post("")
def create_project(payload: ProjectCreate):
    return project_service.create_project(payload.name, payload.description)


@router.get("/{project_id}")
def get_project(project_id: str):
    return project_service.get_project(project_id)


@router.delete("/{project_id}")
def delete_project(project_id: str):
    return project_service.delete_project(project_id)
