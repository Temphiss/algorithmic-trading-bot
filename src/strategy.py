"""Strict multi-indicator + sentiment trade proposal generator."""

import json
import os
from datetime import datetime, timezone
from typing import Dict, List
import pandas as pd

import config
from src.market_data import fetch_historical_data
from src.news_pipeline import analyze_ticker_sentiment


def evaluate_ticker(ticker: str, df: pd.DataFrame, sentiment: Dict) -> Dict:
    """Evaluate strict technical and sentiment rules to produce a trade proposal."""
    latest = df.iloc[-1]
    prev = df.iloc[-2]

    price = float(latest["Close"])
    rsi = float(latest["RSI_14"])
    macd = float(latest["MACD"])
    macd_sig = float(latest["MACD_Signal"])
    sma50 = float(latest["SMA_50"])
    sma200 = float(latest["SMA_200"])
    sent_score = float(sentiment.get("score", 0.0))

    bull_points = 0.0
    bear_points = 0.0
    reasons: List[str] = []

    # 1. Trend filter (Golden/Death cross alignment)
    if price > sma50 > sma200:
        bull_points += 0.25
        reasons.append("Uptrend confirmed (Price > SMA50 > SMA200)")
    elif price < sma50 < sma200:
        bear_points += 0.25
        reasons.append("Downtrend confirmed (Price < SMA50 < SMA200)")

    # 2. RSI momentum
    if rsi <= config.RSI_OVERSOLD:
        bull_points += 0.30
        reasons.append(f"RSI oversold ({rsi:.1f})")
    elif rsi >= config.RSI_OVERBOUGHT:
        bear_points += 0.30
        reasons.append(f"RSI overbought ({rsi:.1f})")

    # 3. MACD crossover / momentum
    if macd > macd_sig and float(prev["MACD"]) <= float(prev["MACD_Signal"]):
        bull_points += 0.25
        reasons.append("Fresh bullish MACD crossover")
    elif macd > macd_sig:
        bull_points += 0.15
        reasons.append("MACD above signal line")
    elif macd < macd_sig and float(prev["MACD"]) >= float(prev["MACD_Signal"]):
        bear_points += 0.25
        reasons.append("Fresh bearish MACD crossover")
    else:
        bear_points += 0.15
        reasons.append("MACD below signal line")

    # 4. News sentiment alignment
    if sent_score >= config.SENTIMENT_BULLISH:
        bull_points += 0.20
        reasons.append(f"Bullish news sentiment ({sent_score:+.2f})")
    elif sent_score <= config.SENTIMENT_BEARISH:
        bear_points += 0.20
        reasons.append(f"Bearish news sentiment ({sent_score:+.2f})")

    action = "HOLD"
    confidence = max(bull_points, bear_points)
    if bull_points >= config.MIN_CONFIDENCE_SCORE and bull_points > bear_points:
        action = "BUY"
        stop_loss = round(price * (1 - config.STOP_LOSS_PCT), 2)
        take_profit = round(price * (1 + config.TAKE_PROFIT_PCT), 2)
    elif bear_points >= config.MIN_CONFIDENCE_SCORE and bear_points > bull_points:
        action = "SELL"
        stop_loss = round(price * (1 + config.STOP_LOSS_PCT), 2)
        take_profit = round(price * (1 - config.TAKE_PROFIT_PCT), 2)
    else:
        stop_loss = None
        take_profit = None

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "ticker": ticker,
        "action": action,
        "price": round(price, 2),
        "confidence": round(confidence, 2),
        "rsi_14": round(rsi, 2),
        "macd": round(macd, 3),
        "sentiment_score": sent_score,
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "allocation_usd": config.MAX_POSITION_USD if action != "HOLD" else 0.0,
        "reasons": reasons,
    }


def generate_daily_proposals(watchlist: List[str] = None) -> List[Dict]:
    """Run indicators + sentiment across the watchlist and persist actionable proposals."""
    tickers = watchlist or config.WATCHLIST
    proposals = []
    for ticker in tickers:
        try:
            df = fetch_historical_data(ticker, period="2y")
            sentiment = analyze_ticker_sentiment(ticker)
            proposal = evaluate_ticker(ticker, df, sentiment)
            proposals.append(proposal)
        except Exception as exc:
            proposals.append({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "ticker": ticker,
                "action": "ERROR",
                "error": str(exc),
            })

    os.makedirs(config.DATA_DIR, exist_ok=True)
    history = []
    if os.path.exists(config.PROPOSALS_PATH):
        with open(config.PROPOSALS_PATH, "r", encoding="utf-8") as f:
            history = json.load(f)

    history.extend(proposals)
    with open(config.PROPOSALS_PATH, "w", encoding="utf-8") as f:
        json.dump(history[-250:], f, indent=2)

    return proposals
