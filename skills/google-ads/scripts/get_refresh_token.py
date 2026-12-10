#!/usr/bin/env python3
"""One time Google sign in that gets your Google Ads refresh token.

Usage:
    python get_refresh_token.py /path/to/client_secret.json

The JSON is the OAuth "Desktop app" client you download from Google Cloud
Console. A browser opens, you sign in with the Google account that has access
to your ad accounts, and this script writes GOOGLE_ADS_CLIENT_ID,
GOOGLE_ADS_CLIENT_SECRET and GOOGLE_ADS_REFRESH_TOKEN into
~/.google-ads-skill/.env. Nothing is printed or sent anywhere else.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from gads import config  # noqa: E402

SCOPES = ["https://www.googleapis.com/auth/adwords"]


def set_env_value(text: str, key: str, value: str) -> str:
    line = f"{key}={value}"
    pattern = re.compile(rf"^{re.escape(key)}=.*$", re.MULTILINE)
    if pattern.search(text):
        return pattern.sub(lambda _: line, text)
    return text.rstrip() + "\n" + line + "\n"


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 1
    secrets_path = Path(sys.argv[1]).expanduser()
    if not secrets_path.exists():
        print(f"Not found: {secrets_path}")
        return 1
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        print("Missing package. Run: pip install -r requirements.txt")
        return 1

    raw = json.loads(secrets_path.read_text())
    block = raw.get("installed") or raw.get("web") or {}
    flow = InstalledAppFlow.from_client_secrets_file(str(secrets_path), scopes=SCOPES)
    print("A browser window will open. Sign in with the Google account that can see your ad accounts.")
    creds = flow.run_local_server(port=0, access_type="offline", prompt="consent")
    if not creds.refresh_token:
        print("Google did not return a refresh token. Remove the app's access at "
              "myaccount.google.com/permissions and run this again.")
        return 1

    config.ensure_home()
    text = config.ENV_FILE.read_text()
    text = set_env_value(text, "GOOGLE_ADS_CLIENT_ID", block.get("client_id", ""))
    text = set_env_value(text, "GOOGLE_ADS_CLIENT_SECRET", block.get("client_secret", ""))
    text = set_env_value(text, "GOOGLE_ADS_REFRESH_TOKEN", creds.refresh_token)
    config.ENV_FILE.write_text(text)
    try:
        config.ENV_FILE.chmod(0o600)
    except OSError:
        pass
    print(f"Saved client id, client secret and refresh token to {config.ENV_FILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
