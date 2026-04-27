# Mini Harness Backend

FastAPI + SQLite backend for Mini Harness v0.1.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8787
```

## Notes

- `MockGenericAgentRunner` is the active runner in v0.1.
- `SubprocessGenericAgentRunner` is reserved for `vendor/GenericAgent`.
- File operations are constrained to `workspace/`.
- API keys are masked in API responses and are not written to logs.
