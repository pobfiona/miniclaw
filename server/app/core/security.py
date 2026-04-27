from __future__ import annotations

import re
from pathlib import Path

from fastapi import HTTPException


SAFE_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def assert_safe_id(value: str, label: str) -> None:
    if not value or not SAFE_ID_RE.fullmatch(value):
        raise HTTPException(status_code=400, detail=f"Unsafe {label}")


def ensure_within(base: Path, path: Path) -> Path:
    base_resolved = base.resolve()
    path_resolved = path.resolve()
    if path_resolved != base_resolved and base_resolved not in path_resolved.parents:
        raise HTTPException(status_code=400, detail="Path traversal is not allowed")
    return path_resolved


def sanitize_filename(filename: str) -> str:
    raw_name = Path(filename or "upload.bin").name
    cleaned = re.sub(r"[^A-Za-z0-9._ -]", "_", raw_name).strip(" .")
    return cleaned or "upload.bin"


def mask_api_key(api_key: str | None) -> str | None:
    if not api_key:
        return None
    if len(api_key) <= 8:
        return "****"
    return f"{api_key[:4]}****{api_key[-4:]}"


def without_secret_api_key(row: dict) -> dict:
    data = dict(row)
    data["api_key"] = mask_api_key(data.get("api_key"))
    return data
