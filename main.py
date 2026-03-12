"""
Trading AI System - Main Application
Automatisiertes Trading-System mit zwei AI-Modulen (risikoreich und risikoarm)
"""

import os
import sys
import time
import schedule
from typing import Dict, List
from dotenv import load_dotenv

project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.append(project_root)

from data.market_data import MarketDataManager
from data.kaggle_data_loader import KaggleDataLoader
from data.news_sentiment import NewsSentiment
from data.universe_manager import UniverseManager
from ai_modules.high_risk_ai import HighRiskAI
from ai_modules.low_risk_ai import LowRiskAI
from ai_modules.decision_fusion import DecisionFusion
from ai_modules.adaptive_agents import TwoAgentCoordinator
from ai_modules.market_explainer import MarketExplainer
from trading.portfolio_manager import PortfolioManager
from trading.execution_engine import ExecutionEngine
from utils.logger import setup_logger
from utils.crisis_detector import CrisisDetector


class TradingAISystem:
    """Hauptklasse fuer das Trading AI System."""

    def __init__(self):
        load_dotenv()
        self.logger = setup_logger("trading_ai_system")

        self.market_data = MarketDataManager()
        self.high_risk_ai = HighRiskAI()
        self.low_risk_ai = LowRiskAI()
        self.decision_fusion = DecisionFusion()
        self.portfolio_manager = PortfolioManager()
        self.execution_engine = ExecutionEngine()
        self.crisis_detector = CrisisDetector()

        self.kaggle_loader = KaggleDataLoader()
        self.universe_manager = UniverseManager()
        self.news = NewsSentiment()
        self.coordinator = TwoAgentCoordinator(
            high_weight=float(os.getenv("HIGH_RISK_WEIGHT", 0.45)),
            low_weight=float(os.getenv("LOW_RISK_WEIGHT", 0.55)),
        )
        self.explainer = MarketExplainer()

        self.update_interval = int(os.getenv("DATA_UPDATE_INTERVAL", 300))
        self.trading_mode = os.getenv("TRADING_MODE", "paper").lower()
        self.max_actionable_trades = int(os.getenv("MAX_ACTIONABLE_TRADES", "25"))

        self.logger.info("Trading AI System initialized in %s mode", self.trading_mode)

    def run_trading_cycle(self):
        try:
            self.logger.info("Starting legacy trading cycle...")
            self.market_data.update_data()
            crisis_level = self.crisis_detector.detect_crisis()

            high_risk_signals = self.high_risk_ai.generate_signals(
                self.market_data.get_current_data(), crisis_level
            )
            low_risk_signals = self.low_risk_ai.generate_signals(
                self.market_data.get_current_data(), crisis_level
            )
            final_decisions = self.decision_fusion.fuse_decisions(
                high_risk_signals, low_risk_signals, crisis_level
            )

            for decision in final_decisions:
                if decision["action"] != "hold":
                    self.execution_engine.execute_trade(decision)

            if self.trading_mode == "paper":
                self.portfolio_manager.update_portfolio()
                performance = self.portfolio_manager.get_performance_metrics()
                self.logger.info("Portfolio performance: %s", performance)

        except Exception as exc:
            self.logger.error("Error in legacy trading cycle: %s", str(exc))

    def _load_universe_history(self) -> Dict[str, object]:
        default_symbols = self.market_data.stock_symbols + self.market_data.etf_symbols
        symbols = self.universe_manager.load_symbols(default_symbols=default_symbols)

        dataset_map: Dict[str, object] = {}
        for symbol in symbols:
            hist = self.market_data.get_or_download_historical_data(symbol, days=300)
            if not hist.empty:
                dataset_map[symbol] = hist

        self.logger.info("Loaded historical data for %d/%d symbols", len(dataset_map), len(symbols))
        return dataset_map

    def run_adaptive_cycle(self) -> List[Dict]:
        decisions: List[Dict] = []
        try:
            self.logger.info("Starting adaptive trading cycle...")

            dataset_map = self.kaggle_loader.load_all()
            if not dataset_map:
                dataset_map = self._load_universe_history()

            sentiment = self.news.get_sentiment(list(dataset_map.keys()))

            for symbol, frame in dataset_map.items():
                if len(frame) < 100:
                    continue

                news_score = sentiment.get(symbol, {}).get("score", 0.0)
                explanation = self.explainer.explain(frame, news_score).summary
                decision = self.coordinator.decide(symbol, frame, news_score, explanation)

                if "close" in frame.columns and not frame["close"].empty:
                    last_price = float(frame["close"].iloc[-1])
                    stop_loss_pct = float(decision.get("stop_loss_pct", 0.03))
                    take_profit_pct = float(decision.get("take_profit_pct", 0.06))

                    decision["price"] = last_price
                    if decision["action"] == "buy":
                        decision["stop_loss"] = last_price * (1 - stop_loss_pct)
                        decision["take_profit"] = last_price * (1 + take_profit_pct)
                    elif decision["action"] == "sell":
                        decision["stop_loss"] = last_price * (1 + stop_loss_pct)
                        decision["take_profit"] = last_price * (1 - take_profit_pct)

                    decision["ai_module"] = "two_agent_adaptive"

                decisions.append(decision)

            actionable = [d for d in decisions if d["action"] in {"buy", "sell"}]
            actionable.sort(key=lambda d: d["confidence"], reverse=True)
            actionable = actionable[: self.max_actionable_trades]

            if self.trading_mode in {"paper", "live"}:
                for d in actionable:
                    self.execution_engine.execute_trade(d)

            if self.trading_mode == "paper":
                self.portfolio_manager.update_portfolio()

            self.logger.info("Adaptive cycle generated %d actionable decisions", len(actionable))
            return actionable

        except Exception as exc:
            self.logger.error("Error in adaptive cycle: %s", str(exc))
            return decisions

    def start_automated_trading(self, mode: str = "adaptive"):
        self.logger.info("Starting automated trading (%s)...", mode)

        if mode == "legacy":
            schedule.every(self.update_interval).seconds.do(self.run_trading_cycle)
            self.run_trading_cycle()
        else:
            schedule.every(self.update_interval).seconds.do(self.run_adaptive_cycle)
            self.run_adaptive_cycle()

        while True:
            schedule.run_pending()
            time.sleep(1)

    def run_backtesting(self, start_date, end_date):
        self.logger.info("Starting backtesting from %s to %s", start_date, end_date)


def main():
    trading_system = TradingAISystem()

    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        if cmd == "backtest":
            start_date = sys.argv[2] if len(sys.argv) > 2 else "2020-01-01"
            end_date = sys.argv[3] if len(sys.argv) > 3 else "2024-12-31"
            trading_system.run_backtesting(start_date, end_date)
        elif cmd == "single":
            trading_system.run_trading_cycle()
        elif cmd == "adaptive":
            trading_system.run_adaptive_cycle()
        elif cmd == "legacy":
            trading_system.start_automated_trading(mode="legacy")
        else:
            trading_system.start_automated_trading(mode="adaptive")
    else:
        trading_system.start_automated_trading(mode="adaptive")


if __name__ == "__main__":
    main()
