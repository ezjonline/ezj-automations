"""Keyword writes: add a new keyword, change a keyword's max CPC bid.

Every write logs through gads.logger.log_mutation() so the change log covers it.
"""
from __future__ import annotations

from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException
from google.protobuf.field_mask_pb2 import FieldMask

from ..logger import log_mutation

VALID_MATCH_TYPES = {"EXACT", "PHRASE", "BROAD"}


def _request_id(e: GoogleAdsException) -> str | None:
    try:
        return e.request_id
    except Exception:
        return None


def _fetch_current_bid_micros(
    client: GoogleAdsClient, customer_id: str, ad_group_id: int, criterion_id: int
) -> int | None:
    try:
        svc = client.get_service("GoogleAdsService")
        q = (
            "SELECT ad_group_criterion.cpc_bid_micros, "
            "ad_group_criterion.keyword.text, "
            "ad_group_criterion.keyword.match_type, "
            "ad_group.name, campaign.name "
            "FROM ad_group_criterion "
            f"WHERE ad_group_criterion.criterion_id = {int(criterion_id)} "
            f"AND ad_group.id = {int(ad_group_id)}"
        )
        for row in svc.search(customer_id=customer_id, query=q):
            return {
                "cpc_bid_micros": row.ad_group_criterion.cpc_bid_micros,
                "text": row.ad_group_criterion.keyword.text,
                "match_type": row.ad_group_criterion.keyword.match_type.name,
                "ad_group_name": row.ad_group.name,
                "campaign_name": row.campaign.name,
            }
    except Exception:
        return None
    return None


def add_keyword(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    ad_group_id: int,
    text: str,
    match_type: str,
    cpc_bid_micros: int | None = None,
    dry_run: bool = False,
) -> dict:
    """Add a new keyword to an existing ad group.

    cpc_bid_micros is optional. If omitted, ad-group-level default bid applies.
    """
    match_type = match_type.upper()
    if match_type not in VALID_MATCH_TYPES:
        raise ValueError(f"match_type must be one of {VALID_MATCH_TYPES}, got {match_type!r}")

    after = {
        "ad_group_id": ad_group_id,
        "text": text,
        "match_type": match_type,
        "cpc_bid_micros": cpc_bid_micros,
        "cpc_bid_dollars": (cpc_bid_micros / 1_000_000) if cpc_bid_micros else None,
    }

    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword",
            resource_id=f"{ad_group_id}~new",
            operation="add_keyword",
            before=None, after=after, status="dry_run",
            notes=f"[{match_type}] \"{text}\" on ad_group {ad_group_id}",
        )
        return {"dry_run": True, "after": after}

    svc = client.get_service("AdGroupCriterionService")
    ag_path = client.get_service("AdGroupService").ad_group_path(customer_id, ad_group_id)
    op = client.get_type("AdGroupCriterionOperation")
    crit = op.create
    crit.ad_group = ag_path
    crit.status = client.enums.AdGroupCriterionStatusEnum.ENABLED
    crit.keyword.text = text
    crit.keyword.match_type = client.enums.KeywordMatchTypeEnum[match_type]
    if cpc_bid_micros is not None:
        crit.cpc_bid_micros = int(cpc_bid_micros)

    try:
        resp = svc.mutate_ad_group_criteria(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword",
            resource_id=rn.split("~")[-1],
            operation="add_keyword",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"[{match_type}] \"{text}\" on ad_group {ad_group_id}",
        )
        return {"applied": True, "after": after, "resource_name": rn}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword",
            resource_id=f"{ad_group_id}~new",
            operation="add_keyword",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id(e),
        )
        raise


def set_keyword_bid(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    ad_group_id: int,
    criterion_id: int,
    cpc_bid_micros: int,
    dry_run: bool = False,
) -> dict:
    """Change the CPC bid on an existing keyword without pausing it.

    cpc_bid_micros: new max CPC in micros (1,000,000 = $1.00).
    Captures previous bid in the audit log so undo is trivial.
    """
    current = _fetch_current_bid_micros(client, customer_id, ad_group_id, criterion_id) or {}
    before = {
        "cpc_bid_micros": current.get("cpc_bid_micros"),
        "cpc_bid_dollars": (current.get("cpc_bid_micros") or 0) / 1_000_000,
        "text": current.get("text"),
        "match_type": current.get("match_type"),
        "ad_group_name": current.get("ad_group_name"),
        "campaign_name": current.get("campaign_name"),
    }
    after = {
        **before,
        "cpc_bid_micros": int(cpc_bid_micros),
        "cpc_bid_dollars": int(cpc_bid_micros) / 1_000_000,
    }

    notes = (
        f"\"{before.get('text') or '?'}\" [{before.get('match_type') or '?'}] "
        f"in {before.get('campaign_name') or '?'} > {before.get('ad_group_name') or '?'}"
    )

    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword.cpc_bid",
            resource_id=f"{ad_group_id}~{criterion_id}",
            operation=f"set_cpc_bid_micros:{int(cpc_bid_micros)}",
            before=before, after=after, status="dry_run", notes=notes,
        )
        return {"dry_run": True, "before": before, "after": after}

    svc = client.get_service("AdGroupCriterionService")
    op = client.get_type("AdGroupCriterionOperation")
    crit = op.update
    crit.resource_name = svc.ad_group_criterion_path(customer_id, ad_group_id, criterion_id)
    crit.cpc_bid_micros = int(cpc_bid_micros)
    client.copy_from(op.update_mask, FieldMask(paths=["cpc_bid_micros"]))

    try:
        resp = svc.mutate_ad_group_criteria(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword.cpc_bid",
            resource_id=f"{ad_group_id}~{criterion_id}",
            operation=f"set_cpc_bid_micros:{int(cpc_bid_micros)}",
            before=before, after=after, status="applied", notes=notes,
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword.cpc_bid",
            resource_id=f"{ad_group_id}~{criterion_id}",
            operation=f"set_cpc_bid_micros:{int(cpc_bid_micros)}",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id(e),
        )
        raise
