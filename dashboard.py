import os
import sys
import json
import logging
import webbrowser
from typing import Dict, Any, List
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

# Ensure local imports work
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.trading_engine import TradingEngine
from orchestrator.paperclip_adapter import PaperclipAdapter

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("TradingBotDashboard")

PORT = 5000

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Autonomous Trading Bot Dashboard</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #0f172a;
            --card-bg: rgba(30, 41, 59, 0.7);
            --card-border: rgba(255, 255, 255, 0.1);
            --accent-cyan: #38bdf8;
            --accent-purple: #c084fc;
            --accent-green: #34d399;
            --accent-red: #f87171;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Inter', sans-serif;
        }

        body {
            background-color: var(--bg-dark);
            color: var(--text-primary);
            min-height: 100vh;
            padding: 24px;
            background-image: 
                radial-gradient(at 0% 0%, rgba(56, 189, 248, 0.12) 0px, transparent 50%),
                radial-gradient(at 100% 100%, rgba(192, 132, 252, 0.12) 0px, transparent 50%);
        }

        .container {
            max-width: 1280px;
            margin: 0 auto;
        }

        header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding-bottom: 24px;
            border-bottom: 1px solid var(--card-border);
            margin-bottom: 32px;
        }

        .logo-section h1 {
            font-size: 26px;
            font-weight: 700;
            background: linear-gradient(135deg, var(--accent-cyan), var(--accent-purple));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .logo-section p {
            color: var(--text-secondary);
            font-size: 14px;
            margin-top: 4px;
        }

        .status-badge {
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(52, 211, 153, 0.1);
            border: 1px solid rgba(52, 211, 153, 0.3);
            color: var(--accent-green);
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 13px;
            font-weight: 600;
        }

        .status-dot {
            width: 8px;
            height: 8px;
            background-color: var(--accent-green);
            border-radius: 50%;
            box-shadow: 0 0 8px var(--accent-green);
        }

        .grid {
            display: grid;
            grid-template-columns: 1fr 2fr;
            gap: 24px;
            margin-bottom: 32px;
        }

        @media (max-width: 960px) {
            .grid { grid-template-columns: 1fr; }
        }

        .card {
            background: var(--card-bg);
            backdrop-filter: blur(12px);
            border: 1px solid var(--card-border);
            border-radius: 16px;
            padding: 24px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25);
        }

        .card-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .input-group {
            display: flex;
            gap: 12px;
            margin-bottom: 20px;
        }

        input[type="text"] {
            flex: 1;
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--card-border);
            border-radius: 8px;
            padding: 12px 16px;
            color: var(--text-primary);
            font-size: 15px;
            outline: none;
            transition: border-color 0.2s;
        }

        input[type="text"]:focus {
            border-color: var(--accent-cyan);
        }

        button {
            background: linear-gradient(135deg, #0284c7, #7e22ce);
            color: white;
            border: none;
            border-radius: 8px;
            padding: 12px 20px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s, opacity 0.2s;
        }

        button:hover {
            transform: translateY(-1px);
            opacity: 0.95;
        }

        button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .quick-chips {
            display: flex;
            gap: 8px;
            margin-bottom: 20px;
        }

        .chip {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid var(--card-border);
            border-radius: 6px;
            padding: 6px 12px;
            font-size: 12px;
            color: var(--text-secondary);
            cursor: pointer;
            transition: all 0.2s;
        }

        .chip:hover {
            background: rgba(56, 189, 248, 0.15);
            color: var(--accent-cyan);
            border-color: var(--accent-cyan);
        }

        /* Decision Panel Styles */
        .decision-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(15, 23, 42, 0.5);
            padding: 16px;
            border-radius: 12px;
            margin-bottom: 20px;
        }

        .action-badge {
            font-size: 20px;
            font-weight: 700;
            padding: 6px 16px;
            border-radius: 8px;
            letter-spacing: 1px;
        }

        .action-BUY { background: rgba(52, 211, 153, 0.2); color: var(--accent-green); border: 1px solid var(--accent-green); }
        .action-SELL { background: rgba(248, 113, 113, 0.2); color: var(--accent-red); border: 1px solid var(--accent-red); }
        .action-HOLD { background: rgba(251, 191, 36, 0.2); color: #fbbf24; border: 1px solid #fbbf24; }

        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin-bottom: 20px;
        }

        .metric-box {
            background: rgba(15, 23, 42, 0.4);
            border: 1px solid var(--card-border);
            border-radius: 10px;
            padding: 12px;
            text-align: center;
        }

        .metric-label { font-size: 11px; color: var(--text-secondary); text-transform: uppercase; margin-bottom: 4px; }
        .metric-val { font-size: 16px; font-weight: 700; color: var(--text-primary); }

        .agents-list {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .agent-card {
            background: rgba(15, 23, 42, 0.4);
            border-left: 4px solid var(--accent-cyan);
            border-radius: 8px;
            padding: 12px 16px;
        }

        .agent-card.tech { border-left-color: var(--accent-cyan); }
        .agent-card.fund { border-left-color: var(--accent-purple); }
        .agent-card.sent { border-left-color: var(--accent-green); }
        .agent-card.risk { border-left-color: #f59e0b; }

        .agent-name { font-size: 13px; font-weight: 600; margin-bottom: 4px; color: var(--text-primary); }
        .agent-text { font-size: 13px; color: var(--text-secondary); line-height: 1.4; }

        /* Audit Table */
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 12px;
        }

        th, td {
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid var(--card-border);
            font-size: 13px;
        }

        th {
            color: var(--text-secondary);
            font-weight: 600;
            background: rgba(15, 23, 42, 0.4);
        }

        tr:hover {
            background: rgba(255, 255, 255, 0.02);
        }

        .spinner {
            display: inline-block;
            width: 16px;
            height: 16px;
            border: 2px solid rgba(255,255,255,.3);
            border-radius: 50%;
            border-top-color: #fff;
            animation: spin 0.8s linear infinite;
            margin-right: 8px;
        }

        @keyframes spin { to { transform: rotate(360deg); } }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo-section">
                <h1>Autonomous Trading Bot Dashboard</h1>
                <p>OpenBB Data Pipe • TradingAgents Multi-Agent Engine • Paperclip Governance</p>
            </div>
            <div class="status-badge">
                <div class="status-dot"></div>
                SYSTEM ACTIVE
            </div>
        </header>

        <div class="grid">
            <!-- Left Control Panel -->
            <div class="card">
                <div class="card-title">Run Agent Analysis</div>
                <div class="input-group">
                    <input type="text" id="symbolInput" value="AAPL" placeholder="Enter Ticker (e.g. NVDA)">
                    <button id="runBtn" onclick="runAnalysis()">Analyze</button>
                </div>
                <div class="quick-chips">
                    <span class="chip" onclick="setTicker('AAPL')">AAPL</span>
                    <span class="chip" onclick="setTicker('NVDA')">NVDA</span>
                    <span class="chip" onclick="setTicker('TSLA')">TSLA</span>
                    <span class="chip" onclick="setTicker('MSFT')">MSFT</span>
                    <span class="chip" onclick="setTicker('GOOGL')">GOOGL</span>
                </div>
                <button style="width: 100%; background: linear-gradient(135deg, #10b981, #059669);" onclick="runPaperclipSession()">
                    ⚡ Run Paperclip Managed Watchlist
                </button>
            </div>

            <!-- Right Results Panel -->
            <div class="card">
                <div class="card-title">
                    <span>Multi-Agent Decision Verdict</span>
                    <span id="timestampText" style="font-size: 12px; color: var(--text-secondary);">Ready</span>
                </div>

                <div id="outputArea">
                    <p style="color: var(--text-secondary); text-align: center; padding: 40px 0;">
                        Enter a stock ticker and click <b>Analyze</b> to initiate multi-agent LLM debate & risk manager check.
                    </p>
                </div>
            </div>
        </div>

        <!-- Audit History Table -->
        <div class="card">
            <div class="card-title">Recent Paperclip Audit Logs</div>
            <div style="overflow-x: auto;">
                <table id="auditTable">
                    <thead>
                        <tr>
                            <th>Session ID</th>
                            <th>Timestamp</th>
                            <th>Watchlist</th>
                            <th>Trades Triggered</th>
                            <th>Estimated Cost</th>
                            <th>Governance Status</th>
                        </tr>
                    </thead>
                    <tbody id="auditTableBody">
                        <tr><td colspan="6" style="text-align: center; color: var(--text-secondary);">Loading audit logs...</td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <script>
        function setTicker(sym) {
            document.getElementById('symbolInput').value = sym;
            runAnalysis();
        }

        async function fetchLogs() {
            try {
                const res = await fetch('/api/logs');
                const data = await res.json();
                const tbody = document.getElementById('auditTableBody');
                tbody.innerHTML = '';

                if (!data || data.length === 0) {
                    tbody.innerHTML = `<tr><td colspan="6" style="text-align: center;">No audit logs recorded yet.</td></tr>`;
                    return;
                }

                data.reverse().forEach(session => {
                    const row = document.createElement('tr');
                    const tradesCount = session.trades_generated ? session.trades_generated.length : 0;
                    const cost = session.paperclip_governance ? `$${session.paperclip_governance.estimated_actual_cost.toFixed(3)}` : 'N/A';
                    const status = session.paperclip_governance ? session.paperclip_governance.budget_status : 'OK';

                    row.innerHTML = `
                        <td><b>${session.session_id}</b></td>
                        <td>${new Date(session.timestamp).toLocaleString()}</td>
                        <td>${(session.watchlist || []).join(', ')}</td>
                        <td><span style="color: var(--accent-green); font-weight: 600;">${tradesCount} Trade(s)</span></td>
                        <td>${cost}</td>
                        <td><span style="color: var(--accent-cyan); font-weight: 600;">${status}</span></td>
                    `;
                    tbody.appendChild(row);
                });
            } catch (e) {
                console.error("Error fetching logs:", e);
            }
        }

        async function runAnalysis() {
            const sym = document.getElementById('symbolInput').value.trim().toUpperCase();
            if (!sym) return;

            const btn = document.getElementById('runBtn');
            const output = document.getElementById('outputArea');
            btn.disabled = true;
            btn.innerHTML = `<span class="spinner"></span> Analyzing...`;

            try {
                const res = await fetch(`/api/analyze?symbol=${sym}`);
                const data = await res.json();
                
                document.getElementById('timestampText').innerText = `Updated: ${new Date().toLocaleTimeString()}`;

                const rat = data.rationale || {};
                output.innerHTML = `
                    <div class="decision-header">
                        <div>
                            <div style="font-size: 24px; font-weight: 700;">${data.symbol}</div>
                            <div style="color: var(--text-secondary); font-size: 14px;">Current Price: $${data.current_price}</div>
                        </div>
                        <div class="action-badge action-${data.action}">${data.action}</div>
                    </div>

                    <div class="metrics-grid">
                        <div class="metric-box">
                            <div class="metric-label">Shares Sized</div>
                            <div class="metric-val">${data.shares}</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">Capital Allocated</div>
                            <div class="metric-val">$${data.allocated_capital}</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">Stop-Loss</div>
                            <div class="metric-val" style="color: var(--accent-red);">$${data.stop_loss_price}</div>
                        </div>
                        <div class="metric-box">
                            <div class="metric-label">Take Profit</div>
                            <div class="metric-val" style="color: var(--accent-green);">$${data.take_profit_price}</div>
                        </div>
                    </div>

                    <div class="agents-list">
                        <div class="agent-card tech">
                            <div class="agent-name">📊 Technical Analyst</div>
                            <div class="agent-text">${rat.technical_summary || 'N/A'}</div>
                        </div>
                        <div class="agent-card fund">
                            <div class="agent-name">🏢 Fundamental Analyst</div>
                            <div class="agent-text">${rat.fundamental_summary || 'N/A'}</div>
                        </div>
                        <div class="agent-card sent">
                            <div class="agent-name">📰 Sentiment & News Analyst</div>
                            <div class="agent-text">${rat.sentiment_summary || 'N/A'}</div>
                        </div>
                        <div class="agent-card risk">
                            <div class="agent-name">🛡️ Risk Manager & Debate Verdict</div>
                            <div class="agent-text">${rat.risk_manager_notes || 'N/A'}</div>
                        </div>
                    </div>
                `;
            } catch (e) {
                output.innerHTML = `<p style="color: var(--accent-red);">Error running analysis: ${e.message}</p>`;
            } finally {
                btn.disabled = false;
                btn.innerHTML = 'Analyze';
                fetchLogs();
            }
        }

        async function runPaperclipSession() {
            const output = document.getElementById('outputArea');
            output.innerHTML = `<p style="text-align: center; color: var(--accent-cyan);"><span class="spinner"></span> Running Paperclip Governed Session across Watchlist...</p>`;
            
            try {
                const res = await fetch('/api/paperclip-run');
                const data = await res.json();
                output.innerHTML = `
                    <div style="background: rgba(52, 211, 153, 0.1); border: 1px solid var(--accent-green); padding: 16px; border-radius: 12px; margin-bottom: 16px;">
                        <h4 style="color: var(--accent-green); margin-bottom: 8px;">✅ Paperclip Session Executed Successfully</h4>
                        <p style="font-size: 13px; color: var(--text-secondary);">
                            Session ID: <b>${data.session_id}</b> | Evaluated: <b>${data.total_evaluated} tickers</b> | Trades Triggered: <b>${data.trades_generated.length}</b>
                        </p>
                    </div>
                `;
            } catch (e) {
                output.innerHTML = `<p style="color: var(--accent-red);">Paperclip Session Failed: ${e.message}</p>`;
            } finally {
                fetchLogs();
            }
        }

        // Initial Load
        fetchLogs();
    </script>
</body>
</html>
"""

class DashboardRequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass # Suppress noisy server log outputs

    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query = parse_qs(parsed_path.query)

        if path == "/" or path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_TEMPLATE.encode("utf-8"))

        elif path == "/api/analyze":
            symbol = query.get("symbol", ["AAPL"])[0].upper()
            try:
                engine = TradingEngine()
                report = engine.analyze_ticker(symbol)
                self.send_json(200, report)
            except Exception as e:
                self.send_json(500, {"error": str(e)})

        elif path == "/api/paperclip-run":
            try:
                adapter = PaperclipAdapter()
                session = adapter.execute_scheduled_session()
                self.send_json(200, session)
            except Exception as e:
                self.send_json(500, {"error": str(e)})

        elif path == "/api/logs":
            audit_file = os.path.join(os.path.dirname(__file__), "logs", "audit_history.json")
            if os.path.exists(audit_file):
                try:
                    with open(audit_file, "r") as f:
                        data = json.load(f)
                    self.send_json(200, data)
                except Exception:
                    self.send_json(200, [])
            else:
                self.send_json(200, [])

        else:
            self.send_response(404)
            self.end_headers()

    def send_json(self, status_code: int, data: Any):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

def start_dashboard(open_browser: bool = True):
    server_address = ("", PORT)
    httpd = HTTPServer(server_address, DashboardRequestHandler)
    url = f"http://localhost:{PORT}"
    logger.info(f"=======================================================================")
    logger.info(f" 🚀 TRADING BOT WEB DASHBOARD ACTIVE AT: {url}")
    logger.info(f"=======================================================================")

    if open_browser:
        try:
            webbrowser.open(url)
        except Exception:
            pass

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Dashboard server stopped.")
        httpd.server_close()

if __name__ == "__main__":
    start_dashboard(open_browser=True)
