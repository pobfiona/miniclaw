# API

Base URL:

```text
http://127.0.0.1:8787/api
```

## Health

- `GET /health`

## Projects

- `GET /projects`
- `POST /projects`
- `GET /projects/{project_id}`
- `DELETE /projects/{project_id}`

## Files

- `POST /projects/{project_id}/files/upload`
- `GET /projects/{project_id}/files`

## Models

- `GET /projects/{project_id}/models`
- `POST /projects/{project_id}/models`
- `PUT /projects/{project_id}/models/{model_id}`

`api_key` is masked in responses.

## Skills

- `GET /projects/{project_id}/skills`
- `POST /projects/{project_id}/skills`
- `PUT /projects/{project_id}/skills/{skill_id}`

Sources:

- `local`
- `generic_agent`
- `clawhub_imported`

## Memories

- `GET /projects/{project_id}/memories`
- `POST /projects/{project_id}/memories`

## Runs

- `POST /projects/{project_id}/runs`
- `GET /projects/{project_id}/runs`
- `GET /runs/{run_id}`
- `GET /runs/{run_id}/events`
- `GET /runs/{run_id}/logs`
- `GET /runs/{run_id}/stream`

`/runs/{run_id}/stream` is an SSE endpoint. Each message contains one `run_events` row as JSON. A final `done` event contains the run row.

## Artifacts

- `GET /runs/{run_id}/artifacts`
- `GET /projects/{project_id}/artifacts`
- `GET /artifacts/{artifact_id}/download`
- `GET /artifacts/{artifact_id}/path`

`path` returns only a workspace-relative path.
