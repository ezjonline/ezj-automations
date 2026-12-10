"""Where the skill keeps your credentials, accounts and change log.

Everything lives in ONE folder outside the skill, so reinstalling or updating the
skill never touches your keys or your history:

    ~/.google-ads-skill/
        .env            your 5 Google Ads API credentials
        accounts.json   the ad accounts you manage, by short name
        logs/           one change log file per day (every write, dry run or live)

Set GOOGLE_ADS_SKILL_HOME to put that folder somewhere else.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

HOME = Path(os.environ.get("GOOGLE_ADS_SKILL_HOME", Path.home() / ".google-ads-skill")).expanduser()
ENV_FILE = HOME / ".env"
ACCOUNTS_FILE = HOME / "accounts.json"
LOG_DIR = HOME / "logs"

REQUIRED_ENV = [
    "GOOGLE_ADS_DEVELOPER_TOKEN",
    "GOOGLE_ADS_CLIENT_ID",
    "GOOGLE_ADS_CLIENT_SECRET",
    "GOOGLE_ADS_REFRESH_TOKEN",
]
OPTIONAL_ENV = ["GOOGLE_ADS_LOGIN_CUSTOMER_ID"]

ENV_TEMPLATE = """# Google Ads API credentials for the google-ads skill.
# This file stays on your computer. Never commit it or paste it anywhere.
GOOGLE_ADS_DEVELOPER_TOKEN=
GOOGLE_ADS_CLIENT_ID=
GOOGLE_ADS_CLIENT_SECRET=
GOOGLE_ADS_REFRESH_TOKEN=
# Your manager (MCC) account id, digits only. Leave blank if you have no manager account.
GOOGLE_ADS_LOGIN_CUSTOMER_ID=
"""


def strip_dashes(cid: str) -> str:
    return str(cid).replace("-", "").strip()


def ensure_home() -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if not ENV_FILE.exists():
        ENV_FILE.write_text(ENV_TEMPLATE)
        try:
            ENV_FILE.chmod(0o600)
        except OSError:
            pass
    if not ACCOUNTS_FILE.exists():
        ACCOUNTS_FILE.write_text("{}\n")


def load_env() -> dict[str, str]:
    """Read ~/.google-ads-skill/.env without needing python-dotenv."""
    values: dict[str, str] = {}
    if ENV_FILE.exists():
        for raw in ENV_FILE.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            values[key.strip()] = val.strip().strip('"').strip("'")
    # Real environment variables win over the file.
    for key in REQUIRED_ENV + OPTIONAL_ENV:
        if os.environ.get(key):
            values[key] = os.environ[key]
    return values


def missing_env() -> list[str]:
    env = load_env()
    return [k for k in REQUIRED_ENV if not env.get(k)]


def load_accounts() -> dict[str, dict]:
    """Return {short_name: {"name": str, "customer_id": "1234567890", "notes": str}}."""
    if not ACCOUNTS_FILE.exists():
        return {}
    data = json.loads(ACCOUNTS_FILE.read_text() or "{}")
    out: dict[str, dict] = {}
    for key, val in data.items():
        if isinstance(val, str):
            val = {"customer_id": val}
        out[normalize_key(key)] = {
            "name": val.get("name") or key,
            "customer_id": strip_dashes(val.get("customer_id", "")),
            "notes": val.get("notes", ""),
        }
    return out


def save_accounts(accounts: dict[str, dict]) -> None:
    ensure_home()
    ACCOUNTS_FILE.write_text(json.dumps(accounts, indent=2) + "\n")


def normalize_key(key: str) -> str:
    return key.strip().lower().replace("-", "_").replace(" ", "_")
