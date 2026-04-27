from __future__ import annotations

from fastapi import APIRouter

from app.schemas.dto import MemoryCreate
from app.services import memory_service, project_service


router = APIRouter(prefix="/projects/{project_id}/memories", tags=["memories"])


@router.get("")
def list_memories(project_id: str):
    project_service.get_project(project_id)
    return memory_service.list_memories(project_id)


@router.post("")
def create_memory(project_id: str, payload: MemoryCreate):
    project_service.get_project(project_id)
    return memory_service.create_memory(project_id, payload.model_dump())
