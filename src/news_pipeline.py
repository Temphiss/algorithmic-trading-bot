"""Custom financial news ingestion and sentiment scoring pipeline."""

from typing import Dict, List
from urllib.parse import quote
import feedparser
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

FINANCE_LEXICON = {
    "beat": 2.0,
    "beats": 2.0,
    "upgrade": 2.2,
    "upgraded": 2.2,
    "outperform": 2.0,
    "bullish": 2.4,
    "surge": 2.1,
    "record": 1.6,
    "guidance": 0.8,
    "miss": -2.2,
    "misses": -2.2,
    "downgrade": -2.4,
    "downgraded": -2.4,
    "underperform": -2.0,
    "bearish": -2.4,
    "plunge": -2.5,
    "lawsuit": -2.0,
    "layoffs": -1.6,
    "investigation": -1.8,
}


def _build_analyzer() -> SentimentIntensityAnalyzer:
    analyzer = SentimentIntensityAnalyzer()
    analyzer.lexicon.update(FINANCE_LEXICON)
    return analyzer


def fetch_ticker_news(ticker: str, max_items: int = 10) -> List[Dict[str, str]]:
    """Fetch recent headlines for a ticker from Yahoo Finance RSS."""
    url = f"https://feeds.finance.yahoo.com/rss/2.0/headline?s={quote(ticker)}&region=US&lang=en-US"
    feed = feedparser.parse(url)
    articles = []
    for entry in feed.entries[:max_items]:
        articles.append({
            "title": entry.get("title", "").strip(),
            "published": entry.get("published", ""),
            "link": entry.get("link", ""),
        })
    return articles


def analyze_ticker_sentiment(ticker: str, max_items: int = 10) -> Dict:
    """Compute aggregated financial sentiment score in [-1.0, 1.0] for a ticker."""
    analyzer = _build_analyzer()
    articles = fetch_ticker_news(ticker, max_items=max_items)
    if not articles:
        return {"ticker": ticker, "score": 0.0, "label": "NEUTRAL", "article_count": 0, "headlines": []}

    scored = []
    for art in articles:
        compound = analyzer.polarity_scores(art["title"])["compound"]
        scored.append({**art, "sentiment": round(compound, 3)})

    avg_score = sum(a["sentiment"] for a in scored) / len(scored)
    label = "BULLISH" if avg_score >= 0.12 else ("BEARISH" if avg_score <= -0.12 else "NEUTRAL")
    return {
        "ticker": ticker,
        "score": round(avg_score, 3),
        "label": label,
        "article_count": len(scored),
        "headlines": scored[:5],
    }
