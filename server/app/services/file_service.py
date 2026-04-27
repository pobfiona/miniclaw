from __future__ import annotations

from uuid import uuid4

from fastapi import UploadFile

from app.core.paths import project_input_path, relative_to_workspace
from app.core.security import assert_safe_id, sanitize_filename
from app.db.database import execute, fetch_all, now_iso


def list_files(project_id: str) -> list[dict]:
    assert_safe_id(project_id, "project_id")
    return fetch_all(
        "SELECT * FROM files WHERE project_id = ? ORDER BY created_at DESC",
        (project_id,),
    )


async def save_upload(project_id: str, upload: UploadFile) -> dict:
    assert_safe_id(project_id, "project_id")
    input_dir = project_input_path(project_id)
    input_dir.mkdir(parents=True, exist_ok=True)
    original_name = sanitize_filename(upload.filename or "upload.bin")
    stored_name = f"{uuid4().hex}_{original_name}"
    stored_path = input_dir / stored_name
    content = await upload.read()
    stored_path.write_bytes(content)
    file_id = uuid4().hex
    ts = now_iso()
    execute(
        """
        INSERT INTO files (id, project_id, original_name, stored_name, relative_path, size, mime_type, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            file_id,
            project_id,
            original_name,
            stored_name,
            relative_to_workspace(stored_path),
            len(content),
            upload.content_type,
            ts,
        ),
    )
    return fetch_all("SELECT * FROM files WHERE id = ?", (file_id,))[0]
