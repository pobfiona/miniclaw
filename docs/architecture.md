# Architecture

Mini Harness is a local Web/Core shell around GenericAgent.

## Responsibilities

Mini Harness owns:

- Project management
- Workspace and upload management
- Model configuration metadata
- Skill metadata
- Project memories
- Run events and SSE streaming
- GenericAgent stdout/stderr display
- Artifact registry and download

GenericAgent owns, after v0.2:

- Agent loop
- LLM core
- Tool calling
- Self-evolving memory and skills

## v0.1 Runtime

`MockGenericAgentRunner` simulates the future GenericAgent flow:

1. Receive task
2. Prepare project workspace
3. Read uploads
4. Read selected model and skill metadata
5. Generate `generic_agent_input.md`
6. Write mock logs
7. Generate mock artifacts
8. Mark the run complete

No real GenericAgent code or shell commands are executed in v0.1.

## Storage

```text
workspace/
├── mini_harness.sqlite3
├── projects/{project_id}/input/
├── projects/{project_id}/runs/{run_id}/
├── projects/{project_id}/artifacts/{run_id}/
├── global_skills/
├── logs/
└── artifacts/
```

## Frontend Layout

- Left sidebar: projects and project resources
- Upper main panel: run timeline, artifacts, logs, memory, model requests
- Bottom composer: task input, upload, model selector, skill selector, run and stop controls
