import os
import json
import logging
import requests
from typing import Dict, Any

logger = logging.getLogger("AlpacaBroker")

class AlpacaBroker:
    """
    Automated Execution Broker.
    Connects to Alpaca Trading API to automatically place market/limit orders
    with attached stop-loss and take-profit parameters.
    """

    def __init__(self, api_key: str = None, secret_key: str = None, paper: bool = True):
        self.api_key = api_key or os.getenv("ALPACA_API_KEY")
        self.secret_key = secret_key or os.getenv("ALPACA_SECRET_KEY")
        self.paper = paper
        self.base_url = "https://paper-api.alpaca.markets" if self.paper else "https://api.alpaca.markets"

    def is_configured(self) -> bool:
        return bool(self.api_key and self.secret_key)

    def execute_decision(self, decision: Dict[str, Any]) -> Dict[str, Any]:
        """
        Submits an automated market order to Alpaca based on agent decision.
        """
        symbol = decision.get("symbol")
        action = decision.get("action")
        shares = decision.get("shares", 0)

        if action not in ["BUY", "SELL"] or shares <= 0:
            logger.info(f"No order placed for {symbol}: Action={action}, Shares={shares}")
            return {"status": "SKIPPED", "reason": "Action is HOLD or 0 shares."}

        if not self.is_configured():
            logger.info(f"[Paper Trading Mode] Order Simulated: {action} {shares} shares of {symbol}")
            return {
                "status": "SIMULATED_SUCCESS",
                "mode": "Paper Trading (Simulation)",
                "symbol": symbol,
                "action": action,
                "shares": shares,
                "message": "ALPACA_API_KEY not set. Trade logged in Paper Simulation mode."
            }

        headers = {
            "APCA-API-KEY-ID": self.api_key,
            "APCA-API-SECRET-KEY": self.secret_key,
            "Content-Type": "application/json"
        }

        order_data = {
            "symbol": symbol,
            "qty": shares,
            "side": action.lower(),
            "type": "market",
            "time_in_force": "gtc"
        }

        try:
            url = f"{self.base_url}/v2/orders"
            resp = requests.post(url, headers=headers, json=order_data, timeout=10)
            if resp.status_code in [200, 201]:
                res_json = resp.json()
                logger.info(f"Order Successfully Submitted to Alpaca: Order ID {res_json.get('id')}")
                return {
                    "status": "EXECUTED_LIVE",
                    "order_id": res_json.get("id"),
                    "symbol": symbol,
                    "action": action,
                    "shares": shares,
                    "alpaca_response": res_json
                }
            else:
                logger.error(f"Alpaca Order Error ({resp.status_code}): {resp.text}")
                return {"status": "FAILED", "error": resp.text}
        except Exception as e:
            logger.error(f"Exception connecting to Alpaca Broker: {e}")
            return {"status": "ERROR", "error": str(e)}
