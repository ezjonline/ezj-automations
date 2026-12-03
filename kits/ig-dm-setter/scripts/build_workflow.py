#!/usr/bin/env python3
"""Builds the n8n workflow you import, from your config and your prompts.

Reads:
  setter.config.json               your settings (copy setter.config.example.json)
  prompts/SYSTEM_PROMPT.md         optional, your own copy of the rules. Without it the
                                   template prompts/SYSTEM_PROMPT.template.md is used.
  prompts/KNOWLEDGE_BASE.md        your business (copy prompts/KNOWLEDGE_BASE.template.md)
  n8n/IG_DM_Setter.template.json   the workflow

Writes:
  build/IG_DM_Setter.json          import this into n8n
  build/system_prompt.txt          the exact prompt the setter runs on (for scripts/chat_test.py)

Run from the kit folder:  python3 scripts/build_workflow.py
Standard library only. Reads no keys and makes no network calls.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
REQUIRED = ["owner_name", "assistant_name", "business_name", "instagram_handle", "call_name", "booking_link", "model"]


def fail(msg: str) -> None:
    print(f"\nNot built: {msg}\n", file=sys.stderr)
    sys.exit(1)


def load_config() -> dict:
    path = KIT / "setter.config.json"
    if not path.exists():
        fail("setter.config.json is missing. Copy setter.config.example.json to setter.config.json and fill it in.")
    try:
        cfg = json.loads(path.read_text())
    except json.JSONDecodeError as e:
        fail(f"setter.config.json is not valid JSON ({e}).")
    missing = [k for k in REQUIRED if not str(cfg.get(k, "")).strip()]
    if missing:
        fail("setter.config.json needs a value for: " + ", ".join(missing))
    if not re.match(r"^https://\S+$", cfg["booking_link"].strip()):
        fail("booking_link must be a full https:// link with no spaces.")
    if "samrivera" in json.dumps(cfg).lower():
        fail("setter.config.json still has the example values. Put in your own.")
    return cfg


def strip_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->\s*", "", text, flags=re.S)


def fill(text: str, cfg: dict) -> str:
    slots = {
        "OWNER_NAME": cfg["owner_name"],
        "ASSISTANT_NAME": cfg["assistant_name"],
        "BUSINESS_NAME": cfg["business_name"],
        "IG_HANDLE": cfg["instagram_handle"].lstrip("@"),
        "CALL_NAME": cfg["call_name"],
        "BOOKING_LINK": cfg["booking_link"].strip(),
        "FREE_RESOURCE_LINK": cfg.get("free_resource_link", "").strip() or "no free resource, skip this part",
    }
    for k, v in slots.items():
        text = text.replace(f"<<{k}>>", str(v))
    return text


def main() -> None:
    cfg = load_config()

    custom = KIT / "prompts" / "SYSTEM_PROMPT.md"
    rules_path = custom if custom.exists() else KIT / "prompts" / "SYSTEM_PROMPT.template.md"
    kb_path = KIT / "prompts" / "KNOWLEDGE_BASE.md"
    if not kb_path.exists():
        fail("prompts/KNOWLEDGE_BASE.md is missing. Copy prompts/KNOWLEDGE_BASE.template.md to it and fill it in.")

    rules = fill(strip_comments(rules_path.read_text()), cfg)
    kb = fill(strip_comments(kb_path.read_text()), cfg)

    left = re.findall(r"<<FILL[^>]*>>|<<[A-Z_]+>>", rules + kb)
    if left:
        fail(f"{len(left)} blank(s) left to fill, first one: {left[0][:80]}")
    if "{{" in rules + kb or "}}" in rules + kb:
        fail("Remove every {{ and }} from your prompt files. n8n would try to run them as code.")

    prompt = rules.strip() + "\n\n---\n\n" + kb.strip() + "\n"

    wf = json.loads((KIT / "n8n" / "IG_DM_Setter.template.json").read_text())
    values = {
        "__BOOKING_LINK__": cfg["booking_link"].strip(),
        "__TEST_HANDLES__": str(cfg.get("test_handles", "")).strip(),
        "__MIN_DELAY__": int(cfg.get("first_reply_min_seconds", 8)),
        "__MAX_DELAY__": int(cfg.get("first_reply_max_seconds", 25)),
    }
    for node in wf["nodes"]:
        if node["name"] == "Config":
            for a in node["parameters"]["assignments"]["assignments"]:
                if a["value"] in values:
                    a["value"] = values[a["value"]]
        elif node["name"] == "AI Agent":
            opts = node["parameters"]["options"]
            opts["systemMessage"] = opts["systemMessage"].replace("__SYSTEM_PROMPT__", prompt)
        elif node["name"] == "Claude":
            node["parameters"]["model"]["value"] = cfg["model"].strip()
    wf["name"] = f"IG DM Setter ({cfg['instagram_handle'].lstrip('@')})"

    leftover = [m for m in re.findall(r"__[A-Z_]+__", json.dumps(wf))]
    if leftover:
        fail("the template still has placeholders: " + ", ".join(sorted(set(leftover))))

    out = KIT / "build"
    out.mkdir(exist_ok=True)
    (out / "IG_DM_Setter.json").write_text(json.dumps(wf, indent=2, ensure_ascii=False) + "\n")
    (out / "system_prompt.txt").write_text(prompt)
    words = len(prompt.split())
    mode = f"TEST MODE, only answers: {values['__TEST_HANDLES__']}" if values["__TEST_HANDLES__"] else "LIVE MODE, answers every armed lead"
    print(f"Built build/IG_DM_Setter.json ({words} word prompt, model {cfg['model']}).")
    print(f"Config: {mode}.")
    print("Next: import it in n8n (Workflows, Import from file). It imports inactive.")


if __name__ == "__main__":
    main()
