# Desktop Packaging

Desktop packaging is reserved for later versions.

## Electron

Electron is suitable for fast internal demos:

- Start the local FastAPI backend
- Load the built frontend
- Use Electron main process APIs to open files and folders

## Tauri

Tauri is suitable for a smaller long-term desktop client:

- Start or supervise the local FastAPI backend
- Load the frontend bundle
- Use Rust commands for file and folder operations

## Web v0.1 Behavior

The artifact panel exposes these controls:

- Download: enabled
- Copy path: enabled
- Open: disabled, desktop only
- Open containing folder: disabled, desktop only

`GET /api/artifacts/{artifact_id}/path` returns only a workspace-relative path.
