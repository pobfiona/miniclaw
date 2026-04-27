from __future__ import annotations

from pathlib import Path

from .config import settings
from .security import assert_safe_id, ensure_within


REPO_ROOT = Path(__file__).resolve().parents[3]
WORKSPACE_ROOT = REPO_ROOT / "workspace"
DATABASE_PATH = WORKSPACE_ROOT / settings.database_name
PROJECTS_ROOT = WORKSPACE_ROOT / "projects"
GLOBAL_SKILLS_ROOT = WORKSPACE_ROOT / "global_skills"
LOGS_ROOT = WORKSPACE_ROOT / "logs"
ARTIFACTS_ROOT = WORKSPACE_ROOT / "artifacts"
VENDOR_GENERIC_AGENT_ROOT = REPO_ROOT / "vendor" / "GenericAgent"


def ensure_base_directories() -> None:
    for path in [
        WORKSPACE_ROOT,
        PROJECTS_ROOT,
        GLOBAL_SKILLS_ROOT,
        LOGS_ROOT,
        ARTIFACTS_ROOT,
        VENDOR_GENERIC_AGENT_ROOT,
    ]:
        path.mkdir(parents=True, exist_ok=True)


def project_path(project_id: str) -> Path:
    assert_safe_id(project_id, "project_id")
    return ensure_within(PROJECTS_ROOT, PROJECTS_ROOT / project_id)


def project_input_path(project_id: str) -> Path:
    path = project_path(project_id) / "input"
    return ensure_within(PROJECTS_ROOT, path)


def project_runs_path(project_id: str) -> Path:
    path = project_path(project_id) / "runs"
    return ensure_within(PROJECTS_ROOT, path)


def project_run_path(project_id: str, run_id: str) -> Path:
    assert_safe_id(run_id, "run_id")
    path = project_runs_path(project_id) / run_id
    return ensure_within(PROJECTS_ROOT, path)


def project_artifacts_path(project_id: str, run_id: str | None = None) -> Path:
    path = project_path(project_id) / "artifacts"
    if run_id:
        assert_safe_id(run_id, "run_id")
        path = path / run_id
    return ensure_within(PROJECTS_ROOT, path)


def relative_to_workspace(path: Path) -> str:
    safe_path = ensure_within(WORKSPACE_ROOT, path)
    return safe_path.relative_to(WORKSPACE_ROOT).as_posix()


def workspace_file_from_relative(relative_path: str) -> Path:
    path = WORKSPACE_ROOT / relative_path
    return ensure_within(WORKSPACE_ROOT, path)
