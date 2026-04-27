from __future__ import annotations

import asyncio
import json
import shutil
from abc import ABC, abstractmethod
from pathlib import Path
from uuid import uuid4

from app.core.paths import (
    project_artifacts_path,
    project_run_path,
    relative_to_workspace,
)
from app.core.security import without_secret_api_key
from app.db.database import execute, now_iso
from app.services.project_service import get_project
from app.services.run_service import (
    add_generic_agent_log,
    add_run_event,
    update_run_status,
)


class GenericAgentRunner(ABC):
    @abstractmethod
    async def run(
        self,
        project_id: str,
        run_id: str,
        task: str,
        workspace_path: str,
        model_config: dict | None,
        skill_config: dict | None,
        uploaded_files: list[dict],
    ) -> None:
        raise NotImplementedError


class MockGenericAgentRunner(GenericAgentRunner):
    async def run(
        self,
        project_id: str,
        run_id: str,
        task: str,
        workspace_path: str,
        model_config: dict | None,
        skill_config: dict | None,
        uploaded_files: list[dict],
    ) -> None:
        run_dir = project_run_path(project_id, run_id)
        artifact_dir = project_artifacts_path(project_id, run_id)
        run_dir.mkdir(parents=True, exist_ok=True)
        artifact_dir.mkdir(parents=True, exist_ok=True)

        try:
            update_run_status(run_id, "running")
            await self._step(run_id, "input", "success", "接收任务", task[:240])

            project = get_project(project_id)
            await self._step(
                run_id,
                "workspace",
                "success",
                "准备项目 workspace",
                f"workspace/projects/{project_id}",
            )

            await self._step(
                run_id,
                "files",
                "success",
                "读取上传文件列表",
                f"已读取 {len(uploaded_files)} 个上传文件",
                {"files": uploaded_files},
            )

            safe_model = without_secret_api_key(model_config) if model_config else None
            safe_skill = dict(skill_config) if skill_config else None
            (run_dir / "model_config_for_generic_agent.json").write_text(
                json.dumps(safe_model or {}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            await self._step(
                run_id,
                "model",
                "success",
                "读取模型配置",
                safe_model["name"] if safe_model else "未选择模型配置",
                {"model": safe_model},
            )

            await self._step(
                run_id,
                "skill",
                "success",
                "读取技能配置",
                safe_skill["display_name"] or safe_skill["name"] if safe_skill else "未选择技能配置",
                {"skill": safe_skill},
            )

            input_markdown = self._build_generic_agent_input(
                task=task,
                project=project,
                uploaded_files=uploaded_files,
                model_config=safe_model,
                skill_config=safe_skill,
                workspace_path=workspace_path,
            )
            input_path = run_dir / "generic_agent_input.md"
            input_path.write_text(input_markdown, encoding="utf-8")
            artifact_input_path = artifact_dir / "generic_agent_input.md"
            shutil.copyfile(input_path, artifact_input_path)
            self._register_artifact(project_id, run_id, artifact_input_path, "markdown")

            await self._step(
                run_id,
                "context",
                "success",
                "生成 GenericAgent 输入上下文",
                "已写入 generic_agent_input.md",
                {"relative_path": relative_to_workspace(input_path)},
            )

            await self._step(run_id, "runner", "running", "模拟调用 GenericAgent Runner", "Mock runner 正在执行")
            await self._log(run_id, "stdout", "MockGenericAgentRunner booted. No real GenericAgent process was started.")
            await asyncio.sleep(0.6)
            await self._log(run_id, "stdout", "Preparing project context, uploaded file index, selected model and skill metadata.")
            await asyncio.sleep(0.6)
            await self._log(run_id, "stdout", "Generating mock artifacts under the project artifact directory.")

            report_path = artifact_dir / "execution_report.md"
            report_path.write_text(
                self._build_execution_report(task, project, safe_model, safe_skill, uploaded_files),
                encoding="utf-8",
            )
            result_path = artifact_dir / "mock_result.txt"
            result_path.write_text(
                "\n".join(
                    [
                        "Mini Harness v0.1 mock result",
                        "",
                        f"Task: {task}",
                        "Result: MockGenericAgentRunner completed successfully.",
                        "Note: v0.1 does not execute real GenericAgent code or shell commands.",
                    ]
                ),
                encoding="utf-8",
            )
            self._register_artifact(project_id, run_id, report_path, "markdown")
            self._register_artifact(project_id, run_id, result_path, "text")

            await self._step(run_id, "logs", "success", "写入 GenericAgent mock 日志", "stdout 日志已登记")
            await self._step(
                run_id,
                "artifacts",
                "success",
                "登记产物到项目空间",
                "已生成 execution_report.md、generic_agent_input.md、mock_result.txt",
            )
            await self._step(run_id, "complete", "success", "完成任务", "MockGenericAgentRunner 已完成")
            await self._log(run_id, "stdout", "Mock run completed.")
            update_run_status(run_id, "completed", finished=True)
        except Exception as exc:
            await self._log(run_id, "stderr", f"Mock runner failed: {exc}")
            await self._step(run_id, "error", "failed", "运行失败", str(exc))
            update_run_status(run_id, "failed", finished=True)

    async def _step(
        self,
        run_id: str,
        event_type: str,
        status: str,
        title: str,
        message: str | None = None,
        payload: dict | None = None,
    ) -> None:
        add_run_event(run_id, event_type, status, title, message, payload)
        await asyncio.sleep(0.2)

    async def _log(self, run_id: str, stream: str, content: str) -> None:
        add_generic_agent_log(run_id, stream, content)

    def _register_artifact(self, project_id: str, run_id: str, path: Path, artifact_type: str) -> None:
        artifact_id = uuid4().hex
        execute(
            """
            INSERT INTO artifacts (id, project_id, run_id, name, artifact_type, relative_path, size, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                artifact_id,
                project_id,
                run_id,
                path.name,
                artifact_type,
                relative_to_workspace(path),
                path.stat().st_size,
                now_iso(),
            ),
        )

    def _build_generic_agent_input(
        self,
        task: str,
        project: dict,
        uploaded_files: list[dict],
        model_config: dict | None,
        skill_config: dict | None,
        workspace_path: str,
    ) -> str:
        files = "\n".join(
            f"- {item['original_name']} -> {item['relative_path']}" for item in uploaded_files
        ) or "- None"
        model = json.dumps(model_config or {}, ensure_ascii=False, indent=2)
        skill = json.dumps(skill_config or {}, ensure_ascii=False, indent=2)
        return f"""# GenericAgent Task Input

## User Task

{task}

## Project Context

- Project ID: {project["id"]}
- Project Name: {project["name"]}
- Description: {project.get("description") or ""}
- Workspace: {workspace_path}

## Uploaded Files

{files}

## Selected Model

```json
{model}
```

## Selected Skill

```json
{skill}
```

## Constraints

- Only read and write files under the current project workspace.
- Write generated results to the project artifacts directory.
- Do not access user home, .ssh, .env, browser cookies, or unrelated absolute paths.
- v0.1 uses MockGenericAgentRunner only; no real shell commands or GenericAgent execution are allowed.
"""

    def _build_execution_report(
        self,
        task: str,
        project: dict,
        model_config: dict | None,
        skill_config: dict | None,
        uploaded_files: list[dict],
    ) -> str:
        return f"""# Execution Report

## Summary

MockGenericAgentRunner completed the task in Mini Harness v0.1.

## Task

{task}

## Project

- Name: {project["name"]}
- ID: {project["id"]}

## Selected Model

{json.dumps(model_config or {}, ensure_ascii=False, indent=2)}

## Selected Skill

{json.dumps(skill_config or {}, ensure_ascii=False, indent=2)}

## Uploaded Files

{json.dumps(uploaded_files, ensure_ascii=False, indent=2)}

## Safety Note

This was a mock run. Mini Harness v0.1 did not start GenericAgent, did not execute shell commands, and did not call any external model API.
"""


class SubprocessGenericAgentRunner(GenericAgentRunner):
    async def run(
        self,
        project_id: str,
        run_id: str,
        task: str,
        workspace_path: str,
        model_config: dict | None,
        skill_config: dict | None,
        uploaded_files: list[dict],
    ) -> None:
        raise NotImplementedError(
            "SubprocessGenericAgentRunner is reserved for v0.2. "
            "GenericAgent should be placed under vendor/GenericAgent before enabling it."
        )
