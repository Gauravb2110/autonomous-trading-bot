import sys
import os
import json
import argparse

# Add local path to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.trading_engine import TradingEngine
from orchestrator.paperclip_adapter import PaperclipAdapter

def main():
    parser = argparse.ArgumentParser(
        description="🤖 Autonomous Multi-Agent Trading Bot (OpenBB + TradingAgents + Paperclip)",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Command 1: Single Ticker Analysis
    analyze_parser = subparsers.add_parser("analyze", help="Analyze a single ticker symbol")
    analyze_parser.add_argument("--symbol", "-s", type=str, required=True, help="Stock ticker symbol (e.g., AAPL, NVDA, TSLA)")

    # Command 2: Watchlist Batch Scan
    watchlist_parser = subparsers.add_parser("watchlist", help="Run multi-agent analysis on a list of tickers")
    watchlist_parser.add_argument("--tickers", "-t", type=str, default="AAPL,NVDA,TSLA", help="Comma-separated stock symbols")

    # Command 3: Paperclip Managed Execution
    paperclip_parser = subparsers.add_parser("paperclip-run", help="Run governed session under Paperclip budget caps")
    paperclip_parser.add_argument("--tickers", "-t", type=str, help="Optional custom comma-separated stock symbols")

    # Command 4: View Audit History Logs
    logs_parser = subparsers.add_parser("logs", help="Display recent audit trail history")

    # Command 5: Launch Web Dashboard
    dashboard_parser = subparsers.add_parser("dashboard", help="Launch interactive web browser dashboard UI")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    print("\n" + "="*70)
    print(" [>] AUTONOMOUS MULTI-AGENT TRADING BOT")
    print(" Layer 1: OpenBB Data Engine | Layer 2: TradingAgents LLM | Layer 3: Paperclip Manager")
    print("="*70 + "\n")

    if args.command == "analyze":
        engine = TradingEngine()
        symbol = args.symbol.upper()
        report = engine.analyze_ticker(symbol)
        print("\n--- FINAL AGENT DECISION REPORT ---")
        print(json.dumps(report, indent=2))

    elif args.command == "watchlist":
        symbols = [s.strip().upper() for s in args.tickers.split(",") if s.strip()]
        engine = TradingEngine()
        reports = engine.run_watchlist(symbols)
        print(f"\n--- WATCHLIST SUMMARY ({len(reports)} tickers analyzed) ---")
        for r in reports:
            action = r.get("action", "HOLD")
            price = r.get("current_price", 0.0)
            shares = r.get("shares", 0)
            print(f"[{r.get('symbol')}] Action: {action:<5} | Price: ${price:<7} | Shares: {shares:<4} | Confidence: {r.get('confidence_score', 0):.2f}")

    elif args.command == "paperclip-run":
        adapter = PaperclipAdapter()
        symbols = [s.strip().upper() for s in args.tickers.split(",")] if args.tickers else None
        session = adapter.execute_scheduled_session(symbols)
        print("\n--- PAPERCLIP MANAGED SESSION SUMMARY ---")
        print(json.dumps(session, indent=2))

    elif args.command == "logs":
        audit_file = os.path.join(os.path.dirname(__file__), "logs", "audit_history.json")
        if not os.path.exists(audit_file):
            print("No audit logs found yet. Run a session first using 'python main.py paperclip-run'.")
        else:
            with open(audit_file, "r") as f:
                history = json.load(f)
            print(f"Found {len(history)} recorded session(s) in audit log:\n")
            print(json.dumps(history[-3:], indent=2)) # Display last 3 sessions

    elif args.command == "dashboard":
        from dashboard import start_dashboard
        start_dashboard(open_browser=True)

if __name__ == "__main__":
    main()
