"""
Alpaca broker client for live order execution.
"""

from __future__ import annotations

import os
from typing import Dict

import requests


class AlpacaBroker:
    def __init__(self):
        self.api_key = os.getenv("ALPACA_API_KEY", "").strip()
        self.secret_key = os.getenv("ALPACA_SECRET_KEY", "").strip()
        self.base_url = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets").strip().rstrip("/")

    @property
    def is_configured(self) -> bool:
        return bool(self.api_key and self.secret_key and self.base_url)

    def place_market_order(
        self,
        symbol: str,
        side: str,
        qty: float,
        time_in_force: str = "day",
        stop_loss: float = None,
        take_profit: float = None,
        use_bracket: bool = False,
    ) -> Dict:
        if not self.is_configured:
            return {"success": False, "error": "Alpaca API keys/base URL are not configured"}

        if qty <= 0:
            return {"success": False, "error": "Quantity must be > 0"}

        url = f"{self.base_url}/v2/orders"
        headers = {
            "APCA-API-KEY-ID": self.api_key,
            "APCA-API-SECRET-KEY": self.secret_key,
            "Content-Type": "application/json",
        }
        payload = {
            "symbol": symbol,
            "side": side,
            "type": "market",
            "time_in_force": time_in_force,
            "qty": round(float(qty), 4),
        }

        # Use bracket only for long entries (buy).
        if use_bracket and side == "buy" and stop_loss and take_profit:
            stop_loss = float(stop_loss)
            take_profit = float(take_profit)

            if stop_loss <= 0 or take_profit <= 0:
                return {"success": False, "error": "stop_loss and take_profit must be > 0 for bracket orders"}
            if stop_loss >= take_profit:
                return {
                    "success": False,
                    "error": "Invalid bracket: stop_loss must be below take_profit for buy orders",
                }

            payload["order_class"] = "bracket"
            payload["take_profit"] = {"limit_price": round(take_profit, 2)}
            payload["stop_loss"] = {"stop_price": round(stop_loss, 2)}

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=20)
            data = response.json() if response.content else {}
            if response.status_code >= 300:
                return {"success": False, "error": data.get("message", response.text), "raw": data}

            return {
                "success": True,
                "order_id": data.get("id"),
                "status": data.get("status"),
                "filled_avg_price": data.get("filled_avg_price"),
                "order_class": data.get("order_class"),
                "raw": data,
            }
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def get_account(self) -> Dict:
        if not self.is_configured:
            return {"success": False, "error": "Alpaca API keys/base URL are not configured"}

        url = f"{self.base_url}/v2/account"
        headers = {
            "APCA-API-KEY-ID": self.api_key,
            "APCA-API-SECRET-KEY": self.secret_key,
        }
        try:
            response = requests.get(url, headers=headers, timeout=20)
            data = response.json() if response.content else {}
            if response.status_code >= 300:
                return {"success": False, "error": data.get("message", response.text), "raw": data}
            return {"success": True, "account": data}
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def get_position_qty(self, symbol: str) -> Dict:
        if not self.is_configured:
            return {"success": False, "error": "Alpaca API keys/base URL are not configured"}

        url = f"{self.base_url}/v2/positions/{symbol}"
        headers = {
            "APCA-API-KEY-ID": self.api_key,
            "APCA-API-SECRET-KEY": self.secret_key,
        }
        try:
            response = requests.get(url, headers=headers, timeout=20)
            if response.status_code == 404:
                return {"success": True, "qty": 0.0}
            data = response.json() if response.content else {}
            if response.status_code >= 300:
                return {"success": False, "error": data.get("message", response.text), "raw": data}
            return {"success": True, "qty": float(data.get("qty", 0.0))}
        except Exception as exc:
            return {"success": False, "error": str(exc)}
