import os
import logging
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("TradingAgents.Analysts")

class TechnicalAnalyst:
    """Agent analyzing technical indicators (RSI, Moving Averages, MACD)."""

    def analyze(self, data: Dict[str, Any], use_llm: bool = False) -> Dict[str, Any]:
        tech = data.get("technicals", {})
        price = data.get("current_price", 0)
        rsi = tech.get("rsi_14", 50)
        sma_50 = tech.get("sma_50", price)
        sma_200 = tech.get("sma_200", price)
        macd = tech.get("macd", 0)
        macd_signal = tech.get("macd_signal", 0)

        # Logic / Heuristic Assessment
        signals = []
        sentiment = "NEUTRAL"
        score = 0 # -100 to +100

        if rsi < 35:
            signals.append(f"RSI ({rsi}) is oversold -> Bullish Reversal Signal")
            score += 30
        elif rsi > 70:
            signals.append(f"RSI ({rsi}) is overbought -> Bearish Warning")
            score -= 30

        if price > sma_50 > sma_200:
            signals.append(f"Price (${price}) is above 50-day SMA (${sma_50}) and 200-day SMA (${sma_200}) -> Strong Uptrend")
            score += 40
        elif price < sma_50 < sma_200:
            signals.append(f"Price (${price}) is below Moving Averages -> Downtrend")
            score -= 40

        if macd > macd_signal:
            signals.append(f"MACD line ({macd}) is above Signal line ({macd_signal}) -> Bullish Momentum")
            score += 20
        else:
            signals.append(f"MACD line ({macd}) is below Signal line ({macd_signal}) -> Bearish Momentum")
            score -= 20

        if score >= 30:
            sentiment = "BULLISH"
        elif score <= -30:
            sentiment = "BEARISH"

        summary = f"Technical Assessment ({sentiment}): Score {score}/100. " + " ".join(signals)

        return {
            "agent": "Technical Analyst",
            "sentiment": sentiment,
            "score": score,
            "summary": summary,
            "key_metrics": {
                "rsi_14": rsi,
                "sma_50": sma_50,
                "sma_200": sma_200,
                "macd": macd
            }
        }

class FundamentalAnalyst:
    """Agent analyzing fundamental valuation metrics (P/E ratio, Growth, Margins)."""

    def analyze(self, data: Dict[str, Any], use_llm: bool = False) -> Dict[str, Any]:
        fund = data.get("fundamentals", {})
        pe = fund.get("pe_ratio", "N/A")
        revenue_growth = fund.get("revenue_growth", "N/A")
        profit_margins = fund.get("profit_margins", "N/A")

        signals = []
        score = 0
        sentiment = "NEUTRAL"

        if isinstance(pe, (int, float)):
            if pe < 20:
                signals.append(f"Attractive P/E ratio of {pe} -> Undervalued relative to market")
                score += 35
            elif pe > 60:
                signals.append(f"Elevated P/E ratio of {pe} -> High growth expectations or overvalued")
                score -= 20

        if isinstance(revenue_growth, (int, float)):
            if revenue_growth > 15:
                signals.append(f"Strong quarterly revenue growth of {revenue_growth}%")
                score += 35
            elif revenue_growth < 0:
                signals.append(f"Negative revenue growth of {revenue_growth}%")
                score -= 30

        if isinstance(profit_margins, (int, float)):
            if profit_margins > 15:
                signals.append(f"Healthy profit margin of {profit_margins}%")
                score += 30

        if score >= 25:
            sentiment = "BULLISH"
        elif score <= -25:
            sentiment = "BEARISH"

        summary = f"Fundamental Assessment ({sentiment}): Score {score}/100. " + (" ".join(signals) if signals else "Stable metrics.")

        return {
            "agent": "Fundamental Analyst",
            "sentiment": sentiment,
            "score": score,
            "summary": summary,
            "key_metrics": {
                "pe_ratio": pe,
                "revenue_growth": revenue_growth,
                "profit_margins": profit_margins
            }
        }

class SentimentAnalyst:
    """Agent analyzing recent news headlines and sentiment."""

    def analyze(self, data: Dict[str, Any], use_llm: bool = False) -> Dict[str, Any]:
        news = data.get("news", [])
        score = 0
        sentiment = "NEUTRAL"
        bullish_keywords = ["growth", "record", "beats", "surge", "buy", "upgraded", "profit", "launch", "ai"]
        bearish_keywords = ["drop", "miss", "lawsuit", "investigation", "fall", "downgraded", "loss", "layoffs", "warning"]

        found_headlines = []
        for item in news:
            title = item.get("title", "").lower()
            if any(k in title for k in bullish_keywords):
                score += 15
                found_headlines.append(f"Positive news: '{item.get('title')}'")
            elif any(k in title for k in bearish_keywords):
                score -= 15
                found_headlines.append(f"Negative news: '{item.get('title')}'")

        score = max(-100, min(100, score))
        if score >= 15:
            sentiment = "BULLISH"
        elif score <= -15:
            sentiment = "BEARISH"

        summary = f"News & Social Sentiment ({sentiment}): Score {score}/100 based on {len(news)} headlines."

        return {
            "agent": "Sentiment Analyst",
            "sentiment": sentiment,
            "score": score,
            "summary": summary,
            "headlines_count": len(news)
        }
