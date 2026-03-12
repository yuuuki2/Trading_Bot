"""
Adaptive two-agent setup for day trading and long trading.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np
import pandas as pd


@dataclass
class AgentSignal:
    symbol: str
    action: str
    confidence: float
    position_size: float
    reasoning: str
    horizon: str
    risk_profile: str


class AggressiveAgent:
    """Agent for fast/day-trading style decisions."""

    def evaluate(self, symbol: str, df: pd.DataFrame, news_score: float) -> AgentSignal:
        feat = self._features(df)
        score = (
            feat["mom_3"] * 0.45
            + feat["breakout"] * 0.25
            + news_score * 0.20
            - feat["drawdown"] * 0.10
        )
        action = "buy" if score > 0.08 else "sell" if score < -0.08 else "hold"
        confidence = float(min(0.95, max(0.0, abs(score) * 3.2)))
        return AgentSignal(
            symbol=symbol,
            action=action,
            confidence=confidence,
            position_size=0.12 * max(confidence, 0.2),
            reasoning=f"Momentum={feat['mom_3']:.3f}, Breakout={feat['breakout']:.3f}, News={news_score:.3f}",
            horizon="day",
            risk_profile="high",
        )

    def _features(self, df: pd.DataFrame) -> Dict[str, float]:
        close = df["close"]
        high = df["high"]
        mom_3 = float(close.pct_change(3).iloc[-1])
        breakout = float((close.iloc[-1] / high.tail(20).max()) - 1)
        drawdown = float((close.iloc[-1] / close.expanding().max().iloc[-1]) - 1)
        return {"mom_3": mom_3, "breakout": breakout, "drawdown": abs(drawdown)}


class ConservativeAgent:
    """Agent for longer, capital-protection focused decisions."""

    def evaluate(self, symbol: str, df: pd.DataFrame, news_score: float) -> AgentSignal:
        feat = self._features(df)
        score = (
            feat["trend_30"] * 0.35
            + feat["trend_90"] * 0.30
            - feat["volatility"] * 0.25
            + news_score * 0.10
        )
        action = "buy" if score > 0.03 else "sell" if score < -0.06 else "hold"
        confidence = float(min(0.95, max(0.0, abs(score) * 4.5)))
        return AgentSignal(
            symbol=symbol,
            action=action,
            confidence=confidence,
            position_size=0.06 * max(confidence, 0.2),
            reasoning=(
                f"Trend30={feat['trend_30']:.3f}, Trend90={feat['trend_90']:.3f}, "
                f"Vol={feat['volatility']:.3f}, News={news_score:.3f}"
            ),
            horizon="long",
            risk_profile="low",
        )

    def _features(self, df: pd.DataFrame) -> Dict[str, float]:
        close = df["close"]
        ret = close.pct_change().dropna()
        trend_30 = float((close.iloc[-1] / close.iloc[max(0, len(close) - 30)]) - 1)
        trend_90 = float((close.iloc[-1] / close.iloc[max(0, len(close) - 90)]) - 1)
        volatility = float(ret.tail(30).std()) if not ret.empty else 0.0
        return {"trend_30": trend_30, "trend_90": trend_90, "volatility": volatility}


class TwoAgentCoordinator:
    """Combines two agent outputs into a single final trade decision."""

    def __init__(self, high_weight: float = 0.45, low_weight: float = 0.55):
        total = high_weight + low_weight
        self.high_weight = high_weight / total
        self.low_weight = low_weight / total
        self.high = AggressiveAgent()
        self.low = ConservativeAgent()

    def decide(self, symbol: str, df: pd.DataFrame, news_score: float, explanation: str) -> Dict:
        high_sig = self.high.evaluate(symbol, df, news_score)
        low_sig = self.low.evaluate(symbol, df, news_score)

        action_score = {
            "buy": high_sig.confidence * self.high_weight + low_sig.confidence * self.low_weight,
            "sell": -(high_sig.confidence * self.high_weight + low_sig.confidence * self.low_weight),
            "hold": 0.0,
        }

        votes = [high_sig.action, low_sig.action]
        if votes.count("buy") == 2:
            final_action = "buy"
        elif votes.count("sell") == 2:
            final_action = "sell"
        elif "buy" in votes and "sell" in votes:
            final_action = "hold"
        else:
            final_action = "buy" if action_score["buy"] > 0.2 else "hold"

        confidence = (high_sig.confidence * self.high_weight) + (low_sig.confidence * self.low_weight)
        position_size = (high_sig.position_size * self.high_weight) + (low_sig.position_size * self.low_weight)

        stop_loss_pct, take_profit_pct = self._risk_levels(df, final_action, confidence, high_sig, low_sig)

        return {
            "symbol": symbol,
            "action": final_action,
            "confidence": float(min(0.95, confidence)),
            "position_size": float(min(0.15, position_size)),
            "stop_loss_pct": stop_loss_pct,
            "take_profit_pct": take_profit_pct,
            "reasoning": (
                f"HighAgent={high_sig.action} ({high_sig.reasoning}); "
                f"LowAgent={low_sig.action} ({low_sig.reasoning}); "
                f"Risk=SL {stop_loss_pct:.2%}, TP {take_profit_pct:.2%}; "
                f"Explain={explanation}"
            ),
            "high_agent": high_sig.__dict__,
            "low_agent": low_sig.__dict__,
        }

    def _risk_levels(
        self,
        df: pd.DataFrame,
        final_action: str,
        confidence: float,
        high_sig: AgentSignal,
        low_sig: AgentSignal,
    ) -> tuple[float, float]:
        returns = df["close"].pct_change().dropna()
        volatility = float(returns.tail(30).std()) if not returns.empty else 0.015

        # Higher volatility or lower confidence -> wider stop.
        base_stop = 0.012 + (volatility * 2.2) + ((1 - confidence) * 0.03)

        # Aggressive dominance allows more room, conservative dominance tightens slightly.
        high_dominance = high_sig.confidence * self.high_weight
        low_dominance = low_sig.confidence * self.low_weight
        if high_dominance > low_dominance:
            base_stop *= 1.15
        else:
            base_stop *= 0.90

        stop_loss_pct = float(np.clip(base_stop, 0.01, 0.12))

        # Dynamic reward multiple.
        rr = float(np.clip(1.4 + confidence * 1.2, 1.4, 2.6))
        take_profit_pct = float(np.clip(stop_loss_pct * rr, 0.02, 0.25))

        # If no trade, keep neutral defaults.
        if final_action == "hold":
            return 0.03, 0.06

        return stop_loss_pct, take_profit_pct
