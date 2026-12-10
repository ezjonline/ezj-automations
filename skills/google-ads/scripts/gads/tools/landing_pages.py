"""Per-campaign landing-page URLs (final_urls on non-removed ads)."""
from __future__ import annotations

from collections import defaultdict

from google.ads.googleads.client import GoogleAdsClient


_QUERY = """
    SELECT
        campaign.id,
        campaign.name,
        ad_group_ad.ad.final_urls,
        ad_group_ad.status
    FROM ad_group_ad
    WHERE ad_group_ad.status != 'REMOVED'
"""


def fetch_campaign_landing_pages(
    client: GoogleAdsClient, customer_id: str
) -> list[dict]:
    """One row per campaign with the set of distinct final-page URLs in use."""
    service = client.get_service("GoogleAdsService")

    urls_by_campaign: dict[int, set[str]] = defaultdict(set)
    names_by_campaign: dict[int, str] = {}

    for row in service.search(customer_id=customer_id, query=_QUERY):
        campaign_id = row.campaign.id
        names_by_campaign[campaign_id] = row.campaign.name
        for u in row.ad_group_ad.ad.final_urls:
            urls_by_campaign[campaign_id].add(u)

    out: list[dict] = []
    for campaign_id, urls in urls_by_campaign.items():
        out.append({
            "campaign_id": str(campaign_id),
            "campaign_name": names_by_campaign.get(campaign_id, ""),
            "final_urls": sorted(urls),
        })
    out.sort(key=lambda r: r["campaign_name"])
    return out
