"""Append-only change log. One JSONL file per day in ~/.google-ads-skill/logs/.

Every write the skill makes (dry run, applied or failed) adds one line with the
before state and the after state, so any change can be found and undone.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import LOG_DIR


def _log_path() -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    return LOG_DIR / f"mutations_{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.jsonl"


def log_mutation(
    *,
    client_label: str,
    customer_id: str,
    resource_type: str,
    resource_id: str | int,
    operation: str,
    before: Any = None,
    after: Any = None,
    status: str = "applied",
    notes: str = "",
    api_request_id: str | None = None,
) -> None:
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "client": client_label,
        "customer_id": customer_id,
        "resource_type": resource_type,
        "resource_id": str(resource_id),
        "operation": operation,
        "before": before,
        "after": after,
        "status": status,
        "notes": notes,
        "api_request_id": api_request_id,
    }
    with _log_path().open("a") as f:
        f.write(json.dumps(entry, default=str) + "\n")
