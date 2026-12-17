# Algorithmic Trading Bot & Dashboard

An automated Python trading bot and interactive Streamlit dashboard that connects to the Robinhood API, runs custom news sentiment pipelines, generates ~25 disciplined trade proposals per week based on technical + sentiment indicators, and visualizes 10+ years of historical market performance.

## Features
- **10+ Year Historical Market Data (`yfinance`)**: Automated OHLCV retrieval with SMA (20/50/200), EMA (12/26), MACD, RSI-14, Bollinger Bands, ATR, Sharpe ratio, and max drawdown calculations.
- **Custom News & Financial Sentiment Pipeline**: Aggregates RSS/Yahoo Finance headlines and scores them using VADER sentiment enhanced with financial domain keywords.
- **Strict Indicator Trade Proposal Engine**: Evaluates the configured watchlist daily and outputs structured BUY / SELL / HOLD trade proposals with entry price, stop-loss, take-profit, and indicator rationale.
- **Robinhood API Integration (`robin_stocks`)**: Supports safe **paper-trading (`PAPER_TRADE=true`)** by default, with live order routing available when explicitly enabled.
- **Interactive Streamlit Dashboard**: Tracks portfolio metrics, cumulative returns, interactive candlestick & indicator charts, sentiment gauges, and weekly trade proposals.

## Project Structure
```
algorithmic-trading-bot/
├── bot.py                 # Daily CLI runner for scanning, proposals & execution
├── dashboard.py           # Streamlit + Plotly analytics dashboard
├── config.py              # Watchlist, indicator thresholds & risk parameters
├── src/
│   ├── market_data.py     # 10+ year yfinance loader & technical indicators
│   ├── news_pipeline.py   # News headline fetcher & financial sentiment analyzer
│   ├── strategy.py        # Multi-indicator signal & proposal generator
│   └── broker.py          # Robinhood API wrapper (paper/live mode)
├── requirements.txt
└── .env.example
```

## Quick Start
```bash
pip install -r requirements.txt
cp .env.example .env

# Run daily signal scan & generate trade proposals (safe paper mode)
python bot.py --dry-run

# Launch the interactive dashboard
streamlit run dashboard.py
```

## Daily market scan
A GitHub Action (`.github/workflows/daily-scan.yml`) runs the strategy every weekday after the market closes and saves the signals to [DAILY_SCAN.md](DAILY_SCAN.md). It always runs in **paper mode**: no broker login and no real orders.

## Notes
- Paper trading (`PAPER_TRADE=true`) is the default. Live orders only happen with `--live` and your own Robinhood login in `.env`.
- This is a personal project, not financial advice.

## Tests
Run `pytest` (they also run on GitHub Actions on every push).

## License
MIT © Abdulmoiz Arfan
