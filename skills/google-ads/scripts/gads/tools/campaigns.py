"""Campaign-level performance queries."""
from __future__ import annotations

from datetime import date, timedelta

from google.ads.googleads.client import GoogleAdsClient


def _build_query(start: date, end: date) -> str:
    return f"""
        SELECT
            campaign.id,
            campaign.name,
            campaign.status,
            campaign.advertising_channel_type,
            metrics.impressions,
            metrics.clicks,
            metrics.ctr,
            metrics.cost_micros,
            metrics.conversions,
            metrics.cost_per_conversion,
            metrics.average_cpc
        FROM campaign
        WHERE segments.date BETWEEN '{start.isoformat()}' AND '{end.isoformat()}'
        ORDER BY metrics.cost_micros DESC
    """


def fetch_campaign_performance(
    client: GoogleAdsClient, customer_id: str, days: int = 30
) -> list[dict]:
    """Pull aggregated per-campaign metrics over the last `days` days."""
    end = date.today()
    start = end - timedelta(days=days)
    service = client.get_service("GoogleAdsService")

    rows: list[dict] = []
    for row in service.search(customer_id=customer_id, query=_build_query(start, end)):
        c = row.campaign
        m = row.metrics
        rows.append({
            "campaign_id": c.id,
            "campaign_name": c.name,
            "status": c.status.name,
            "channel": c.advertising_channel_type.name,
            "impressions": m.impressions,
            "clicks": m.clicks,
            "ctr": m.ctr,
            "cost": m.cost_micros / 1_000_000,
            "conversions": m.conversions,
            "cost_per_conversion": m.cost_per_conversion / 1_000_000 if m.cost_per_conversion else 0.0,
            "avg_cpc": m.average_cpc / 1_000_000 if m.average_cpc else 0.0,
        })
    return rows
