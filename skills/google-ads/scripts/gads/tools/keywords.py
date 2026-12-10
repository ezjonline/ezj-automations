"""Keyword-level performance queries."""
from __future__ import annotations

from datetime import date, timedelta

from google.ads.googleads.client import GoogleAdsClient


def _build_query(start: date, end: date, only_active_campaigns: bool) -> str:
    campaign_filter = " AND campaign.status = 'ENABLED'" if only_active_campaigns else ""
    return f"""
        SELECT
            ad_group_criterion.criterion_id,
            ad_group_criterion.keyword.text,
            ad_group_criterion.keyword.match_type,
            ad_group_criterion.status,
            ad_group.id,
            ad_group.name,
            campaign.id,
            campaign.name,
            campaign.status,
            metrics.impressions,
            metrics.clicks,
            metrics.ctr,
            metrics.cost_micros,
            metrics.conversions,
            metrics.cost_per_conversion,
            metrics.average_cpc
        FROM keyword_view
        WHERE segments.date BETWEEN '{start.isoformat()}' AND '{end.isoformat()}'
            AND ad_group_criterion.status != 'REMOVED'{campaign_filter}
        ORDER BY metrics.cost_micros DESC
    """


def fetch_keyword_performance(
    client: GoogleAdsClient,
    customer_id: str,
    days: int = 30,
    only_active_campaigns: bool = True,
) -> list[dict]:
    """Pull aggregated per-keyword metrics over the last `days` days."""
    end = date.today()
    start = end - timedelta(days=days)
    service = client.get_service("GoogleAdsService")

    rows: list[dict] = []
    for row in service.search(
        customer_id=customer_id,
        query=_build_query(start, end, only_active_campaigns),
    ):
        kw = row.ad_group_criterion.keyword
        m = row.metrics
        rows.append({
            "criterion_id": row.ad_group_criterion.criterion_id,
            "keyword_text": kw.text,
            "match_type": kw.match_type.name,
            "status": row.ad_group_criterion.status.name,
            "ad_group_id": row.ad_group.id,
            "ad_group_name": row.ad_group.name,
            "campaign_id": row.campaign.id,
            "campaign_name": row.campaign.name,
            "campaign_status": row.campaign.status.name,
            "impressions": m.impressions,
            "clicks": m.clicks,
            "ctr": m.ctr,
            "cost": m.cost_micros / 1_000_000,
            "conversions": m.conversions,
            "cost_per_conversion": m.cost_per_conversion / 1_000_000 if m.cost_per_conversion else 0.0,
            "avg_cpc": m.average_cpc / 1_000_000 if m.average_cpc else 0.0,
        })
    return rows
