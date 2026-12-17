"""Robinhood API broker wrapper with default paper-trading safety guard."""

import os
from typing import Dict, List
import config

try:
    import robin_stocks.robinhood as rh
except ImportError:
    rh = None


class RobinhoodBroker:
    def __init__(self, paper_trade: bool = None):
        self.paper_trade = config.PAPER_TRADE if paper_trade is None else paper_trade
        self.authenticated = False

    def login(self) -> bool:
        if self.paper_trade:
            self.authenticated = True
            return True
        if rh is None:
            raise RuntimeError("robin_stocks is not installed.")
        username = os.getenv("ROBINHOOD_USERNAME")
        password = os.getenv("ROBINHOOD_PASSWORD")
        mfa_code = os.getenv("ROBINHOOD_MFA_CODE") or None
        if not username or not password:
            raise ValueError("Missing ROBINHOOD_USERNAME or ROBINHOOD_PASSWORD in .env")
        rh.login(username=username, password=password, mfa_code=mfa_code)
        self.authenticated = True
        return True

    def get_positions(self) -> List[Dict]:
        if self.paper_trade or not self.authenticated:
            return []
        holdings = rh.build_holdings()
        return [{"ticker": sym, **details} for sym, details in holdings.items()]

    def execute_proposal(self, proposal: Dict) -> Dict:
        """Execute a BUY/SELL proposal in paper mode or live Robinhood mode."""
        action = proposal.get("action")
        ticker = proposal.get("ticker")
        amount = float(proposal.get("allocation_usd", 0.0))

        if action not in ("BUY", "SELL") or amount <= 0:
            return {"status": "SKIPPED", "ticker": ticker, "action": action}

        if self.paper_trade:
            return {
                "status": "PAPER_EXECUTED",
                "ticker": ticker,
                "action": action,
                "amount_usd": amount,
                "price": proposal.get("price"),
            }

        if not self.authenticated:
            self.login()

        if action == "BUY":
            order = rh.order_buy_fractional_by_price(ticker, amount)
        else:
            order = rh.order_sell_fractional_by_price(ticker, amount)

        return {"status": "LIVE_SUBMITTED", "ticker": ticker, "action": action, "order": order}
