"""Reads the skill's own change log (~/.google-ads-skill/logs/mutations_<date>.jsonl).

Used to answer "what did you change?" and as the first step of any undo.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from ..config import LOG_DIR


def get_recent_changes(
    customer_id: str,
    limit: int = 10,
    only_applied: bool = True,
    max_days_back: int = 90,
) -> list[dict]:
    """Newest first, for one ad account."""
    if not LOG_DIR.exists():
        return []
    collected: list[dict] = []
    today = datetime.now(timezone.utc).date()
    for offset in range(max_days_back + 1):
        path = LOG_DIR / f"mutations_{(today - timedelta(days=offset)).isoformat()}.jsonl"
        if not path.exists():
            continue
        day_entries: list[dict] = []
        for line in path.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(entry.get("customer_id")) != str(customer_id):
                continue
            if only_applied and entry.get("status") != "applied":
                continue
            day_entries.append(entry)
        for entry in reversed(day_entries):
            collected.append(entry)
            if len(collected) >= limit:
                return collected
    return collected
