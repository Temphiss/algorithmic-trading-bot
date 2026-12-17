"""Historical market data ingestion (10+ years) and technical indicator engine."""

from typing import Dict
import numpy as np
import pandas as pd
import yfinance as yf


def fetch_historical_data(ticker: str, period: str = "10y", interval: str = "1d") -> pd.DataFrame:
    """Fetch OHLCV history from Yahoo Finance and compute technical indicators."""
    df = yf.download(ticker, period=period, interval=interval, auto_adjust=True, progress=False)
    if df.empty:
        raise ValueError(f"No historical market data returned for {ticker}")

    # Flatten MultiIndex columns if present (newer yfinance versions)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.dropna(subset=["Close"]).copy()
    return add_technical_indicators(df)


def add_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Compute moving averages, RSI-14, MACD, Bollinger Bands, ATR, and returns."""
    close = df["Close"]

    df["SMA_20"] = close.rolling(window=20).mean()
    df["SMA_50"] = close.rolling(window=50).mean()
    df["SMA_200"] = close.rolling(window=200).mean()

    df["EMA_12"] = close.ewm(span=12, adjust=False).mean()
    df["EMA_26"] = close.ewm(span=26, adjust=False).mean()
    df["MACD"] = df["EMA_12"] - df["EMA_26"]
    df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    df["MACD_Hist"] = df["MACD"] - df["MACD_Signal"]

    # RSI-14
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(window=14).mean()
    loss = (-delta.clip(upper=0)).rolling(window=14).mean()
    rs = gain / loss.replace(0, np.nan)
    df["RSI_14"] = 100 - (100 / (1 + rs))

    # Bollinger Bands (20, 2)
    std20 = close.rolling(window=20).std()
    df["BB_Upper"] = df["SMA_20"] + (2 * std20)
    df["BB_Lower"] = df["SMA_20"] - (2 * std20)

    # Returns & cumulative performance
    df["Daily_Return"] = close.pct_change()
    df["Cumulative_Return"] = (1 + df["Daily_Return"].fillna(0)).cumprod() - 1
    return df


def compute_performance_metrics(df: pd.DataFrame, risk_free_rate: float = 0.04) -> Dict[str, float]:
    """Calculate annualized return, volatility, Sharpe ratio, and max drawdown."""
    returns = df["Daily_Return"].dropna()
    if returns.empty:
        return {"total_return": 0.0, "cagr": 0.0, "volatility": 0.0, "sharpe": 0.0, "max_drawdown": 0.0}

    total_return = float((df["Close"].iloc[-1] / df["Close"].iloc[0]) - 1)
    years = max(len(returns) / 252.0, 1 / 252.0)
    cagr = float((1 + total_return) ** (1 / years) - 1)
    volatility = float(returns.std() * np.sqrt(252))
    sharpe = float((cagr - risk_free_rate) / volatility) if volatility > 0 else 0.0

    cum_curve = (1 + returns).cumprod()
    peak = cum_curve.cummax()
    drawdown = (cum_curve - peak) / peak
    max_drawdown = float(drawdown.min())

    return {
        "total_return": round(total_return * 100, 2),
        "cagr": round(cagr * 100, 2),
        "volatility": round(volatility * 100, 2),
        "sharpe": round(sharpe, 2),
        "max_drawdown": round(max_drawdown * 100, 2),
    }
