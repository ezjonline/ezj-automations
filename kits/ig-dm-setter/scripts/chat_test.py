#!/usr/bin/env python3
"""Talk to your setter in the terminal before it ever touches Instagram.

You play the lead. The setter answers with the exact prompt from build/system_prompt.txt,
on the model in setter.config.json, cleaned the same way n8n cleans it (markers stripped,
split into bubbles). Run scripts/build_workflow.py first.

  python3 scripts/chat_test.py
  python3 scripts/chat_test.py --magnet "free pricing guide"   # pretend an automation sent a freebie

Commands while chatting: /reset starts a new lead, /quit ends.

Key: ANTHROPIC_API_KEY in the kit's .env file. Use a key with a spend limit. The prompt is
cached, so a 20 message test on Haiku costs well under a cent. Prints the running cost.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
MAX_TURNS = 40
# USD per million tokens: input, output, cache write, cache read. Rough, for the running total.
PRICES = {"haiku": (0.10, 0.50, 0.125, 0.01), "sonnet": (3.0, 15.0, 3.75, 0.30), "opus": (5.0, 25.0, 6.25, 0.50)}


def load_key() -> str:
    env = KIT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.strip().startswith("ANTHROPIC_API_KEY="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("ANTHROPIC_API_KEY is not in the kit's .env file. Add it there (never paste it into a chat).")


def ask(key: str, model: str, system: str, messages: list[dict]) -> dict:
    body = {
        "model": model,
        "max_tokens": 600,
        "system": [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        "messages": messages,
    }
    cfg = (
        'url = "https://api.anthropic.com/v1/messages"\n'
        f'header = "x-api-key: {key}"\n'
        'header = "anthropic-version: 2023-06-01"\n'
        'header = "content-type: application/json"\n'
    )
    r = subprocess.run(["curl", "-sS", "-m", "90", "-X", "POST", "-K", "-", "--data-binary", json.dumps(body)],
                       input=cfg, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Could not reach Anthropic: {r.stderr.strip()}")
    data = json.loads(r.stdout or "{}")
    if data.get("type") == "error":
        sys.exit(f"Anthropic said no: {data['error'].get('message')}")
    return data


def bubbles(text: str) -> tuple[list[str], bool]:
    handoff = bool(re.search(r"\[\[\s*handoff\s*\]\]", text, re.I))
    text = re.sub(r"\[\[[^\]]*\]\]", "", text)
    text = re.sub(r"\s*[—–]+\s*", ", ", text)
    text = re.sub(r"(https?://\S+)", r"\n\1\n", text)
    parts = [p.strip() for p in text.split("\n") if p.strip()]
    return parts, handoff


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--magnet", default="", help="pretend your automation sent this freebie first")
    args = ap.parse_args()

    prompt_file = KIT / "build" / "system_prompt.txt"
    if not prompt_file.exists():
        sys.exit("Run python3 scripts/build_workflow.py first.")
    cfg = json.loads((KIT / "setter.config.json").read_text())
    model = cfg["model"]
    price = next((v for k, v in PRICES.items() if k in model), PRICES["sonnet"])
    header = (
        "Lead's first name (may be blank): Test\n"
        "Lead's Instagram handle: @test_lead\n"
        f"Free resource your automation sent them (blank if none): {args.magnet}\n\n"
    )
    system = header + prompt_file.read_text()
    key = load_key()

    print(f"Chatting with your setter on {model}. You are the lead. /reset for a new lead, /quit to stop.\n")
    messages: list[dict] = []
    cost = 0.0
    turns = 0
    while turns < MAX_TURNS:
        try:
            said = input("lead > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not said:
            continue
        if said == "/quit":
            break
        if said == "/reset":
            messages = []
            print("(new lead)\n")
            continue
        messages.append({"role": "user", "content": said})
        data = ask(key, model, system, messages)
        text = "".join(b.get("text", "") for b in data.get("content", []))
        messages.append({"role": "assistant", "content": text or "(empty)"})
        u = data.get("usage", {})
        cost += (u.get("input_tokens", 0) * price[0] + u.get("output_tokens", 0) * price[1]
                 + u.get("cache_creation_input_tokens", 0) * price[2] + u.get("cache_read_input_tokens", 0) * price[3]) / 1e6
        parts, handoff = bubbles(text)
        for p in parts or ["(no reply, that is a bug: the setter should always answer)"]:
            print(f"setter > {p}")
        if handoff:
            print("         [handoff: the lead gets tagged needs_human and the setter pauses for them]")
        print(f"         (${cost:.3f} so far)\n")
        turns += 1
    print(f"Done. Total about ${cost:.3f}.")


if __name__ == "__main__":
    main()
