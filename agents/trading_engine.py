import os
import json
import logging
from typing import Dict, Any, List
from data.openbb_service import OpenBBDataService
from .analysts import TechnicalAnalyst, FundamentalAnalyst, SentimentAnalyst
from .debate import BullBearDebateRoom
from .risk_manager import RiskManager
from broker.alpaca_broker import AlpacaBroker

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("TradingEngine")

class TradingEngine:
    """
    Layer 2 Intelligence Engine & Automated Broker Integration.
    Coordinates the multi-agent trading team to process OpenBB market data,
    output structured trading decisions, and execute trades via Alpaca Broker.
    """

    def __init__(self, portfolio_balance: float = 100000.0):
        self.data_service = OpenBBDataService()
        self.tech_analyst = TechnicalAnalyst()
        self.fund_analyst = FundamentalAnalyst()
        self.sent_analyst = SentimentAnalyst()
        self.debate_room = BullBearDebateRoom()
        self.risk_manager = RiskManager()
        self.broker = AlpacaBroker()
        self.portfolio_balance = portfolio_balance

    def analyze_ticker(self, symbol: str) -> Dict[str, Any]:
        """Runs the full multi-agent debate and risk analysis for a single ticker."""
        logger.info(f"--- Launching Trading Engine Session for: {symbol} ---")

        # 1. Fetch Market Data (Layer 1)
        data_bundle = self.data_service.get_stock_bundle(symbol)

        # 2. Individual Agent Analysis
        tech_res = self.tech_analyst.analyze(data_bundle)
        fund_res = self.fund_analyst.analyze(data_bundle)
        sent_res = self.sent_analyst.analyze(data_bundle)

        # 3. Bull vs. Bear Debate
        debate_res = self.debate_room.debate(tech_res, fund_res, sent_res)

        # 4. Risk Manager Evaluation & Final Sizing
        trade_decision = self.risk_manager.evaluate_trade(
            symbol=symbol,
            current_price=data_bundle["current_price"],
            debate_result=debate_res,
            portfolio_balance=self.portfolio_balance
        )

        # 5. Automated Order Execution via Broker
        broker_res = self.broker.execute_decision(trade_decision)

        # 6. Assemble Full Audit Report
        full_report = {
            "symbol": symbol,
            "timestamp": data_bundle.get("timestamp"),
            "current_price": data_bundle["current_price"],
            "action": trade_decision["action"],
            "shares": trade_decision["shares"],
            "allocated_capital": trade_decision["allocated_capital"],
            "confidence_score": trade_decision["confidence_score"],
            "stop_loss_price": trade_decision["stop_loss_price"],
            "take_profit_price": trade_decision["take_profit_price"],
            "broker_execution": broker_res,
            "rationale": {
                "technical_summary": tech_res["summary"],
                "fundamental_summary": fund_res["summary"],
                "sentiment_summary": sent_res["summary"],
                "debate_synthesis": debate_res["synthesis_summary"],
                "risk_manager_notes": trade_decision["risk_notes"]
            },
            "debate_details": {
                "bull_case": debate_res["bull_arguments"],
                "bear_case": debate_res["bear_arguments"],
                "aggregate_score": debate_res["aggregate_score"]
            },
            "market_data_summary": {
                "rsi_14": data_bundle["technicals"]["rsi_14"],
                "sma_50": data_bundle["technicals"]["sma_50"],
                "pe_ratio": data_bundle["fundamentals"].get("pe_ratio"),
                "data_source": data_bundle["data_source"]
            }
        }

        logger.info(f"Session Complete for {symbol}: Action={full_report['action']} | Confidence={full_report['confidence_score']}")
        return full_report

    def run_watchlist(self, symbols: List[str]) -> List[Dict[str, Any]]:
        """Runs the trading session sequentially over a list of ticker symbols."""
        results = []
        for sym in symbols:
            try:
                report = self.analyze_ticker(sym)
                results.append(report)
            except Exception as e:
                logger.error(f"Error processing ticker '{sym}': {e}")
                results.append({
                    "symbol": sym,
                    "error": str(e),
                    "action": "ERROR"
                })
        return results

if __name__ == "__main__":
    engine = TradingEngine()
    print(json.dumps(engine.analyze_ticker("AAPL"), indent=2))
