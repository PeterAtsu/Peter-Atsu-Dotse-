"""
Configuration for the Ghana National Chamber of Commerce Media Monitor.
Set credentials via environment variables or a .env file.
"""

import os
from dataclasses import dataclass, field
from typing import List


@dataclass
class Config:
    # ── API credentials ────────────────────────────────────────────────────────
    newsapi_key: str = field(default_factory=lambda: os.getenv("NEWSAPI_KEY", ""))
    twitter_bearer_token: str = field(
        default_factory=lambda: os.getenv("TWITTER_BEARER_TOKEN", "")
    )

    # ── Search terms ───────────────────────────────────────────────────────────
    search_queries: List[str] = field(
        default_factory=lambda: [
            "Ghana National Chamber of Commerce",
            "GNCC Ghana",
            "Ghana Chamber of Commerce",
            "Ghana business trade",
            "Ghana economy commerce",
            "Ghana investment trade",
        ]
    )
    twitter_queries: List[str] = field(
        default_factory=lambda: [
            "#GhanaChamber",
            "#GNCC",
            "#GhanaCommerce",
            "#GhanaBusiness",
            "#GhanaEconomy",
            "Ghana Chamber of Commerce",
        ]
    )

    # ── Report settings ────────────────────────────────────────────────────────
    # "biweekly" = every 14 days  |  "monthly" = every 30 days
    report_frequency: str = field(
        default_factory=lambda: os.getenv("REPORT_FREQUENCY", "biweekly")
    )
    output_dir: str = field(
        default_factory=lambda: os.getenv("OUTPUT_DIR", "reports")
    )
    organization_name: str = "Ghana National Chamber of Commerce"

    # ── News gathering ─────────────────────────────────────────────────────────
    news_language: str = "en"
    news_max_results: int = 100          # per query, NewsAPI free tier caps at 100
    news_sources_priority: List[str] = field(
        default_factory=lambda: [
            "graphic.com.gh",
            "myjoyonline.com",
            "citinewsroom.com",
            "ghanaweb.com",
            "businessghana.com",
            "thebftonline.com",
        ]
    )

    # ── Social media ───────────────────────────────────────────────────────────
    twitter_max_results: int = 100       # per query, Twitter API v2 basic

    # ── Sentiment thresholds (VADER compound score) ───────────────────────────
    positive_threshold: float = 0.05
    negative_threshold: float = -0.05
