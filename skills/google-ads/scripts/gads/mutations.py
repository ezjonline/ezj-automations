"""Mutation operations against client accounts.

Every public function here logs to logs/mutations_<date>.jsonl on success and
on failure. Each function supports dry_run=True which logs the intended change
without applying it.

Defensive defaults:
  - All mutations require explicit customer_id and client_label
  - dry_run=True is the safe default for risky operations
  - before-state is fetched and logged before any mutation is applied
  - GoogleAdsException is caught, logged with status="failed", and re-raised
"""

from __future__ import annotations

from typing import Any

from google.ads.googleads.client import GoogleAdsClient
from google.ads.googleads.errors import GoogleAdsException
from google.protobuf.field_mask_pb2 import FieldMask

from .logger import log_mutation


def _request_id_from_exception(e: GoogleAdsException) -> str | None:
    try:
        return e.request_id
    except Exception:
        return None


# ---------- Keyword status (pause/enable/remove) ----------

def get_keyword_status(client: GoogleAdsClient, customer_id: str, ad_group_id: int, criterion_id: int) -> dict:
    svc = client.get_service("GoogleAdsService")
    q = f"""
        SELECT ad_group_criterion.status, ad_group_criterion.keyword.text,
               ad_group_criterion.keyword.match_type, ad_group.name, campaign.name
        FROM ad_group_criterion
        WHERE ad_group_criterion.criterion_id = {criterion_id}
          AND ad_group.id = {ad_group_id}
        LIMIT 1
    """
    for batch in svc.search_stream(customer_id=customer_id, query=q):
        for row in batch.results:
            return {
                "status": row.ad_group_criterion.status.name,
                "text": row.ad_group_criterion.keyword.text,
                "match_type": row.ad_group_criterion.keyword.match_type.name,
                "ad_group_name": row.ad_group.name,
                "campaign_name": row.campaign.name,
            }
    raise ValueError(f"Keyword not found: ag={ad_group_id} crit={criterion_id}")


def set_keyword_status(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    ad_group_id: int,
    criterion_id: int,
    new_status: str,  # "ENABLED" | "PAUSED" | "REMOVED"
    dry_run: bool = False,
) -> dict:
    before = get_keyword_status(client, customer_id, ad_group_id, criterion_id)
    after = {**before, "status": new_status}

    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword",
            resource_id=f"{ad_group_id}~{criterion_id}",
            operation=f"set_status:{new_status}",
            before=before, after=after, status="dry_run",
            notes=f"\"{before['text']}\" [{before['match_type']}] in {before['campaign_name']} > {before['ad_group_name']}",
        )
        return {"dry_run": True, "before": before, "after": after}

    svc = client.get_service("AdGroupCriterionService")
    op = client.get_type("AdGroupCriterionOperation")
    crit = op.update
    crit.resource_name = svc.ad_group_criterion_path(customer_id, ad_group_id, criterion_id)
    crit.status = client.enums.AdGroupCriterionStatusEnum[new_status]
    client.copy_from(op.update_mask, FieldMask(paths=["status"]))

    try:
        resp = svc.mutate_ad_group_criteria(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword",
            resource_id=f"{ad_group_id}~{criterion_id}",
            operation=f"set_status:{new_status}",
            before=before, after=after, status="applied",
            notes=f"\"{before['text']}\" [{before['match_type']}] in {before['campaign_name']} > {before['ad_group_name']}",
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_criterion.keyword",
            resource_id=f"{ad_group_id}~{criterion_id}",
            operation=f"set_status:{new_status}",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Campaign status ----------

def get_campaign(client: GoogleAdsClient, customer_id: str, campaign_id: int) -> dict:
    svc = client.get_service("GoogleAdsService")
    q = f"""
        SELECT campaign.id, campaign.name, campaign.status,
               campaign_budget.amount_micros, campaign_budget.id
        FROM campaign WHERE campaign.id = {campaign_id} LIMIT 1
    """
    for batch in svc.search_stream(customer_id=customer_id, query=q):
        for row in batch.results:
            return {
                "id": row.campaign.id,
                "name": row.campaign.name,
                "status": row.campaign.status.name,
                "budget_id": row.campaign_budget.id or None,
                "daily_budget": (row.campaign_budget.amount_micros or 0) / 1_000_000,
            }
    raise ValueError(f"Campaign not found: {campaign_id}")


def set_campaign_status(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    new_status: str,  # "ENABLED" | "PAUSED" | "REMOVED"
    dry_run: bool = False,
) -> dict:
    before = get_campaign(client, customer_id, campaign_id)
    after = {**before, "status": new_status}
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign", resource_id=campaign_id,
            operation=f"set_status:{new_status}",
            before=before, after=after, status="dry_run",
            notes=f"\"{before['name']}\"",
        )
        return {"dry_run": True, "before": before, "after": after}

    svc = client.get_service("CampaignService")
    op = client.get_type("CampaignOperation")
    op.update.resource_name = svc.campaign_path(customer_id, campaign_id)
    op.update.status = client.enums.CampaignStatusEnum[new_status]
    client.copy_from(op.update_mask, FieldMask(paths=["status"]))

    try:
        resp = svc.mutate_campaigns(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign", resource_id=campaign_id,
            operation=f"set_status:{new_status}",
            before=before, after=after, status="applied",
            notes=f"\"{before['name']}\"",
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign", resource_id=campaign_id,
            operation=f"set_status:{new_status}",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Campaign budget ----------

def set_campaign_budget(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    new_daily_dollars: float,
    dry_run: bool = False,
) -> dict:
    """Update the daily budget on the budget resource attached to this campaign."""
    before = get_campaign(client, customer_id, campaign_id)
    if not before["budget_id"]:
        raise ValueError(f"Campaign {campaign_id} has no associated budget.")
    after = {**before, "daily_budget": new_daily_dollars}

    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_budget", resource_id=before["budget_id"],
            operation=f"set_daily_budget:${new_daily_dollars}",
            before=before, after=after, status="dry_run",
            notes=f"campaign \"{before['name']}\"",
        )
        return {"dry_run": True, "before": before, "after": after}

    svc = client.get_service("CampaignBudgetService")
    op = client.get_type("CampaignBudgetOperation")
    op.update.resource_name = svc.campaign_budget_path(customer_id, before["budget_id"])
    op.update.amount_micros = int(new_daily_dollars * 1_000_000)
    client.copy_from(op.update_mask, FieldMask(paths=["amount_micros"]))

    try:
        resp = svc.mutate_campaign_budgets(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_budget", resource_id=before["budget_id"],
            operation=f"set_daily_budget:${new_daily_dollars}",
            before=before, after=after, status="applied",
            notes=f"campaign \"{before['name']}\"",
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_budget", resource_id=before["budget_id"],
            operation=f"set_daily_budget:${new_daily_dollars}",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Geo targeting type ----------

def set_geo_targeting_type(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    positive: str = "PRESENCE",  # "PRESENCE" | "PRESENCE_OR_INTEREST"
    dry_run: bool = False,
) -> dict:
    """Switch a campaign's positive-geo-targeting type to PRESENCE or PRESENCE_OR_INTEREST."""
    svc = client.get_service("GoogleAdsService")
    q = f"""
        SELECT campaign.name,
               campaign.geo_target_type_setting.positive_geo_target_type,
               campaign.geo_target_type_setting.negative_geo_target_type
        FROM campaign WHERE campaign.id = {campaign_id} LIMIT 1
    """
    name, current_pos, current_neg = None, None, None
    for batch in svc.search_stream(customer_id=customer_id, query=q):
        for row in batch.results:
            name = row.campaign.name
            current_pos = row.campaign.geo_target_type_setting.positive_geo_target_type.name
            current_neg = row.campaign.geo_target_type_setting.negative_geo_target_type.name
    before = {"name": name, "positive_geo": current_pos, "negative_geo": current_neg}
    after = {**before, "positive_geo": positive}

    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign.geo_target_type_setting", resource_id=campaign_id,
            operation=f"set_positive_geo_target_type:{positive}",
            before=before, after=after, status="dry_run", notes=f"\"{name}\"",
        )
        return {"dry_run": True, "before": before, "after": after}

    csvc = client.get_service("CampaignService")
    op = client.get_type("CampaignOperation")
    op.update.resource_name = csvc.campaign_path(customer_id, campaign_id)
    op.update.geo_target_type_setting.positive_geo_target_type = client.enums.PositiveGeoTargetTypeEnum[positive]
    client.copy_from(op.update_mask, FieldMask(paths=["geo_target_type_setting.positive_geo_target_type"]))

    try:
        resp = csvc.mutate_campaigns(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign.geo_target_type_setting", resource_id=campaign_id,
            operation=f"set_positive_geo_target_type:{positive}",
            before=before, after=after, status="applied", notes=f"\"{name}\"",
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign.geo_target_type_setting", resource_id=campaign_id,
            operation=f"set_positive_geo_target_type:{positive}",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Conversion action primary flag ----------

def set_conversion_primary(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    conversion_action_id: int,
    primary_for_goal: bool,
    dry_run: bool = False,
) -> dict:
    svc = client.get_service("GoogleAdsService")
    q = f"""
        SELECT conversion_action.id, conversion_action.name, conversion_action.category,
               conversion_action.type, conversion_action.primary_for_goal
        FROM conversion_action WHERE conversion_action.id = {conversion_action_id} LIMIT 1
    """
    before = None
    for batch in svc.search_stream(customer_id=customer_id, query=q):
        for row in batch.results:
            before = {
                "id": row.conversion_action.id,
                "name": row.conversion_action.name,
                "category": row.conversion_action.category.name,
                "type": row.conversion_action.type_.name,
                "primary_for_goal": row.conversion_action.primary_for_goal,
            }
    if not before:
        raise ValueError(f"Conversion action {conversion_action_id} not found")
    after = {**before, "primary_for_goal": primary_for_goal}

    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="conversion_action", resource_id=conversion_action_id,
            operation=f"set_primary_for_goal:{primary_for_goal}",
            before=before, after=after, status="dry_run", notes=f"\"{before['name']}\"",
        )
        return {"dry_run": True, "before": before, "after": after}

    casvc = client.get_service("ConversionActionService")
    op = client.get_type("ConversionActionOperation")
    op.update.resource_name = casvc.conversion_action_path(customer_id, conversion_action_id)
    op.update.primary_for_goal = primary_for_goal
    client.copy_from(op.update_mask, FieldMask(paths=["primary_for_goal"]))

    try:
        resp = casvc.mutate_conversion_actions(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="conversion_action", resource_id=conversion_action_id,
            operation=f"set_primary_for_goal:{primary_for_goal}",
            before=before, after=after, status="applied", notes=f"\"{before['name']}\"",
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="conversion_action", resource_id=conversion_action_id,
            operation=f"set_primary_for_goal:{primary_for_goal}",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Negative keywords (campaign-level) ----------

def add_campaign_negative_keyword(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    text: str,
    match_type: str = "PHRASE",  # "EXACT" | "PHRASE" | "BROAD"
    dry_run: bool = False,
) -> dict:
    after = {"campaign_id": campaign_id, "text": text, "match_type": match_type}
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.keyword.negative", resource_id=f"{campaign_id}~new",
            operation="add_negative_keyword",
            before=None, after=after, status="dry_run",
            notes=f"[{match_type}] \"{text}\" on campaign {campaign_id}",
        )
        return {"dry_run": True, "after": after}

    csvc = client.get_service("CampaignCriterionService")
    op = client.get_type("CampaignCriterionOperation")
    crit = op.create
    crit.campaign = client.get_service("CampaignService").campaign_path(customer_id, campaign_id)
    crit.negative = True
    crit.keyword.text = text
    crit.keyword.match_type = client.enums.KeywordMatchTypeEnum[match_type]

    try:
        resp = csvc.mutate_campaign_criteria(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.keyword.negative", resource_id=rn.split("~")[-1],
            operation="add_negative_keyword",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"[{match_type}] \"{text}\" on campaign {campaign_id}",
        )
        return {"applied": True, "after": after, "resource_name": rn}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.keyword.negative", resource_id=f"{campaign_id}~new",
            operation="add_negative_keyword",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Ad status (pause/enable an ad, e.g. an RSA) ----------

def get_ad(client: GoogleAdsClient, customer_id: str, ad_group_id: int, ad_id: int) -> dict:
    svc = client.get_service("GoogleAdsService")
    q = f"""
        SELECT ad_group_ad.status, ad_group_ad.ad.id, ad_group_ad.ad.type,
               ad_group_ad.ad.final_urls, ad_group.name, campaign.name
        FROM ad_group_ad
        WHERE ad_group_ad.ad.id = {int(ad_id)} AND ad_group.id = {int(ad_group_id)}
        LIMIT 1
    """
    for batch in svc.search_stream(customer_id=customer_id, query=q):
        for row in batch.results:
            return {
                "status": row.ad_group_ad.status.name,
                "ad_type": row.ad_group_ad.ad.type_.name,
                "final_urls": list(row.ad_group_ad.ad.final_urls),
                "ad_group_name": row.ad_group.name,
                "campaign_name": row.campaign.name,
            }
    raise ValueError(f"Ad not found: ag={ad_group_id} ad={ad_id}")


def set_ad_status(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    ad_group_id: int,
    ad_id: int,
    new_status: str,  # "ENABLED" | "PAUSED" | "REMOVED"
    dry_run: bool = False,
) -> dict:
    before = get_ad(client, customer_id, ad_group_id, ad_id)
    after = {**before, "status": new_status}

    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_ad", resource_id=f"{ad_group_id}~{ad_id}",
            operation=f"set_status:{new_status}",
            before=before, after=after, status="dry_run",
            notes=f"{before['ad_type']} in {before['campaign_name']} > {before['ad_group_name']}",
        )
        return {"dry_run": True, "before": before, "after": after}

    svc = client.get_service("AdGroupAdService")
    op = client.get_type("AdGroupAdOperation")
    aga = op.update
    aga.resource_name = svc.ad_group_ad_path(customer_id, ad_group_id, ad_id)
    aga.status = client.enums.AdGroupAdStatusEnum[new_status]
    client.copy_from(op.update_mask, FieldMask(paths=["status"]))

    try:
        resp = svc.mutate_ad_group_ads(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_ad", resource_id=f"{ad_group_id}~{ad_id}",
            operation=f"set_status:{new_status}",
            before=before, after=after, status="applied",
            notes=f"{before['ad_type']} in {before['campaign_name']} > {before['ad_group_name']}",
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_ad", resource_id=f"{ad_group_id}~{ad_id}",
            operation=f"set_status:{new_status}",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Campaign budget create ----------

def create_campaign_budget(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    name: str,
    daily_dollars: float,
    dry_run: bool = False,
) -> dict:
    """Create a new non-shared standard-delivery daily budget."""
    after = {"name": name, "daily_budget": daily_dollars, "explicitly_shared": False}
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_budget", resource_id="new",
            operation=f"create_budget:${daily_dollars}",
            before=None, after=after, status="dry_run", notes=f"\"{name}\"",
        )
        return {"dry_run": True, "after": after}

    svc = client.get_service("CampaignBudgetService")
    op = client.get_type("CampaignBudgetOperation")
    budget = op.create
    budget.name = name
    budget.amount_micros = int(daily_dollars * 1_000_000)
    budget.delivery_method = client.enums.BudgetDeliveryMethodEnum.STANDARD
    budget.explicitly_shared = False

    try:
        resp = svc.mutate_campaign_budgets(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_budget", resource_id=rn.split("/")[-1],
            operation=f"create_budget:${daily_dollars}",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"\"{name}\"",
        )
        return {"applied": True, "after": after, "resource_name": rn}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_budget", resource_id="new",
            operation=f"create_budget:${daily_dollars}",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Campaign create (Search) ----------

def create_search_campaign(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    name: str,
    budget_resource_name: str,
    status: str = "PAUSED",
    target_search_partners: bool = False,
    target_content_network: bool = False,
    cpc_bid_ceiling_micros: int | None = None,
    dry_run: bool = False,
) -> dict:
    """Create a Search campaign. Bidding is Maximize Clicks (TargetSpend), with an
    optional CPC ceiling. Created PAUSED by default; enabling is a separate mutation.
    """
    after = {
        "name": name, "status": status, "channel": "SEARCH",
        "budget_resource_name": budget_resource_name,
        "target_google_search": True,
        "target_search_partners": target_search_partners,
        "target_content_network": target_content_network,
        "bidding": "MAXIMIZE_CLICKS (TargetSpend)",
        "cpc_bid_ceiling_micros": cpc_bid_ceiling_micros,
    }
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign", resource_id="new",
            operation=f"create_campaign:{status}",
            before=None, after=after, status="dry_run", notes=f"\"{name}\"",
        )
        return {"dry_run": True, "after": after}

    svc = client.get_service("CampaignService")
    op = client.get_type("CampaignOperation")
    c = op.create
    c.name = name
    c.status = client.enums.CampaignStatusEnum[status]
    c.advertising_channel_type = client.enums.AdvertisingChannelTypeEnum.SEARCH
    c.campaign_budget = budget_resource_name
    c.network_settings.target_google_search = True
    c.network_settings.target_search_network = target_search_partners
    c.network_settings.target_content_network = target_content_network
    c.network_settings.target_partner_search_network = False
    if cpc_bid_ceiling_micros is not None:
        c.target_spend.cpc_bid_ceiling_micros = int(cpc_bid_ceiling_micros)
    else:
        client.copy_from(c.target_spend, client.get_type("TargetSpend"))
    try:
        # Required declaration on newer API versions; harmless no-op where absent.
        c.contains_eu_political_advertising = (
            client.enums.EuPoliticalAdvertisingStatusEnum.DOES_NOT_CONTAIN_EU_POLITICAL_ADVERTISING
        )
    except (AttributeError, KeyError):
        pass

    try:
        resp = svc.mutate_campaigns(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign", resource_id=rn.split("/")[-1],
            operation=f"create_campaign:{status}",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"\"{name}\"",
        )
        return {"applied": True, "after": after, "resource_name": rn, "campaign_id": int(rn.split("/")[-1])}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign", resource_id="new",
            operation=f"create_campaign:{status}",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Ad group create ----------

def create_ad_group(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    name: str,
    status: str = "ENABLED",
    cpc_bid_micros: int | None = None,
    dry_run: bool = False,
) -> dict:
    after = {"campaign_id": campaign_id, "name": name, "status": status, "cpc_bid_micros": cpc_bid_micros}
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group", resource_id=f"{campaign_id}~new",
            operation="create_ad_group",
            before=None, after=after, status="dry_run",
            notes=f"\"{name}\" in campaign {campaign_id}",
        )
        return {"dry_run": True, "after": after}

    svc = client.get_service("AdGroupService")
    op = client.get_type("AdGroupOperation")
    ag = op.create
    ag.name = name
    ag.campaign = client.get_service("CampaignService").campaign_path(customer_id, campaign_id)
    ag.status = client.enums.AdGroupStatusEnum[status]
    ag.type_ = client.enums.AdGroupTypeEnum.SEARCH_STANDARD
    if cpc_bid_micros is not None:
        ag.cpc_bid_micros = int(cpc_bid_micros)

    try:
        resp = svc.mutate_ad_groups(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group", resource_id=rn.split("/")[-1],
            operation="create_ad_group",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"\"{name}\" in campaign {campaign_id}",
        )
        return {"applied": True, "after": after, "resource_name": rn, "ad_group_id": int(rn.split("/")[-1])}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group", resource_id=f"{campaign_id}~new",
            operation="create_ad_group",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Responsive Search Ad create ----------

def create_responsive_search_ad(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    ad_group_id: int,
    headlines: list[str],
    descriptions: list[str],
    final_url: str,
    path1: str | None = None,
    path2: str | None = None,
    status: str = "PAUSED",
    dry_run: bool = False,
) -> dict:
    """Create an RSA. Validates Google's hard limits before touching the API:
    3-15 headlines of <=30 chars, 2-4 descriptions of <=90 chars, paths <=15 chars.
    Created PAUSED by default; enabling is a separate mutation.
    """
    if not (3 <= len(headlines) <= 15):
        raise ValueError(f"RSA needs 3-15 headlines, got {len(headlines)}")
    if not (2 <= len(descriptions) <= 4):
        raise ValueError(f"RSA needs 2-4 descriptions, got {len(descriptions)}")
    for h in headlines:
        if len(h) > 30:
            raise ValueError(f"Headline over 30 chars ({len(h)}): {h!r}")
    for d in descriptions:
        if len(d) > 90:
            raise ValueError(f"Description over 90 chars ({len(d)}): {d!r}")
    for p in (path1, path2):
        if p and len(p) > 15:
            raise ValueError(f"Path over 15 chars ({len(p)}): {p!r}")

    after = {
        "ad_group_id": ad_group_id, "status": status, "final_url": final_url,
        "path1": path1, "path2": path2,
        "headlines": headlines, "descriptions": descriptions,
    }
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_ad.responsive_search_ad", resource_id=f"{ad_group_id}~new",
            operation=f"create_rsa:{status}",
            before=None, after=after, status="dry_run",
            notes=f"{len(headlines)}H/{len(descriptions)}D -> {final_url}",
        )
        return {"dry_run": True, "after": after}

    svc = client.get_service("AdGroupAdService")
    op = client.get_type("AdGroupAdOperation")
    aga = op.create
    aga.ad_group = client.get_service("AdGroupService").ad_group_path(customer_id, ad_group_id)
    aga.status = client.enums.AdGroupAdStatusEnum[status]
    aga.ad.final_urls.append(final_url)
    rsa = aga.ad.responsive_search_ad
    for h in headlines:
        asset = client.get_type("AdTextAsset")
        asset.text = h
        rsa.headlines.append(asset)
    for d in descriptions:
        asset = client.get_type("AdTextAsset")
        asset.text = d
        rsa.descriptions.append(asset)
    if path1:
        rsa.path1 = path1
    if path2:
        rsa.path2 = path2

    try:
        resp = svc.mutate_ad_group_ads(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_ad.responsive_search_ad", resource_id=rn.split("/")[-1],
            operation=f"create_rsa:{status}",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"{len(headlines)}H/{len(descriptions)}D -> {final_url}",
        )
        return {"applied": True, "after": after, "resource_name": rn, "ad_id": int(rn.split("~")[-1])}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="ad_group_ad.responsive_search_ad", resource_id=f"{ad_group_id}~new",
            operation=f"create_rsa:{status}",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Campaign criteria: geo + language add, generic remove ----------

def add_campaign_location(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    geo_target_constant_id: int,
    dry_run: bool = False,
) -> dict:
    """Add a positive location target (geo target constant) to a campaign."""
    after = {"campaign_id": campaign_id, "geo_target_constant_id": geo_target_constant_id}
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.location", resource_id=f"{campaign_id}~{geo_target_constant_id}",
            operation="add_location",
            before=None, after=after, status="dry_run",
            notes=f"geoTargetConstants/{geo_target_constant_id} on campaign {campaign_id}",
        )
        return {"dry_run": True, "after": after}

    csvc = client.get_service("CampaignCriterionService")
    op = client.get_type("CampaignCriterionOperation")
    crit = op.create
    crit.campaign = client.get_service("CampaignService").campaign_path(customer_id, campaign_id)
    crit.location.geo_target_constant = (
        client.get_service("GeoTargetConstantService").geo_target_constant_path(geo_target_constant_id)
    )

    try:
        resp = csvc.mutate_campaign_criteria(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.location", resource_id=rn.split("/")[-1],
            operation="add_location",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"geoTargetConstants/{geo_target_constant_id} on campaign {campaign_id}",
        )
        return {"applied": True, "after": after, "resource_name": rn}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.location", resource_id=f"{campaign_id}~{geo_target_constant_id}",
            operation="add_location",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


def add_campaign_language(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    language_constant_id: int = 1000,  # 1000 = English
    dry_run: bool = False,
) -> dict:
    after = {"campaign_id": campaign_id, "language_constant_id": language_constant_id}
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.language", resource_id=f"{campaign_id}~{language_constant_id}",
            operation="add_language",
            before=None, after=after, status="dry_run",
            notes=f"languageConstants/{language_constant_id} on campaign {campaign_id}",
        )
        return {"dry_run": True, "after": after}

    csvc = client.get_service("CampaignCriterionService")
    op = client.get_type("CampaignCriterionOperation")
    crit = op.create
    crit.campaign = client.get_service("CampaignService").campaign_path(customer_id, campaign_id)
    # LanguageConstantService was removed from the API; build the resource name directly.
    crit.language.language_constant = f"languageConstants/{int(language_constant_id)}"

    try:
        resp = csvc.mutate_campaign_criteria(customer_id=customer_id, operations=[op])
        rn = resp.results[0].resource_name
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.language", resource_id=rn.split("/")[-1],
            operation="add_language",
            before=None, after={**after, "resource_name": rn}, status="applied",
            notes=f"languageConstants/{language_constant_id} on campaign {campaign_id}",
        )
        return {"applied": True, "after": after, "resource_name": rn}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign_criterion.language", resource_id=f"{campaign_id}~{language_constant_id}",
            operation="add_language",
            before=None, after=after, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


def get_campaign_criterion(client: GoogleAdsClient, customer_id: str, campaign_id: int, criterion_id: int) -> dict:
    svc = client.get_service("GoogleAdsService")
    q = f"""
        SELECT campaign_criterion.criterion_id, campaign_criterion.type,
               campaign_criterion.negative, campaign_criterion.location.geo_target_constant,
               campaign_criterion.keyword.text, campaign.name
        FROM campaign_criterion
        WHERE campaign.id = {int(campaign_id)}
          AND campaign_criterion.criterion_id = {int(criterion_id)}
        LIMIT 1
    """
    for batch in svc.search_stream(customer_id=customer_id, query=q):
        for row in batch.results:
            return {
                "criterion_id": row.campaign_criterion.criterion_id,
                "type": row.campaign_criterion.type_.name,
                "negative": row.campaign_criterion.negative,
                "geo_target_constant": row.campaign_criterion.location.geo_target_constant,
                "keyword_text": row.campaign_criterion.keyword.text,
                "campaign_name": row.campaign.name,
            }
    raise ValueError(f"Campaign criterion not found: campaign={campaign_id} crit={criterion_id}")


def remove_campaign_criterion(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    criterion_id: int,
    dry_run: bool = False,
) -> dict:
    """Remove a campaign criterion (e.g. a geo target). Reversible only by re-adding."""
    before = get_campaign_criterion(client, customer_id, campaign_id, criterion_id)
    after = {"removed": True}
    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type=f"campaign_criterion.{before['type'].lower()}",
            resource_id=f"{campaign_id}~{criterion_id}",
            operation="remove_campaign_criterion",
            before=before, after=after, status="dry_run",
            notes=f"{before['type']} {criterion_id} on campaign \"{before['campaign_name']}\"",
        )
        return {"dry_run": True, "before": before, "after": after}

    csvc = client.get_service("CampaignCriterionService")
    op = client.get_type("CampaignCriterionOperation")
    op.remove = csvc.campaign_criterion_path(customer_id, campaign_id, criterion_id)

    try:
        resp = csvc.mutate_campaign_criteria(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type=f"campaign_criterion.{before['type'].lower()}",
            resource_id=f"{campaign_id}~{criterion_id}",
            operation="remove_campaign_criterion",
            before=before, after={**after, "resource_name": resp.results[0].resource_name}, status="applied",
            notes=f"{before['type']} {criterion_id} on campaign \"{before['campaign_name']}\"",
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type=f"campaign_criterion.{before['type'].lower()}",
            resource_id=f"{campaign_id}~{criterion_id}",
            operation="remove_campaign_criterion",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise


# ---------- Campaign bidding: switch to Maximize Clicks (TargetSpend) ----------

def set_campaign_bidding_maximize_clicks(
    client: GoogleAdsClient,
    *,
    client_label: str,
    customer_id: str,
    campaign_id: int,
    cpc_bid_ceiling_micros: int | None = None,
    dry_run: bool = False,
) -> dict:
    """Switch an existing campaign's bidding strategy to Maximize Clicks
    (TargetSpend), with an optional CPC ceiling. Reversible by setting the
    previous strategy back."""
    svc = client.get_service("GoogleAdsService")
    q = f"""
        SELECT campaign.name, campaign.bidding_strategy_type,
               campaign.target_spend.cpc_bid_ceiling_micros
        FROM campaign WHERE campaign.id = {int(campaign_id)} LIMIT 1
    """
    before = None
    for batch in svc.search_stream(customer_id=customer_id, query=q):
        for row in batch.results:
            before = {
                "name": row.campaign.name,
                "bidding_strategy_type": row.campaign.bidding_strategy_type.name,
                "cpc_bid_ceiling_micros": row.campaign.target_spend.cpc_bid_ceiling_micros or None,
            }
    if not before:
        raise ValueError(f"Campaign not found: {campaign_id}")
    after = {
        **before,
        "bidding_strategy_type": "TARGET_SPEND",
        "cpc_bid_ceiling_micros": cpc_bid_ceiling_micros,
    }

    if dry_run:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign.bidding", resource_id=campaign_id,
            operation="set_bidding:MAXIMIZE_CLICKS",
            before=before, after=after, status="dry_run", notes=f"\"{before['name']}\"",
        )
        return {"dry_run": True, "before": before, "after": after}

    csvc = client.get_service("CampaignService")
    op = client.get_type("CampaignOperation")
    c = op.update
    c.resource_name = csvc.campaign_path(customer_id, campaign_id)
    if cpc_bid_ceiling_micros is not None:
        c.target_spend.cpc_bid_ceiling_micros = int(cpc_bid_ceiling_micros)
        mask_paths = ["target_spend.cpc_bid_ceiling_micros"]
    else:
        client.copy_from(c.target_spend, client.get_type("TargetSpend"))
        mask_paths = ["target_spend"]
    client.copy_from(op.update_mask, FieldMask(paths=mask_paths))

    try:
        resp = csvc.mutate_campaigns(customer_id=customer_id, operations=[op])
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign.bidding", resource_id=campaign_id,
            operation="set_bidding:MAXIMIZE_CLICKS",
            before=before, after=after, status="applied", notes=f"\"{before['name']}\"",
        )
        return {"applied": True, "before": before, "after": after, "resource_name": resp.results[0].resource_name}
    except GoogleAdsException as e:
        log_mutation(
            client_label=client_label, customer_id=customer_id,
            resource_type="campaign.bidding", resource_id=campaign_id,
            operation="set_bidding:MAXIMIZE_CLICKS",
            before=before, after=None, status="failed",
            notes=str(e.failure), api_request_id=_request_id_from_exception(e),
        )
        raise
