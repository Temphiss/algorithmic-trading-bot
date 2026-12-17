"""CLI entry point for daily algorithmic scans and Robinhood execution."""

import argparse
from src.strategy import generate_daily_proposals
from src.broker import RobinhoodBroker


def main():
    parser = argparse.ArgumentParser(description="Run daily algorithmic trading scan.")
    parser.add_argument("--live", action="store_true", help="Enable live Robinhood order routing (default: paper mode).")
    parser.add_argument("--tickers", nargs="+", help="Optional custom list of tickers to scan.")
    args = parser.parse_args()

    paper_mode = not args.live
    broker = RobinhoodBroker(paper_trade=paper_mode)
    broker.login()

    print(f"Running daily indicator + sentiment scan ({'PAPER' if paper_mode else 'LIVE'} mode)...")
    proposals = generate_daily_proposals(watchlist=args.tickers)

    actionable = [p for p in proposals if p.get("action") in ("BUY", "SELL")]
    print(f"Evaluated {len(proposals)} symbols | Actionable trade proposals: {len(actionable)}")

    for prop in actionable:
        result = broker.execute_proposal(prop)
        print(
            f"  [{prop['action']}] {prop['ticker']} @ ${prop['price']:.2f} "
            f"(Conf: {prop['confidence']:.0%}, RSI: {prop['rsi_14']}, Sent: {prop['sentiment_score']:+.2f}) "
            f"-> {result['status']}"
        )


if __name__ == "__main__":
    main()
