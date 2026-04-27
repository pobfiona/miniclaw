from __future__ import annotations

import asyncio
import json
from typing import AsyncIterator

from app.services.run_service import get_run, list_run_events


async def stream_run_events(run_id: str) -> AsyncIterator[str]:
    sent_ids: set[str] = set()
    while True:
        events = list_run_events(run_id)
        for event in events:
            if event["id"] in sent_ids:
                continue
            sent_ids.add(event["id"])
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        run = get_run(run_id)
        if run["status"] in {"completed", "failed", "cancelled"}:
            yield f"event: done\ndata: {json.dumps(run, ensure_ascii=False)}\n\n"
            break
        await asyncio.sleep(0.4)
