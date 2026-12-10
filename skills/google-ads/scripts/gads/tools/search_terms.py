"""Search term reports: what users actually typed that triggered ads.

Highest-leverage diagnostic. Use to identify negative keyword candidates
(search terms with cost > 0 and conversions = 0 that don't match offer intent).

"""
from __future__ import annotations

from datetime import date, timedelta

from google.ads.googleads.client import GoogleAdsClient


def _build_query(start: date, end: date) -> str:
    return f"""
        SELECT
            search_term_view.search_term,
            search_term_view.status,
            segments.keyword.info.text,
            segments.keyword.info.match_type,
            ad_group.id,
            ad_group.name,
            campaign.id,
            campaign.name,
            metrics.impressions,
            metrics.clicks,
            metrics.cost_micros,
            metrics.conversions,
            metrics.cost_per_conversion
        FROM search_term_view
        WHERE segments.date BETWEEN '{start.isoformat()}' AND '{end.isoformat()}'
        ORDER BY metrics.cost_micros DESC
    """


def fetch_search_terms(
    client: GoogleAdsClient,
    customer_id: str,
    days: int = 30,
    top_n: int = 50,
) -> list[dict]:
    """Pull aggregated search-term metrics. Returns top `top_n` by cost.

    Status values:
      - ADDED: already added as a positive keyword
      - EXCLUDED: already a negative keyword
      - NONE: neither, candidate for action
      - UNKNOWN / ADDED_EXCLUDED
    """
    end = date.today()
    start = end - timedelta(days=days)
    service = client.get_service("GoogleAdsService")

    rows: list[dict] = []
    for row in service.search(customer_id=customer_id, query=_build_query(start, end)):
        m = row.metrics
        kw = row.segments.keyword.info
        rows.append({
            "search_term": row.search_term_view.search_term,
            "status": row.search_term_view.status.name,
            "triggering_keyword": kw.text,
            "triggering_match_type": kw.match_type.name,
            "ad_group_id": row.ad_group.id,
            "ad_group_name": row.ad_group.name,
            "campaign_id": row.campaign.id,
            "campaign_name": row.campaign.name,
            "impressions": m.impressions,
            "clicks": m.clicks,
            "cost": m.cost_micros / 1_000_000,
            "conversions": m.conversions,
            "cost_per_conversion": m.cost_per_conversion / 1_000_000 if m.cost_per_conversion else 0.0,
        })
        if len(rows) >= top_n:
            break
    return rows
