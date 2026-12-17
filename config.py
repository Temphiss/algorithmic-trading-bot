import os
from dotenv import load_dotenv

load_dotenv()

# Default watchlist (~12 liquid equities/ETFs -> ~5 signals/day, ~25 proposals/week)
WATCHLIST = [
    "AAPL", "MSFT", "NVDA", "AMD", "GOOGL", "META",
    "TSM", "AVGO", "MU", "ASML", "LRCX", "GLD"
]

# Indicator thresholds
RSI_OVERSOLD = 35.0
RSI_OVERBOUGHT = 68.0
SENTIMENT_BULLISH = 0.12
SENTIMENT_BEARISH = -0.12
MIN_CONFIDENCE_SCORE = 0.55

# Risk management
PAPER_TRADE = os.getenv("PAPER_TRADE", "true").lower() == "true"
MAX_POSITION_USD = float(os.getenv("MAX_POSITION_USD", "250.0"))
STOP_LOSS_PCT = 0.04
TAKE_PROFIT_PCT = 0.08

# Storage paths
DATA_DIR = "data"
PROPOSALS_PATH = os.path.join(DATA_DIR, "trade_proposals.json")
PORTFOLIO_HISTORY_PATH = os.path.join(DATA_DIR, "portfolio_history.csv")
