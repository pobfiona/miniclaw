from __future__ import annotations

import os


class Settings:
    app_name = "Mini Harness"
    api_prefix = "/api"
    database_name = os.getenv("MINI_HARNESS_DB", "mini_harness.sqlite3")
    cors_origins = [
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ]


settings = Settings()
