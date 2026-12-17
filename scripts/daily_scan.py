"""Runs the strategy in paper mode and writes today's results to DAILY_SCAN.md.

Used by the "Daily market scan" GitHub Action. No broker login and no real orders.
"""
import datetime, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.strategy import generate_daily_proposals  # noqa: E402

proposals = generate_daily_proposals()
today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
lines = [
    "# Daily market scan (paper trading)", "",
    f"Last run: **{today}**. Runs automatically every weekday after the market closes.", "",
    "These are the strategy's signals only. No real orders are placed.", "",
    "| Ticker | Signal | Price | Confidence | RSI-14 | News sentiment |",
    "|---|---|---|---|---|---|",
]
for p in sorted(proposals, key=lambda p: p.get("confidence", 0), reverse=True):
    price = p.get("price")
    lines.append(
        f"| {p.get('ticker')} | {p.get('action')} | "
        f"{'$%.2f' % price if isinstance(price, (int, float)) else '—'} | "
        f"{p.get('confidence', 0):.0%} | {p.get('rsi_14', '—')} | {p.get('sentiment_score', 0):+.2f} |"
    )
if not proposals:
    lines.append("| — | No data today | | | | |")
(ROOT / "DAILY_SCAN.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
