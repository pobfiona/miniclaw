from __future__ import annotations

from fastapi import APIRouter

from app.schemas.dto import SkillCreate, SkillUpdate
from app.services import project_service, skill_service


router = APIRouter(prefix="/projects/{project_id}/skills", tags=["skills"])


@router.get("")
def list_skills(project_id: str):
    project_service.get_project(project_id)
    return skill_service.list_skills(project_id)


@router.post("")
def create_skill(project_id: str, payload: SkillCreate):
    project_service.get_project(project_id)
    return skill_service.create_skill(project_id, payload.model_dump())


@router.put("/{skill_id}")
def update_skill(project_id: str, skill_id: str, payload: SkillUpdate):
    project_service.get_project(project_id)
    return skill_service.update_skill(
        project_id,
        skill_id,
        payload.model_dump(exclude_unset=True),
    )
