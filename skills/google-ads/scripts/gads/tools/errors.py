"""Friendly error translation for GoogleAdsException.

When the Google Ads API rejects an operation, surface a human readable hint so
Claude can correct course or explain the problem. The raw error is kept.
"""
from __future__ import annotations

from typing import Tuple

from google.ads.googleads.errors import GoogleAdsException


_FRIENDLY_HINTS = (
    ("LABEL_DOES_NOT_EXIST", "That label doesn't exist on this account."),
    ("AD_GROUP_DOES_NOT_EXIST", "Couldn't find that ad group. The ad_group_id may be wrong, or the ad group has been removed."),
    ("CAMPAIGN_DOES_NOT_EXIST", "Couldn't find that campaign. The campaign_id may be wrong, or the campaign has been removed."),
    ("CRITERION_DOES_NOT_EXIST", "Couldn't find that keyword/criterion. The criterion_id may be wrong or the keyword has been removed."),
    ("DUPLICATE_KEYWORD", "This keyword already exists in that ad group."),
    ("KEYWORD_HAS_INVALID_CHARS", "Keyword text contains invalid characters."),
    ("KEYWORD_TEXT_TOO_LONG", "Keyword text is too long (max 80 characters)."),
    ("INVALID_KEYWORD_TEXT", "Keyword text is invalid. Likely contains unsupported punctuation or symbols."),
    ("CANNOT_OPERATE_ON_REMOVED_ADGROUPCRITERION", "This keyword has already been removed and can't be modified."),
    ("RESOURCE_EXHAUSTED", "Hit a Google Ads API rate limit. Wait a minute and try again."),
    ("UNAUTHENTICATED", "Google Ads OAuth token is rejected. The refresh token may have expired. Re-auth needed."),
    ("PERMISSION_DENIED", "Permission denied by Google Ads. The manager account may not have access to this customer."),
    ("CUSTOMER_NOT_FOUND", "Customer ID may be wrong or the link between manager and target was removed."),
    ("INVALID_ARGUMENT", "Google rejected the input shape. Likely a malformed ID or unsupported value."),
    ("CANNOT_REMOVE_PRIMARY_BIDDING_STRATEGY", "Can't remove the primary bidding strategy."),
    ("CANNOT_OPERATE_ON_REMOVED_CAMPAIGN", "This campaign has already been removed and can't be modified."),
    ("DUPLICATE_CAMPAIGN_NAME", "A campaign with that name already exists."),
    ("BID_TOO_BIG", "Bid is above the maximum allowed for this account/currency."),
    ("BID_TOO_SMALL", "Bid is below the minimum allowed (typically $0.01)."),
)


def friendly_google_ads_error(ex: GoogleAdsException) -> str:
    raw_parts = []
    matched_hints = []
    for error in ex.failure.errors:
        code_repr = repr(error.error_code)
        msg = error.message
        raw_parts.append(f"{code_repr}: {msg}")
        for token, hint in _FRIENDLY_HINTS:
            if token in code_repr or token in msg:
                if hint not in matched_hints:
                    matched_hints.append(hint)
                break

    raw = "; ".join(raw_parts) if raw_parts else "(no error details returned)"
    if matched_hints:
        return f"{matched_hints[0]} (request_id={ex.request_id}; raw: {raw})"
    return f"Google Ads API rejected this. request_id={ex.request_id}, error: {raw}"


def google_ads_error_tuple(ex: GoogleAdsException) -> Tuple[str, str]:
    raw = "; ".join(f"{repr(e.error_code)}: {e.message}" for e in ex.failure.errors)
    return friendly_google_ads_error(ex), raw
