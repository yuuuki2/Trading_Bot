"""
Execution Engine - Handles trade execution with paper trading and broker integration
"""

import json
import logging
import os
import time
from datetime import datetime
from enum import Enum
from typing import Dict


class OrderStatus(Enum):
    PENDING = "pending"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"


class ExecutionEngine:
    """Fuehrt Trading-Orders aus (Paper oder Live via Broker API)."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.trading_mode = os.getenv("TRADING_MODE", "paper").lower()

        self.slippage_rate = 0.001
        self.commission_rate = 0.001
        self.execution_delay = 1

        self.paper_orders = {}
        self.order_id_counter = 1

        self.broker_name = os.getenv("BROKER_NAME", "alpaca").lower()
        self.broker_client = None
        self.broker_connected = False

        if self.trading_mode == "live" and self.broker_name == "alpaca":
            from trading.alpaca_broker import AlpacaBroker

            self.broker_client = AlpacaBroker()
            self.broker_connected = self.broker_client.is_configured

        self.logger.info(
            "Execution Engine initialized in %s mode (broker=%s)",
            self.trading_mode,
            self.broker_name,
        )

    def execute_trade(self, signal: Dict) -> Dict:
        try:
            if not self._validate_signal(signal):
                return {"success": False, "error": "Invalid signal"}

            order = self._create_order(signal)
            if order["quantity"] <= 0:
                return {"success": False, "error": "Calculated quantity is 0. Nothing to execute."}

            if self.trading_mode == "paper":
                result = self._execute_paper_trade(order)
            elif self.trading_mode == "live":
                result = self._execute_live_trade(order)
            else:
                result = {"success": False, "error": f"Unknown trading mode: {self.trading_mode}"}

            self._log_execution(signal, order, result)
            return result

        except Exception as exc:
            self.logger.error("Error executing trade: %s", str(exc))
            return {"success": False, "error": str(exc)}

    def _validate_signal(self, signal: Dict) -> bool:
        required_fields = ["symbol", "action", "price", "confidence"]
        for field in required_fields:
            if field not in signal:
                self.logger.error("Missing required field: %s", field)
                return False

        if signal["action"] not in ["buy", "sell"]:
            return False
        if signal["price"] <= 0:
            return False
        if not (0 <= signal["confidence"] <= 1):
            return False
        return True

    def _create_order(self, signal: Dict) -> Dict:
        quantity = 0.0

        if self.trading_mode == "live" and self.broker_name == "alpaca" and self.broker_client:
            if signal["action"] == "buy":
                quantity = self._calculate_live_buy_quantity(signal)
            else:
                quantity = self._get_live_sell_quantity(signal["symbol"])
        else:
            from trading.portfolio_manager import PortfolioManager

            pm = PortfolioManager()
            portfolio = pm.get_portfolio_summary()
            if signal["action"] == "buy":
                position_size = signal.get("position_size", 0.05)
                order_value = portfolio["total_value"] * position_size
                quantity = order_value / signal["price"]
            else:
                for pos in portfolio.get("positions", []):
                    if pos["symbol"] == signal["symbol"]:
                        quantity = pos["quantity"]
                        break

        return {
            "order_id": self._generate_order_id(),
            "symbol": signal["symbol"],
            "action": signal["action"],
            "order_type": OrderType.MARKET.value,
            "quantity": float(max(0.0, quantity)),
            "price": signal["price"],
            "stop_loss": signal.get("stop_loss"),
            "take_profit": signal.get("take_profit"),
            "timestamp": datetime.now(),
            "status": OrderStatus.PENDING.value,
            "ai_module": signal.get("ai_module", "unknown"),
            "reasoning": signal.get("reasoning", ""),
        }

    def _calculate_live_buy_quantity(self, signal: Dict) -> float:
        account = self.broker_client.get_account()
        if not account.get("success"):
            self.logger.error("Cannot load Alpaca account: %s", account.get("error"))
            return 0.0

        account_data = account.get("account", {})
        buying_power = float(account_data.get("buying_power") or account_data.get("cash") or 0.0)
        position_size = float(signal.get("position_size", 0.05))
        order_value = buying_power * min(max(position_size, 0.01), 0.2)
        if signal["price"] <= 0:
            return 0.0
        return order_value / signal["price"]

    def _get_live_sell_quantity(self, symbol: str) -> float:
        pos = self.broker_client.get_position_qty(symbol)
        if not pos.get("success"):
            self.logger.error("Cannot load Alpaca position for %s: %s", symbol, pos.get("error"))
            return 0.0
        return float(pos.get("qty", 0.0))

    def _generate_order_id(self) -> str:
        order_id = f"ORD_{self.order_id_counter:06d}"
        self.order_id_counter += 1
        return order_id

    def _execute_paper_trade(self, order: Dict) -> Dict:
        try:
            time.sleep(self.execution_delay)

            slippage = self._calculate_slippage(order)
            execution_price = order["price"] * (1 + slippage)
            total_value = order["quantity"] * execution_price
            commission = total_value * self.commission_rate

            order["status"] = OrderStatus.FILLED.value
            order["execution_price"] = execution_price
            order["total_value"] = total_value
            order["commission"] = commission
            order["execution_time"] = datetime.now()
            self.paper_orders[order["order_id"]] = order

            from trading.portfolio_manager import PortfolioManager

            pm = PortfolioManager()
            exec_signal = {
                "symbol": order["symbol"],
                "action": order["action"],
                "price": execution_price,
                "ai_module": order["ai_module"],
                "reasoning": order["reasoning"],
            }
            success = pm.execute_trade(exec_signal)
            if not success:
                order["status"] = OrderStatus.REJECTED.value
                return {"success": False, "error": "Portfolio execution failed"}

            return {
                "success": True,
                "order_id": order["order_id"],
                "execution_price": execution_price,
                "commission": commission,
                "total_value": total_value,
            }

        except Exception as exc:
            order["status"] = OrderStatus.REJECTED.value
            return {"success": False, "error": str(exc)}

    def _execute_live_trade(self, order: Dict) -> Dict:
        try:
            if self.broker_name == "alpaca":
                if not self.broker_client or not self.broker_connected:
                    return {
                        "success": False,
                        "error": "Alpaca not configured. Set ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPACA_BASE_URL.",
                    }

                enable_bracket = os.getenv("ALPACA_ENABLE_BRACKET", "true").lower() == "true"
                use_bracket = (
                    enable_bracket
                    and order["action"] == "buy"
                    and order.get("stop_loss") is not None
                    and order.get("take_profit") is not None
                )

                result = self.broker_client.place_market_order(
                    symbol=order["symbol"],
                    side=order["action"],
                    qty=order["quantity"],
                    time_in_force=os.getenv("ALPACA_TIME_IN_FORCE", "day"),
                    stop_loss=order.get("stop_loss"),
                    take_profit=order.get("take_profit"),
                    use_bracket=use_bracket,
                )

                if not result.get("success") and use_bracket:
                    # Fallback to plain market order if bracket is rejected.
                    result = self.broker_client.place_market_order(
                        symbol=order["symbol"],
                        side=order["action"],
                        qty=order["quantity"],
                        time_in_force=os.getenv("ALPACA_TIME_IN_FORCE", "day"),
                        use_bracket=False,
                    )

                if result.get("success"):
                    order["status"] = OrderStatus.FILLED.value
                    order["execution_time"] = datetime.now()
                else:
                    order["status"] = OrderStatus.REJECTED.value

                return result

            return {"success": False, "error": f"Unsupported live broker: {self.broker_name}"}

        except Exception as exc:
            self.logger.error("Live trade execution failed: %s", str(exc))
            return {"success": False, "error": str(exc)}

    def _calculate_slippage(self, order: Dict) -> float:
        return self.slippage_rate if order["action"] == "buy" else -self.slippage_rate

    def _log_execution(self, signal: Dict, order: Dict, result: Dict):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "signal": signal,
            "order": order,
            "result": result,
        }

        log_dir = os.path.join(os.path.dirname(__file__), "..", "logs")
        os.makedirs(log_dir, exist_ok=True)
        log_file = os.path.join(log_dir, f"executions_{datetime.now().strftime('%Y-%m-%d')}.json")

        try:
            logs = []
            if os.path.exists(log_file):
                with open(log_file, "r", encoding="utf-8") as f:
                    logs = json.load(f)
            logs.append(entry)
            with open(log_file, "w", encoding="utf-8") as f:
                json.dump(logs, f, indent=2, default=str)
        except Exception as exc:
            self.logger.error("Error writing execution log: %s", str(exc))

    def get_order_status(self, order_id: str) -> Dict:
        if self.trading_mode == "paper":
            return self.paper_orders.get(order_id, {"error": "Order not found"})
        return {"error": "Use broker dashboard for live order status"}

    def get_execution_statistics(self) -> Dict:
        if self.trading_mode != "paper":
            return {"error": "Live stats not aggregated locally"}

        orders = list(self.paper_orders.values())
        if not orders:
            return {}

        filled = [o for o in orders if o["status"] == OrderStatus.FILLED.value]
        return {
            "total_orders": len(orders),
            "filled_orders": len(filled),
            "fill_rate": len(filled) / len(orders),
            "total_volume": sum(o.get("total_value", 0) for o in filled),
        }

