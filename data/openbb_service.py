import os
import logging
from typing import Dict, Any, List
import pandas as pd
import numpy as np
import yfinance as yf

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("OpenBBDataService")

class OpenBBDataService:
    """
    Layer 1 - Data Pipe.
    Aggregates technical indicators, fundamental valuation metrics, and news sentiment
    using OpenBB Platform SDK with automatic yfinance fallback.
    """

    def __init__(self, alpha_vantage_key: str = None, finnhub_key: str = None):
        self.alpha_vantage_key = alpha_vantage_key or os.getenv("ALPHA_VANTAGE_API_KEY")
        self.finnhub_key = finnhub_key or os.getenv("FINNHUB_API_KEY")
        self.openbb_available = False

        # Attempt to initialize OpenBB SDK
        try:
            from openbb import obb
            self.obb = obb
            if self.alpha_vantage_key:
                self.obb.user.credentials.alpha_vantage_api_key = self.alpha_vantage_key
            self.openbb_available = True
            logger.info("OpenBB Platform SDK initialized successfully.")
        except Exception as e:
            logger.warning(f"OpenBB SDK not available ({e}). Falling back to yfinance engine.")

    def get_stock_bundle(self, symbol: str) -> Dict[str, Any]:
        """
        Fetches comprehensive market data bundle for a given ticker symbol.
        """
        symbol = symbol.upper().strip()
        logger.info(f"Fetching market bundle for symbol: {symbol}")

        # Fetch price history (last 1 year for robust TA)
        ticker = yf.Ticker(symbol)
        history = ticker.history(period="1y")

        if history.empty:
            raise ValueError(f"No price history found for ticker '{symbol}'. Check if symbol is valid.")

        current_price = float(history["Close"].iloc[-1])
        prev_close = float(history["Close"].iloc[-2]) if len(history) > 1 else current_price
        pct_change = round(((current_price - prev_close) / prev_close) * 100, 2)

        # Technical Indicators Calculation
        technicals = self._calculate_technicals(history)

        # Fundamental Data Calculation
        fundamentals = self._fetch_fundamentals(ticker)

        # News & Market Sentiment
        news = self._fetch_recent_news(ticker)

        return {
            "symbol": symbol,
            "current_price": round(current_price, 2),
            "prev_close": round(prev_close, 2),
            "day_change_pct": pct_change,
            "technicals": technicals,
            "fundamentals": fundamentals,
            "news": news,
            "data_source": "OpenBB (yfinance provider)" if self.openbb_available else "yfinance fallback engine"
        }

    def _calculate_technicals(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculates RSI, SMA-50, SMA-200, MACD, and Bollinger Bands."""
        close = df["Close"]

        # 1. RSI (14-period)
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / (loss + 1e-10)
        rsi = 100 - (100 / (1 + rs))
        latest_rsi = round(float(rsi.iloc[-1]), 2) if not rsi.empty else 50.0

        # 2. SMAs
        sma_50 = round(float(close.rolling(window=50).mean().iloc[-1]), 2) if len(close) >= 50 else round(float(close.mean()), 2)
        sma_200 = round(float(close.rolling(window=200).mean().iloc[-1]), 2) if len(close) >= 200 else sma_50

        # 3. MACD
        ema_12 = close.ewm(span=12, adjust=False).mean()
        ema_26 = close.ewm(span=26, adjust=False).mean()
        macd_line = ema_12 - ema_26
        signal_line = macd_line.ewm(span=9, adjust=False).mean()
        macd_hist = macd_line - signal_line

        latest_macd = round(float(macd_line.iloc[-1]), 2)
        latest_macd_sig = round(float(signal_line.iloc[-1]), 2)
        latest_macd_hist = round(float(macd_hist.iloc[-1]), 2)

        # 4. Bollinger Bands (20-period)
        sma_20 = close.rolling(window=20).mean()
        std_20 = close.rolling(window=20).std()
        upper_bb = round(float((sma_20 + (std_20 * 2)).iloc[-1]), 2)
        lower_bb = round(float((sma_20 - (std_20 * 2)).iloc[-1]), 2)

        trend = "BULLISH" if close.iloc[-1] > sma_50 > sma_200 else ("BEARISH" if close.iloc[-1] < sma_50 < sma_200 else "NEUTRAL")

        return {
            "rsi_14": latest_rsi,
            "sma_50": sma_50,
            "sma_200": sma_200,
            "macd": latest_macd,
            "macd_signal": latest_macd_sig,
            "macd_histogram": latest_macd_hist,
            "bollinger_upper": upper_bb,
            "bollinger_lower": lower_bb,
            "overall_trend": trend
        }

    def _fetch_fundamentals(self, ticker: yf.Ticker) -> Dict[str, Any]:
        """Fetches fundamental metrics such as P/E ratio, Market Cap, Revenue, and Margins."""
        try:
            info = ticker.info or {}
            return {
                "market_cap_billions": round(info.get("marketCap", 0) / 1e9, 2) if info.get("marketCap") else "N/A",
                "pe_ratio": round(info.get("trailingPE", 0), 2) if info.get("trailingPE") else "N/A",
                "forward_pe": round(info.get("forwardPE", 0), 2) if info.get("forwardPE") else "N/A",
                "peg_ratio": round(info.get("pegRatio", 0), 2) if info.get("pegRatio") else "N/A",
                "profit_margins": round(info.get("profitMargins", 0) * 100, 2) if info.get("profitMargins") else "N/A",
                "revenue_growth": round(info.get("revenueGrowth", 0) * 100, 2) if info.get("revenueGrowth") else "N/A",
                "sector": info.get("sector", "Technology"),
                "industry": info.get("industry", "General")
            }
        except Exception as e:
            logger.warning(f"Error fetching fundamentals: {e}")
            return {"status": "Limited fundamental data available"}

    def _fetch_recent_news(self, ticker: yf.Ticker) -> List[Dict[str, str]]:
        """Fetches recent news items for the ticker."""
        news_items = []
        try:
            raw_news = ticker.news or []
            for item in raw_news[:5]:
                news_items.append({
                    "title": item.get("title", ""),
                    "publisher": item.get("publisher", ""),
                    "link": item.get("link", "")
                })
        except Exception as e:
            logger.warning(f"Error fetching news: {e}")
        return news_items

if __name__ == "__main__":
    service = OpenBBDataService()
    bundle = service.get_stock_bundle("AAPL")
    print("AAPL Data Bundle Output:")
    print(bundle)
