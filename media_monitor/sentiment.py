"""
Sentiment analysis using VADER (optimised for short, social-media-style text).
Falls back gracefully when the NLTK data is not yet downloaded.
"""

from __future__ import annotations

import logging
from typing import List

from media_monitor.gatherers import Article
from media_monitor.config import Config

logger = logging.getLogger(__name__)


def _load_vader():
    """Lazy-import and initialise VADER, downloading data if needed."""
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        return SentimentIntensityAnalyzer()
    except ImportError:
        # Fall back to NLTK's bundled VADER
        import nltk
        nltk.download("vader_lexicon", quiet=True)
        from nltk.sentiment.vader import SentimentIntensityAnalyzer
        return SentimentIntensityAnalyzer()


class SentimentAnalyzer:
    def __init__(self, config: Config):
        self.config = config
        self._analyzer = _load_vader()

    def _score_text(self, text: str) -> float:
        """Return the VADER compound score in [-1, +1]."""
        if not text or not text.strip():
            return 0.0
        return self._analyzer.polarity_scores(text)["compound"]

    def _label(self, score: float) -> str:
        if score >= self.config.positive_threshold:
            return "positive"
        if score <= self.config.negative_threshold:
            return "negative"
        return "neutral"

    def analyze(self, articles: List[Article]) -> List[Article]:
        """Annotate each Article in-place and return the list."""
        for article in articles:
            # Combine title + description for richer signal
            combined = f"{article.title}. {article.description}"
            score = self._score_text(combined)
            article.sentiment_score = round(score, 4)
            article.sentiment_label = self._label(score)

        positive = sum(1 for a in articles if a.sentiment_label == "positive")
        negative = sum(1 for a in articles if a.sentiment_label == "negative")
        neutral  = sum(1 for a in articles if a.sentiment_label == "neutral")
        logger.info(
            "Sentiment summary — positive: %d, neutral: %d, negative: %d",
            positive, neutral, negative,
        )
        return articles
