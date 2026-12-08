import logging
from typing import Dict, Any

logger = logging.getLogger("TradingAgents.Debate")

class BullBearDebateRoom:
    """
    Debate Room Agent.
    Takes input from Technical, Fundamental, and Sentiment analysts and pit
    Bull Researcher arguments against Bear Researcher counter-arguments to arrive at a synthesized verdict.
    """

    def debate(self, technical: Dict[str, Any], fundamental: Dict[str, Any], sentiment: Dict[str, Any]) -> Dict[str, Any]:
        tech_score = technical.get("score", 0)
        fund_score = fundamental.get("score", 0)
        sent_score = sentiment.get("score", 0)

        # Weighted aggregate score: Technical 40%, Fundamental 40%, Sentiment 20%
        aggregate_score = (tech_score * 0.4) + (fund_score * 0.4) + (sent_score * 0.2)
        aggregate_score = round(aggregate_score, 2)

        bull_case = []
        bear_case = []

        if technical.get("sentiment") == "BULLISH":
            bull_case.append(f"Technical: {technical.get('summary')}")
        elif technical.get("sentiment") == "BEARISH":
            bear_case.append(f"Technical: {technical.get('summary')}")

        if fundamental.get("sentiment") == "BULLISH":
            bull_case.append(f"Fundamental: {fundamental.get('summary')}")
        elif fundamental.get("sentiment") == "BEARISH":
            bear_case.append(f"Fundamental: {fundamental.get('summary')}")

        if sentiment.get("sentiment") == "BULLISH":
            bull_case.append(f"Sentiment: {sentiment.get('summary')}")
        elif sentiment.get("sentiment") == "BEARISH":
            bear_case.append(f"Sentiment: {sentiment.get('summary')}")

        # Consensus determination
        if aggregate_score >= 20:
            consensus = "BULLISH_CONVICTION"
        elif aggregate_score <= -20:
            consensus = "BEARISH_CONVICTION"
        else:
            consensus = "MIXED_NEUTRAL"

        synthesis = f"Debate Synthesis ({consensus}): Aggregate Score {aggregate_score}/100. "
        synthesis += f"Bull Case points: {len(bull_case)}. Bear Case points: {len(bear_case)}."

        return {
            "consensus": consensus,
            "aggregate_score": aggregate_score,
            "bull_arguments": bull_case if bull_case else ["No strong bullish drivers identified."],
            "bear_arguments": bear_case if bear_case else ["No major bearish red flags raised."],
            "synthesis_summary": synthesis
        }
