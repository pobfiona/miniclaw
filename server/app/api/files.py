from __future__ import annotations

from fastapi import APIRouter, File, UploadFile

from app.services import file_service, project_service


router = APIRouter(prefix="/projects/{project_id}/files", tags=["files"])


@router.post("/upload")
async def upload_file(project_id: str, file: UploadFile = File(...)):
    project_service.get_project(project_id)
    return await file_service.save_upload(project_id, file)


@router.get("")
def list_files(project_id: str):
    project_service.get_project(project_id)
    return file_service.list_files(project_id)
