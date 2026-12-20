# Autonomous Multi-Agent Trading Bot

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Multi-Agent](https://img.shields.io/badge/Architecture-Multi--Agent%20Debate-A78BFA)
![Alpaca](https://img.shields.io/badge/Broker-Alpaca%20API-F59E0B)
![Flask](https://img.shields.io/badge/Dashboard-Web%20Console-0D9488)

Governed multi-agent market analysis and paper/live execution engine combining **OpenBB market data ingestion**, **Technical / Fundamental / Sentiment debate agents**, **strict stop-loss / take-profit risk sizing**, **Paperclip schedule & budget governance**, and an interactive **web console**.

---

## System Architecture

![Autonomous Multi-Agent Trading Bot Architecture](docs/architecture.png)

## Modules
- `data/openbb_service.py` — quotes, historical bars, and technical indicator feeds
- `agents/analysts.py` — specialized analyst agents (technical, fundamental, sentiment)
- `agents/debate.py` — structured Bull vs. Bear adversarial debate loop
- `agents/risk_manager.py` — position sizing, SL/TP validation, and exposure limits
- `agents/trading_engine.py` — end-to-end decision orchestrator
- `broker/alpaca_broker.py` — Alpaca API execution wrapper
- `orchestrator/paperclip_adapter.py` & `paperclip_manifest.json` — governance & scheduling
- `dashboard.py` & `main.py` — CLI and interactive web console

## Quickstart
```bash
cp .env.example .env   # add your own API keys locally
pip install -r requirements.txt
python main.py analyze --symbol NVDA
python main.py watchlist --tickers AAPL,NVDA,TSLA
python main.py dashboard
```

> *Disclaimer: Educational/research automation architecture only — NOT financial advice.*
