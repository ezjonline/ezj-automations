#!/usr/bin/env python3
"""Creates the ManyChat custom fields and tag the setter needs. Safe to run twice.

Dry run by default: shows what exists and what it would create. Add --apply to create.

  python3 scripts/provision_manychat.py            # dry run
  python3 scripts/provision_manychat.py --apply    # create what is missing

Key: MANYCHAT_API_KEY in the kit's .env file (ManyChat, Settings, API). It is never printed
and is handed to curl on stdin, so it never shows up in your process list either.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
API = "https://api.manychat.com/fb"

FIELDS = [
    ("force_on", "boolean", "true = the DM setter answers this lead. Set by your keyword automation."),
    ("bot_paused", "boolean", "true = the DM setter stays silent for this lead. Set when a human takes over."),
    ("last_magnet_sent", "text", "The free resource your automation just sent, so the setter knows the context."),
]
TAGS = ["needs_human"]


def load_key() -> str:
    env = KIT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.strip().startswith("MANYCHAT_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("MANYCHAT_API_KEY is not in the kit's .env file. Add it there (never paste it into a chat).")


def call(key: str, method: str, path: str, body: dict | None = None) -> dict:
    cfg = f'url = "{API}{path}"\nheader = "Authorization: Bearer {key}"\nheader = "Content-Type: application/json"\n'
    cmd = ["curl", "-sS", "-m", "30", "-X", method, "-K", "-"]
    if body is not None:
        cmd += ["--data-binary", json.dumps(body)]
    r = subprocess.run(cmd, input=cfg, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Could not reach ManyChat: {r.stderr.strip()}")
    try:
        data = json.loads(r.stdout or "{}")
    except json.JSONDecodeError:
        sys.exit(f"ManyChat sent back something unexpected on {path}: {r.stdout[:200]}")
    if data.get("status") != "success":
        sys.exit(f"ManyChat said no on {path}: {json.dumps(data)[:300]}")
    return data


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true", help="create what is missing")
    args = ap.parse_args()
    key = load_key()

    page = call(key, "GET", "/page/getInfo").get("data", {})
    print(f"ManyChat account: {page.get('name', '?')} (check this is the right one)")

    have_fields = {f.get("name") for f in call(key, "GET", "/page/getCustomFields").get("data", [])}
    have_tags = {t.get("name") for t in call(key, "GET", "/page/getTags").get("data", [])}

    todo_f = [f for f in FIELDS if f[0] not in have_fields]
    todo_t = [t for t in TAGS if t not in have_tags]
    for name, typ, _ in FIELDS:
        print(f"  field {name:<17} {typ:<8} {'exists' if name in have_fields else 'MISSING'}")
    for t in TAGS:
        print(f"  tag   {t:<17} {'':<8} {'exists' if t in have_tags else 'MISSING'}")

    if not todo_f and not todo_t:
        print("Everything is already there.")
        return
    if not args.apply:
        print(f"\nDry run. {len(todo_f)} field(s) and {len(todo_t)} tag(s) to create. Run again with --apply.")
        return
    for name, typ, desc in todo_f:
        call(key, "POST", "/page/createCustomField", {"caption": name, "type": typ, "description": desc})
        print(f"  created field {name}")
    for t in todo_t:
        call(key, "POST", "/page/createTag", {"name": t})
        print(f"  created tag {t}")
    print("Done.")


if __name__ == "__main__":
    main()
