# Mini Harness

Mini Harness is a lightweight local Web/Core shell around GenericAgent.

It does not reimplement GenericAgent. GenericAgent will be introduced later under `vendor/GenericAgent`.

v0.1 provides the project workbench, local workspace management, model metadata, skill metadata, memories, run event streaming, logs, and mock artifacts through `MockGenericAgentRunner`.

## Scope

- Frontend: React + Vite + TypeScript
- Backend: FastAPI + SQLite
- Storage: local filesystem under `workspace/`
- Runtime: `MockGenericAgentRunner` first
- Reserved: `SubprocessGenericAgentRunner` for `vendor/GenericAgent`

v0.1 does not run real GenericAgent code, does not execute shell commands, and does not call external model APIs.

## Backend

```bash
cd server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8787
```

Windows PowerShell:

```powershell
cd server
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8787
```

Backend:

```text
http://127.0.0.1:8787
```

Health check:

```text
http://127.0.0.1:8787/api/health
```

## Frontend

```bash
cd apps/web
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

If the backend uses a different URL:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8787/api npm run dev
```

## Install GenericAgent Later

```bash
git clone https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```

or:

```bash
git submodule add https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```

`SubprocessGenericAgentRunner` is intentionally only a placeholder in v0.1. v0.2 should call GenericAgent as an external runtime, capture stdout/stderr, write logs, and collect artifacts without modifying GenericAgent core code.

## Workspace

- Uploads: `workspace/projects/{project_id}/input/`
- Run files: `workspace/projects/{project_id}/runs/{run_id}/`
- Artifacts: `workspace/projects/{project_id}/artifacts/{run_id}/`
- SQLite: `workspace/mini_harness.sqlite3`

API keys are masked before being returned to the frontend. v0.1 may store keys in SQLite for local development only; production usage should use an OS or cloud secret manager.
