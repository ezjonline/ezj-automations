"""Ad group level negative keywords. Campaign level lives in gads.mutations.

Default match type is PHRASE. Never use BROAD on negatives.
"""
from __future__ import annotations

from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException

from ..logger import log_mutation

VALID_MATCH_TYPES = {"EXACT", "PHRASE", "BROAD"}


def _request_id(e: GoogleAdsException) -> str | None:
    try:
        return e.request_id
    except Exception:
        return None


def add_ad_group_negative_keyword(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    ad_group_id: int,
    text: str,
    match_type: str = "PHRASE",
    dry_run: bool = False,
) -> dict:
    match_type = match_type.upper()
    if match_type not in VALID_MATCH_TYPES:
        raise ValueError(f"match_type must be one of {VALID_MATCH_TYPES}, got {match_type!r}")

    after = {"ad_group_id": ad_group_id, "text": text, "match_type": match_type}
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword.negative",
            resource_id=f"{ad_group_id}~new",
            operation="add_negative_keyword",
            before=None, after=after, status="dry_run",
            notes=f"[{match_type}] \"{text}\" on ad_group {ad_group_id}",
        )
        return {"dry_run": True, "after": after}

    svc = client.get_service("AdGroupCriterionService")
    ag_path = client.get_service("AdGroupService").ad_group_path(customer_id, ad_group_id)
    op = client.get_type("AdGroupCriterionOperation")
    crit = op.create
    crit.ad_group = ag_path
    crit.negative = True
    crit.keyword.text = text
    crit.keyword.match_type = client.enums.KeywordMatchTypeEnum[match_type]

    try:
        resp = svc.mutate_ad_group_criteria(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword.negative",
            resource_id=rn.split("~")[-1],
            operation="add_negative_keyword",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"[{match_type}] \"{text}\" on ad_group {ad_group_id}",
        )
        return {"applied": True, "after": after, "resource_name": rn}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword.negative",
            resource_id=f"{ad_group_id}~new",
            operation="add_negative_keyword",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id(e),
        )
        raise
