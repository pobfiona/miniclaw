# AGENTS.md

## Project

Mini Harness

## Core principle

Do not reimplement GenericAgent.

This project is a lightweight Web/Core shell around the open-source GenericAgent project:

https://github.com/lsdefine/GenericAgent

GenericAgent should be introduced under `vendor/GenericAgent` in a later phase.

Mini Harness is responsible for:

- Web workbench UI
- Project management
- Workspace management
- File upload
- Model configuration management
- Skill metadata management
- Memory display and project memory
- Run event streaming
- GenericAgent stdout/stderr/log display
- Artifact collection and download

Mini Harness is not responsible for reimplementing:

- GenericAgent agent loop
- GenericAgent LLM core
- GenericAgent full tool system
- GenericAgent self-evolving memory logic

## Architecture

- Frontend: React + Vite + TypeScript
- Backend: FastAPI + SQLite
- Storage: local filesystem under `workspace/`
- Runtime: `GenericAgentRunner` abstraction
- v0.1 runner: `MockGenericAgentRunner`
- v0.2 runner: `SubprocessGenericAgentRunner` calling `vendor/GenericAgent`

## UI layout

The UI should look like a lightweight Codex / Trae / OpenCode style workbench:

- Left sidebar: projects and project resources.
- Main upper panel: run timeline, artifacts, logs, memory, model requests.
- Bottom composer: task input, upload files, model selector, skill selector, run and stop buttons.

## v0.1 scope

Implement:

- Project CRUD
- File upload
- Model config CRUD
- Skill metadata CRUD
- Memory CRUD
- Run creation
- SSE run stream
- Mock GenericAgent run
- Mock artifacts
- Artifact download
- Logs display
- README and docs

Do not implement in v0.1:

- Real GenericAgent execution
- Real ClawHub installation
- Real shell execution
- Desktop packaging
- Multi-user authentication

## Safety

- All project files must be under `workspace/projects/{project_id}/`.
- Prevent path traversal.
- Never expose API keys in logs.
- Mask API keys in API responses.
- Do not run user shell commands in v0.1.
- When GenericAgent is integrated later, use subprocess isolation and workspace controls.

## Done means

The project is done for v0.1 when:

- Backend starts.
- Frontend starts.
- User can create and select a project.
- User can upload files.
- User can configure model metadata.
- User can configure skill metadata.
- User can add memory.
- User can submit a task.
- MockGenericAgentRunner streams events to the upper run panel.
- Mock artifacts are generated and shown.
- User can download artifacts.
- README explains how to run backend and frontend.
- docs explain how GenericAgent will be introduced under vendor/GenericAgent.
