# GenericAgent Integration

Mini Harness does not reimplement GenericAgent.

GenericAgent should be introduced as an external runtime under:

```text
vendor/GenericAgent
```

## Install Later

```bash
git clone https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```

or:

```bash
git submodule add https://github.com/lsdefine/GenericAgent.git vendor/GenericAgent
```

## Runner Plan

v0.1 uses `MockGenericAgentRunner`.

v0.2 should implement `SubprocessGenericAgentRunner` by:

1. Creating a run directory under `workspace/projects/{project_id}/runs/{run_id}/`
2. Writing `generic_agent_input.md`
3. Writing `uploaded_files.json`
4. Writing `selected_model.json`
5. Writing `selected_skill.json`
6. Generating `model_config_for_generic_agent.json`
7. Starting `vendor/GenericAgent/agentmain.py` through `subprocess`
8. Capturing stdout and stderr
9. Writing captured output to `generic_agent_logs`
10. Translating important lifecycle messages into `run_events`
11. Scanning project artifact directories
12. Registering generated artifacts in SQLite

## Context Passed to GenericAgent

`generic_agent_input.md` contains:

- User task
- Project name and description
- Current project workspace
- Uploaded file paths
- Selected model metadata
- Selected skill metadata
- Safety constraints

API keys must not be written to logs. If a real key must be made available to GenericAgent later, map it through environment variables or a local secret file that is excluded from logs and artifact collection.

## Workspace Boundary

GenericAgent mode should only receive the current project workspace:

```text
workspace/projects/{project_id}/
```

High-risk tools must require explicit user enablement before real GenericAgent execution is exposed.
