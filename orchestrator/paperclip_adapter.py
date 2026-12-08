import os
import json
import time
import logging
from datetime import datetime
from typing import List, Dict, Any
from agents.trading_engine import TradingEngine

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("PaperclipAdapter")

class PaperclipAdapter:
    """
    Layer 3 Orchestrator.
    Controls execution under Paperclip governance rules:
    - Enforces budget spending limits ($ cost per run).
    - Maintains audit logs and history files.
    - Handles paper trading execution reporting.
    """

    def __init__(self, manifest_path: str = None):
        if manifest_path is None:
            manifest_path = os.path.join(os.path.dirname(__file__), "paperclip_manifest.json")

        self.manifest_path = manifest_path
        self.manifest = self._load_manifest()
        self.log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
        os.makedirs(self.log_dir, exist_ok=True)
        self.audit_file = os.path.join(self.log_dir, "audit_history.json")

    def _load_manifest(self) -> Dict[str, Any]:
        try:
            with open(self.manifest_path, "r") as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load manifest ({e}). Using default Paperclip parameters.")
            return {
                "governance": {"max_cost_per_run_usd": 0.50, "max_daily_budget_usd": 5.00},
                "default_watchlist": ["AAPL", "NVDA", "TSLA"],
                "trading_params": {"portfolio_balance": 100000.0}
            }

    def execute_scheduled_session(self, watchlist: List[str] = None) -> Dict[str, Any]:
        """Runs an audited, budget-capped trading session across specified stock tickers."""
        watchlist = watchlist or self.manifest.get("default_watchlist", ["AAPL", "NVDA", "TSLA"])
        max_cost = float(os.getenv("PAPERCLIP_MAX_COST_PER_RUN_USD", self.manifest["governance"].get("max_cost_per_run_usd", 0.50)))
        
        start_time = time.time()
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        logger.info(f"=== Paperclip Executing Managed Session '{session_id}' ===")
        logger.info(f"Target Watchlist: {watchlist} | Budget Limit: ${max_cost:.2f}")

        # Simulated per-run API cost calculation ($0.005 per ticker evaluation)
        estimated_cost = len(watchlist) * 0.005
        if estimated_cost > max_cost:
            logger.error(f"Budget Exceeded! Estimated cost (${estimated_cost:.3f}) exceeds cap (${max_cost:.2f}). Aborting session.")
            return {"session_id": session_id, "status": "ABORTED_BUDGET_EXCEEDED", "cost_usd": 0.0}

        # Initialize Layer 2 Engine
        balance = self.manifest.get("trading_params", {}).get("portfolio_balance", 100000.0)
        engine = TradingEngine(portfolio_balance=balance)
        
        results = engine.run_watchlist(watchlist)
        elapsed_sec = round(time.time() - start_time, 2)

        session_summary = {
            "session_id": session_id,
            "timestamp": datetime.now().isoformat(),
            "elapsed_seconds": elapsed_sec,
            "watchlist": watchlist,
            "total_evaluated": len(results),
            "trades_generated": [r for r in results if r.get("action") in ["BUY", "SELL"]],
            "all_results": results,
            "paperclip_governance": {
                "max_cost_budget": max_cost,
                "estimated_actual_cost": estimated_cost,
                "budget_status": "WITHIN_LIMITS"
            }
        }

        self._save_audit_log(session_summary)
        return session_summary

    def _save_audit_log(self, session_summary: Dict[str, Any]):
        """Appends session report to audit_history.json."""
        history = []
        if os.path.exists(self.audit_file):
            try:
                with open(self.audit_file, "r") as f:
                    history = json.load(f)
            except Exception:
                history = []

        history.append(session_summary)
        with open(self.audit_file, "w") as f:
            json.dump(history, f, indent=2)
        logger.info(f"Audit log saved to: {self.audit_file}")

if __name__ == "__main__":
    adapter = PaperclipAdapter()
    res = adapter.execute_scheduled_session(["AAPL", "NVDA"])
    print("\nPaperclip Session Summary:")
    print(json.dumps(res, indent=2))
