#!/usr/bin/env python3
"""
Ghana National Chamber of Commerce — Media Monitor
===================================================
Entry point for the biweekly / monthly media monitoring pipeline.

Usage
-----
  python run_monitor.py                    # runs for the last biweekly period
  python run_monitor.py --frequency monthly
  python run_monitor.py --days 7           # custom look-back window
  python run_monitor.py --demo             # offline demo with synthetic data

Required environment variables
-------------------------------
  NEWSAPI_KEY            - NewsAPI.org key  (https://newsapi.org)
  TWITTER_BEARER_TOKEN   - Twitter API v2 Bearer Token
  REPORT_FREQUENCY       - "biweekly" or "monthly"  (default: biweekly)
  OUTPUT_DIR             - path for generated reports  (default: reports/)
"""

from __future__ import annotations

import argparse
import logging
import os
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# ── Ensure the project root is on PYTHONPATH when run directly ────────────────
sys.path.insert(0, str(Path(__file__).parent))

from media_monitor.config import Config
from media_monitor.gatherers import Article, NewsGatherer, TwitterGatherer
from media_monitor.sentiment import SentimentAnalyzer
from media_monitor.report import ReportGenerator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("gncc_monitor")


# ── Demo data ─────────────────────────────────────────────────────────────────

def _generate_demo_articles(period_start: datetime, period_end: datetime) -> list[Article]:
    """Synthetic articles for offline testing — no API keys required."""
    random.seed(42)
    templates = [
        ("Ghana National Chamber of Commerce hosts investment forum",
         "The GNCC convened business leaders to discuss foreign direct investment opportunities.",
         "news", "businessghana.com"),
        ("GNCC calls for reduction in corporate tax rates",
         "Chamber urges government to revise the tax structure to attract more investment.",
         "news", "thebftonline.com"),
        ("Positive outlook for Ghana's trade sector — Chamber report",
         "New data from the GNCC points to rising export figures in Q1.",
         "news", "graphic.com.gh"),
        ("Concerns raised over port congestion affecting businesses",
         "GNCC members report delays at Tema Port impacting supply chains.",
         "news", "myjoyonline.com"),
        ("Chamber of Commerce celebrates 60 years of promoting trade in Ghana",
         "The GNCC marked six decades of championing commerce with a gala dinner.",
         "news", "citinewsroom.com"),
        ("#GhanaChamber Excited about the new SME support fund! Great news for local businesses.",
         "#GhanaChamber Excited about the new SME support fund! Great news for local businesses.",
         "twitter", "Twitter/X"),
        ("@GNCC_Ghana The Chamber must do more to support women entrepreneurs. #GhanaBusiness",
         "@GNCC_Ghana The Chamber must do more to support women entrepreneurs. #GhanaBusiness",
         "twitter", "Twitter/X"),
        ("Ghana economy looking strong — kudos to GNCC for their advocacy work! #GhanaEconomy",
         "Ghana economy looking strong — kudos to GNCC for their advocacy work! #GhanaEconomy",
         "twitter", "Twitter/X"),
        ("Disappointed by lack of action on import duties. #GNCC must speak up louder.",
         "Disappointed by lack of action on import duties. #GNCC must speak up louder.",
         "twitter", "Twitter/X"),
        ("Attending the GNCC trade expo today — amazing turnout! #GhanaBusiness",
         "Attending the GNCC trade expo today — amazing turnout! #GhanaBusiness",
         "twitter", "Twitter/X"),
    ]

    articles = []
    span_days = max((period_end - period_start).days, 1)
    for i, (title, desc, channel, source) in enumerate(templates * 4):
        days_offset  = random.randint(0, span_days - 1)
        hours_offset = random.randint(0, 23)
        pub_dt = period_start + timedelta(days=days_offset, hours=hours_offset)
        articles.append(
            Article(
                source      = source,
                title       = title,
                description = desc,
                content     = desc,
                url         = f"https://example.com/article/{i+1}",
                published_at= pub_dt,
                author      = f"@demo_user_{i}" if channel == "twitter" else None,
                channel     = channel,
            )
        )
    return articles


# ── Main pipeline ─────────────────────────────────────────────────────────────

def run(args: argparse.Namespace) -> None:
    config = Config()

    # Override config from CLI args
    if args.frequency:
        config.report_frequency = args.frequency
    if args.output_dir:
        config.output_dir = args.output_dir

    # Determine look-back window
    look_back_days = args.days or (14 if config.report_frequency == "biweekly" else 30)
    period_end   = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    period_start = period_end - timedelta(days=look_back_days)

    logger.info("=== GNCC Media Monitor ===")
    logger.info("Frequency : %s", config.report_frequency)
    logger.info("Period    : %s → %s", period_start.date(), period_end.date())
    logger.info("Output dir: %s", config.output_dir)

    # ── 1. Gather ──────────────────────────────────────────────────────────────
    articles: list[Article] = []

    if args.demo:
        logger.info("Demo mode — using synthetic data (no API calls)")
        articles = _generate_demo_articles(period_start, period_end)
    else:
        if not config.newsapi_key:
            logger.error("NEWSAPI_KEY is not set. Use --demo for offline testing.")
            sys.exit(1)

        news_gatherer = NewsGatherer(
            api_key    = config.newsapi_key,
            language   = config.news_language,
            max_results= config.news_max_results,
        )
        articles.extend(
            news_gatherer.fetch(config.search_queries, period_start, period_end)
        )

        if config.twitter_bearer_token:
            twitter_gatherer = TwitterGatherer(
                bearer_token= config.twitter_bearer_token,
                max_results = config.twitter_max_results,
            )
            articles.extend(
                twitter_gatherer.fetch(config.twitter_queries, period_start, period_end)
            )
        else:
            logger.warning(
                "TWITTER_BEARER_TOKEN not set — skipping social-media collection."
            )

    if not articles:
        logger.warning("No articles collected. Report will be empty.")

    # ── 2. Analyse sentiment ───────────────────────────────────────────────────
    analyzer = SentimentAnalyzer(config)
    articles = analyzer.analyze(articles)

    # ── 3. Generate report ─────────────────────────────────────────────────────
    generator = ReportGenerator(config)
    html_path, csv_path = generator.generate(articles, period_start, period_end)

    logger.info("Done!")
    logger.info("  HTML → %s", html_path.resolve())
    logger.info("  CSV  → %s", csv_path.resolve())
    print(f"\nReport saved:\n  HTML: {html_path.resolve()}\n  CSV:  {csv_path.resolve()}")


# ── CLI ────────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(
        description="GNCC Media Monitor — gather, analyse, and report on media mentions."
    )
    parser.add_argument(
        "--frequency", choices=["biweekly", "monthly"],
        help="Reporting frequency (overrides REPORT_FREQUENCY env var).",
    )
    parser.add_argument(
        "--days", type=int,
        help="Number of look-back days (overrides --frequency default).",
    )
    parser.add_argument(
        "--output-dir", dest="output_dir",
        help="Directory to save reports (overrides OUTPUT_DIR env var).",
    )
    parser.add_argument(
        "--demo", action="store_true",
        help="Run with synthetic data — no API keys required.",
    )
    args = parser.parse_args()
    run(args)


if __name__ == "__main__":
    main()
