"""Composite report helper: campaigns + ranked keyword lists.

Used by the skill for "give me the full breakdown" / morning-report style asks.
"""
from __future__ import annotations

from google.ads.googleads.client import GoogleAdsClient

from .campaigns import fetch_campaign_performance
from .keywords import fetch_keyword_performance


def rank_keywords(keywords: list[dict], n: int = 5) -> dict:
    """Return best/worst by CPA among converters + biggest wasted-spend leaks."""
    converters = [k for k in keywords if k["conversions"] > 0]
    leaks = [k for k in keywords if k["conversions"] == 0 and k["cost"] > 0]
    return {
        "best_cpa": sorted(converters, key=lambda k: k["cost_per_conversion"])[:n],
        "worst_cpa": sorted(converters, key=lambda k: k["cost_per_conversion"], reverse=True)[:n],
        "wasted_spend": sorted(leaks, key=lambda k: k["cost"], reverse=True)[:n],
    }


def get_full_report(
    client: GoogleAdsClient,
    customer_id: str,
    days: int = 30,
    only_active_campaigns: bool = True,
    rank_n: int = 5,
) -> dict:
    """Combined campaigns + ranked keyword lists, all in one call."""
    campaigns = fetch_campaign_performance(client, customer_id, days=days)
    keywords = fetch_keyword_performance(
        client, customer_id, days=days, only_active_campaigns=only_active_campaigns
    )
    ranked = rank_keywords(keywords, n=rank_n)
    return {
        "days": days,
        "campaigns": campaigns,
        "keywords_total": len(keywords),
        "best_cpa_keywords": ranked["best_cpa"],
        "worst_cpa_keywords": ranked["worst_cpa"],
        "wasted_spend_keywords": ranked["wasted_spend"],
    }
