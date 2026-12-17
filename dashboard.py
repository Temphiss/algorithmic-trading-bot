"""Streamlit dashboard for 10+ year market charting, sentiment, and trade proposals."""

import json
import os
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

import config
from src.market_data import fetch_historical_data, compute_performance_metrics
from src.news_pipeline import analyze_ticker_sentiment
from src.strategy import generate_daily_proposals

st.set_page_config(page_title="Algorithmic Trading Dashboard", layout="wide")
st.title("Algorithmic Trading Bot & Market Analytics Dashboard")

with st.sidebar:
    st.header("Controls")
    selected_ticker = st.selectbox("Select Ticker", config.WATCHLIST, index=0)
    period = st.selectbox("History Horizon", ["10y", "15y", "max", "5y", "1y"], index=0)
    if st.button("Run Live Signal Scan", type="primary"):
        with st.spinner("Scanning watchlist & financial news..."):
            generate_daily_proposals()
        st.success("Daily proposals updated.")

# Load 10+ year market data
@st.cache_data(ttl=1800)
def load_market(ticker: str, horizon: str):
    return fetch_historical_data(ticker, period=horizon)

df = load_market(selected_ticker, period)
metrics = compute_performance_metrics(df)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Last Close", f"${df['Close'].iloc[-1]:.2f}", f"{df['Daily_Return'].iloc[-1]*100:+.2f}%")
c2.metric("Total Return", f"{metrics['total_return']:+.1f}%")
c3.metric("CAGR", f"{metrics['cagr']:+.1f}%")
c4.metric("Sharpe Ratio", f"{metrics['sharpe']:.2f}")
c5.metric("Max Drawdown", f"{metrics['max_drawdown']:.1f}%")

# Interactive Price + Indicators + RSI chart
fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.72, 0.28], vertical_spacing=0.06)
fig.add_trace(go.Candlestick(
    x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"], name="Price"
), row=1, col=1)
fig.add_trace(go.Scatter(x=df.index, y=df["SMA_50"], name="SMA 50", line=dict(width=1.4)), row=1, col=1)
fig.add_trace(go.Scatter(x=df.index, y=df["SMA_200"], name="SMA 200", line=dict(width=1.6)), row=1, col=1)
fig.add_trace(go.Scatter(x=df.index, y=df["RSI_14"], name="RSI 14", line=dict(color="orange")), row=2, col=1)
fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)
fig.update_layout(height=600, xaxis_rangeslider_visible=False, title=f"{selected_ticker} ({period.upper()} Market History)")
st.plotly_chart(fig, use_container_width=True)

# News Sentiment + Proposals
col_left, col_right = st.columns([1, 1.3])
with col_left:
    st.subheader(f"{selected_ticker} News Sentiment")
    sentiment = analyze_ticker_sentiment(selected_ticker)
    st.metric("Composite Sentiment", f"{sentiment['score']:+.3f}", sentiment["label"])
    for item in sentiment["headlines"]:
        st.markdown(f"- **[{item['sentiment']:+.2f}]** [{item['title']}]({item['link']})")

with col_right:
    st.subheader("Recent Trade Proposals")
    if os.path.exists(config.PROPOSALS_PATH):
        with open(config.PROPOSALS_PATH, "r", encoding="utf-8") as f:
            prop_df = pd.DataFrame(json.load(f))
        if not prop_df.empty:
            cols = [c for c in ["timestamp", "ticker", "action", "price", "confidence", "rsi_14", "sentiment_score"] if c in prop_df.columns]
            st.dataframe(prop_df[cols].tail(25).iloc[::-1], use_container_width=True)
    else:
        st.info("Click 'Run Live Signal Scan' in the sidebar to generate trade proposals.")
