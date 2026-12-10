"""Builds the Google Ads API client from ~/.google-ads-skill/.env."""
from __future__ import annotations

import sys

from google.ads.googleads.client import GoogleAdsClient

from . import config


def get_client(login_customer_id: str | None = None) -> GoogleAdsClient:
    missing = config.missing_env()
    if missing:
        sys.exit(
            "Google Ads credentials are not set up yet. Missing in "
            f"{config.ENV_FILE}: {', '.join(missing)}. Run: python ads_tools.py setup"
        )
    env = config.load_env()
    cfg = {
        "developer_token": env["GOOGLE_ADS_DEVELOPER_TOKEN"],
        "client_id": env["GOOGLE_ADS_CLIENT_ID"],
        "client_secret": env["GOOGLE_ADS_CLIENT_SECRET"],
        "refresh_token": env["GOOGLE_ADS_REFRESH_TOKEN"],
        "use_proto_plus": True,
    }
    login = login_customer_id or env.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID")
    if login:
        cfg["login_customer_id"] = config.strip_dashes(login)
    return GoogleAdsClient.load_from_dict(cfg)
