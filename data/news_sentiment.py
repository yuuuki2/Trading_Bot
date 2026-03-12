"""
Simple news sentiment provider.
Supports NewsAPI and local fallback CSV data.
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Dict, List

import pandas as pd
import requests


class NewsSentiment:
    POSITIVE = {"beat", "growth", "profit", "upgrade", "strong", "record", "bullish", "surge"}
    NEGATIVE = {"miss", "loss", "downgrade", "weak", "lawsuit", "bearish", "drop", "crash"}

    def __init__(self):
        self.news_api_key = os.getenv("NEWS_API_KEY", "").strip()
        self.local_news_csv = os.getenv("LOCAL_NEWS_CSV", "").strip()

    def get_sentiment(self, symbols: List[str]) -> Dict[str, Dict]:
        sentiments: Dict[str, Dict] = {}
        for symbol in symbols:
            articles = self._fetch_articles(symbol)
            score = self._score_articles(articles)
            sentiments[symbol] = {
                "score": score,
                "label": self._label(score),
                "article_count": len(articles),
                "as_of": datetime.now().isoformat(timespec="seconds"),
            }
        return sentiments

    def _fetch_articles(self, symbol: str) -> List[str]:
        if self.news_api_key:
            try:
                return self._fetch_newsapi(symbol)
            except Exception:
                pass

        if self.local_news_csv and os.path.exists(self.local_news_csv):
            df = pd.read_csv(self.local_news_csv)
            if {"symbol", "title"}.issubset(df.columns):
                rows = df[df["symbol"].astype(str).str.upper() == symbol.upper()]
                return rows["title"].astype(str).tolist()[-50:]

        return []

    def _fetch_newsapi(self, symbol: str) -> List[str]:
        url = "https://newsapi.org/v2/everything"
        params = {
            "q": symbol,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": 25,
            "apiKey": self.news_api_key,
        }
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
        payload = r.json()
        articles = payload.get("articles", [])
        return [a.get("title", "") for a in articles if a.get("title")]

    def _score_articles(self, headlines: List[str]) -> float:
        if not headlines:
            return 0.0

        score = 0
        for h in headlines:
            text = h.lower()
            score += sum(1 for word in self.POSITIVE if word in text)
            score -= sum(1 for word in self.NEGATIVE if word in text)

        return max(-1.0, min(1.0, score / max(1, len(headlines))))

    def _label(self, score: float) -> str:
        if score > 0.2:
            return "positive"
        if score < -0.2:
            return "negative"
        return "neutral"
