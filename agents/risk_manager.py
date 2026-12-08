import logging
from typing import Dict, Any

logger = logging.getLogger("TradingAgents.RiskManager")

class RiskManager:
    """
    Risk Manager & Portfolio Manager Agent.
    Enforces risk budgets, calculates position size, determines stop-loss/take-profit,
    and grants final execution approval for BUY/SELL/HOLD trades.
    """

    def __init__(self, max_risk_per_trade_pct: float = 2.0, default_stop_loss_pct: float = 5.0):
        self.max_risk_pct = max_risk_per_trade_pct
        self.stop_loss_pct = default_stop_loss_pct

    def evaluate_trade(
        self,
        symbol: str,
        current_price: float,
        debate_result: Dict[str, Any],
        portfolio_balance: float = 100000.0
    ) -> Dict[str, Any]:
        agg_score = debate_result.get("aggregate_score", 0)
        consensus = debate_result.get("consensus", "MIXED_NEUTRAL")

        # Convert score to confidence rating (0.0 to 1.0)
        confidence = min(1.0, abs(agg_score) / 100.0)

        action = "HOLD"
        shares = 0
        allocated_capital = 0.0
        stop_loss_price = 0.0
        take_profit_price = 0.0

        if consensus == "BULLISH_CONVICTION" and agg_score >= 20:
            action = "BUY"
            # Risk budget: 2% of portfolio balance divided by stop loss dollar risk per share
            risk_dollars = portfolio_balance * (self.max_risk_pct / 100.0)
            stop_loss_dollar = current_price * (self.stop_loss_pct / 100.0)
            
            # Position sizing
            calculated_shares = int(risk_dollars / (stop_loss_dollar + 1e-5))
            max_affordable_shares = int((portfolio_balance * 0.10) / current_price) # Max 10% capital per single trade
            shares = max(1, min(calculated_shares, max_affordable_shares))
            
            allocated_capital = round(shares * current_price, 2)
            stop_loss_price = round(current_price * (1 - (self.stop_loss_pct / 100.0)), 2)
            take_profit_price = round(current_price * (1 + (self.stop_loss_pct * 2 / 100.0)), 2)

        elif consensus == "BEARISH_CONVICTION" and agg_score <= -20:
            action = "SELL"
            risk_dollars = portfolio_balance * (self.max_risk_pct / 100.0)
            stop_loss_dollar = current_price * (self.stop_loss_pct / 100.0)
            calculated_shares = int(risk_dollars / (stop_loss_dollar + 1e-5))
            shares = max(1, min(calculated_shares, int((portfolio_balance * 0.10) / current_price)))
            allocated_capital = round(shares * current_price, 2)
            stop_loss_price = round(current_price * (1 + (self.stop_loss_pct / 100.0)), 2)
            take_profit_price = round(current_price * (1 - (self.stop_loss_pct * 2 / 100.0)), 2)

        risk_notes = (
            f"Risk Check Passed: Action={action}, Shares={shares}, Allocated=${allocated_capital} "
            f"({round((allocated_capital/portfolio_balance)*100, 1)}% of portfolio), StopLoss=${stop_loss_price}, Target=${take_profit_price}."
            if action != "HOLD" else
            "Risk Check: Hold signal triggered. Signal strength does not cross threshold (±20)."
        )

        return {
            "symbol": symbol,
            "action": action,
            "shares": shares,
            "allocated_capital": allocated_capital,
            "current_price": current_price,
            "stop_loss_price": stop_loss_price,
            "take_profit_price": take_profit_price,
            "confidence_score": round(confidence, 2),
            "risk_notes": risk_notes
        }
