"""
News and social-media gathering for the GNCC Media Monitor.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import List, Optional

import requests

logger = logging.getLogger(__name__)


@dataclass
class Article:
    source: str
    title: str
    description: str
    content: str
    url: str
    published_at: datetime
    channel: str = "news"          # "news" | "twitter"
    author: Optional[str] = None
    sentiment_score: float = 0.0   # filled in by SentimentAnalyzer
    sentiment_label: str = "neutral"


# ── NewsAPI gatherer ──────────────────────────────────────────────────────────

class NewsGatherer:
    BASE_URL = "https://newsapi.org/v2/everything"

    def __init__(self, api_key: str, language: str = "en", max_results: int = 100):
        if not api_key:
            raise ValueError(
                "NEWSAPI_KEY is not set. Export it as an environment variable."
            )
        self.api_key = api_key
        self.language = language
        self.max_results = max_results

    def fetch(self, queries: List[str], from_date: datetime, to_date: datetime) -> List[Article]:
        articles: List[Article] = []
        seen_urls: set = set()

        for query in queries:
            logger.info("NewsAPI query: %r", query)
            try:
                resp = requests.get(
                    self.BASE_URL,
                    params={
                        "q": query,
                        "language": self.language,
                        "from": from_date.strftime("%Y-%m-%dT%H:%M:%S"),
                        "to": to_date.strftime("%Y-%m-%dT%H:%M:%S"),
                        "pageSize": min(self.max_results, 100),
                        "sortBy": "publishedAt",
                        "apiKey": self.api_key,
                    },
                    timeout=15,
                )
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                logger.warning("NewsAPI request failed for %r: %s", query, exc)
                time.sleep(2)
                continue

            for raw in data.get("articles", []):
                url = raw.get("url", "")
                if url in seen_urls or not url:
                    continue
                seen_urls.add(url)

                pub_str = raw.get("publishedAt", "")
                try:
                    pub_dt = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
                except (ValueError, AttributeError):
                    pub_dt = datetime.now(timezone.utc)

                articles.append(
                    Article(
                        source=raw.get("source", {}).get("name", "Unknown"),
                        title=raw.get("title") or "",
                        description=raw.get("description") or "",
                        content=raw.get("content") or "",
                        url=url,
                        published_at=pub_dt,
                        author=raw.get("author"),
                        channel="news",
                    )
                )

            # respect NewsAPI rate-limit (free tier: 1 req/s)
            time.sleep(1.1)

        logger.info("NewsAPI: collected %d articles", len(articles))
        return articles


# ── Twitter / X gatherer (API v2) ─────────────────────────────────────────────

class TwitterGatherer:
    SEARCH_URL = "https://api.twitter.com/2/tweets/search/recent"

    def __init__(self, bearer_token: str, max_results: int = 100):
        if not bearer_token:
            raise ValueError(
                "TWITTER_BEARER_TOKEN is not set. Export it as an environment variable."
            )
        self.headers = {"Authorization": f"Bearer {bearer_token}"}
        self.max_results = min(max(max_results, 10), 100)  # API enforces 10-100

    def fetch(self, queries: List[str], from_date: datetime, to_date: datetime) -> List[Article]:
        articles: List[Article] = []
        seen_ids: set = set()

        for query in queries:
            safe_query = f"{query} -is:retweet lang:en"
            logger.info("Twitter query: %r", safe_query)
            try:
                resp = requests.get(
                    self.SEARCH_URL,
                    headers=self.headers,
                    params={
                        "query": safe_query,
                        "max_results": self.max_results,
                        "start_time": from_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "end_time": to_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "tweet.fields": "created_at,author_id,text",
                        "expansions": "author_id",
                        "user.fields": "name,username",
                    },
                    timeout=15,
                )
                resp.raise_for_status()
                data = resp.json()
            except requests.RequestException as exc:
                logger.warning("Twitter request failed for %r: %s", query, exc)
                time.sleep(2)
                continue

            # Build author_id -> username map from includes
            user_map = {
                u["id"]: u.get("username", "unknown")
                for u in data.get("includes", {}).get("users", [])
            }

            for tweet in data.get("data", []):
                tid = tweet.get("id", "")
                if tid in seen_ids or not tid:
                    continue
                seen_ids.add(tid)

                pub_str = tweet.get("created_at", "")
                try:
                    pub_dt = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
                except (ValueError, AttributeError):
                    pub_dt = datetime.now(timezone.utc)

                author_id = tweet.get("author_id", "")
                username = user_map.get(author_id, "unknown")
                text = tweet.get("text", "")

                articles.append(
                    Article(
                        source="Twitter/X",
                        title=text[:80] + ("…" if len(text) > 80 else ""),
                        description=text,
                        content=text,
                        url=f"https://twitter.com/i/web/status/{tid}",
                        published_at=pub_dt,
                        author=f"@{username}",
                        channel="twitter",
                    )
                )

            time.sleep(1.5)   # Twitter free tier is stricter

        logger.info("Twitter: collected %d tweets", len(articles))
        return articles
