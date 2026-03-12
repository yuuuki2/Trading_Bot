"""
Dash UI for Trading AI.
Run with: py ui/dashboard.py
"""

from __future__ import annotations

import json
import os
from datetime import datetime

from dash import Dash, Input, Output, State, dash_table, dcc, html

import sys
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

from main import TradingAISystem


app = Dash(__name__)
system = TradingAISystem()


def _read_last_execution_rows(limit: int = 50):
    logs_dir = os.path.join(PROJECT_ROOT, "logs")
    if not os.path.exists(logs_dir):
        return []

    files = sorted(
        [f for f in os.listdir(logs_dir) if f.startswith("executions_") and f.endswith(".json")],
        reverse=True,
    )
    if not files:
        return []

    path = os.path.join(logs_dir, files[0])
    try:
        with open(path, "r", encoding="utf-8") as f:
            rows = json.load(f)
        rows = rows[-limit:]
        out = []
        for r in rows:
            sig = r.get("signal", {})
            res = r.get("result", {})
            out.append(
                {
                    "timestamp": r.get("timestamp"),
                    "symbol": sig.get("symbol"),
                    "action": sig.get("action"),
                    "confidence": sig.get("confidence"),
                    "price": sig.get("price"),
                    "success": res.get("success"),
                    "error": res.get("error", ""),
                }
            )
        return out
    except Exception:
        return []


app.layout = html.Div(
    style={"maxWidth": "1200px", "margin": "24px auto", "fontFamily": "Segoe UI, sans-serif"},
    children=[
        html.H2("Trading AI Control Center"),
        html.Div(
            style={"display": "flex", "gap": "12px", "alignItems": "center", "marginBottom": "16px"},
            children=[
                html.Button("Adaptive Cycle Starten", id="run-cycle", n_clicks=0),
                dcc.Dropdown(
                    id="mode",
                    options=[
                        {"label": "Paper", "value": "paper"},
                        {"label": "Live", "value": "live"},
                    ],
                    value=system.trading_mode,
                    clearable=False,
                    style={"width": "180px"},
                ),
                html.Div(id="status", children="Bereit"),
            ],
        ),
        html.H3("Aktuelle KI-Entscheidungen"),
        dash_table.DataTable(
            id="decisions-table",
            columns=[
                {"name": "Symbol", "id": "symbol"},
                {"name": "Action", "id": "action"},
                {"name": "Confidence", "id": "confidence"},
                {"name": "Price", "id": "price"},
                {"name": "SL", "id": "stop_loss"},
                {"name": "TP", "id": "take_profit"},
                {"name": "Reasoning", "id": "reasoning"},
            ],
            data=[],
            page_size=10,
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "fontSize": 12, "whiteSpace": "normal"},
        ),
        html.H3("Portfolio"),
        html.Div(id="portfolio-metrics"),
        html.H3("Letzte Ausfuehrungen"),
        dash_table.DataTable(
            id="executions-table",
            columns=[
                {"name": "Timestamp", "id": "timestamp"},
                {"name": "Symbol", "id": "symbol"},
                {"name": "Action", "id": "action"},
                {"name": "Confidence", "id": "confidence"},
                {"name": "Price", "id": "price"},
                {"name": "Success", "id": "success"},
                {"name": "Error", "id": "error"},
            ],
            data=_read_last_execution_rows(),
            page_size=10,
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "fontSize": 12, "whiteSpace": "normal"},
        ),
    ],
)


@app.callback(
    Output("decisions-table", "data"),
    Output("portfolio-metrics", "children"),
    Output("executions-table", "data"),
    Output("status", "children"),
    Input("run-cycle", "n_clicks"),
    State("mode", "value"),
    prevent_initial_call=True,
)
def run_cycle(n_clicks, mode):
    system.trading_mode = mode
    system.execution_engine.trading_mode = mode

    decisions = system.run_adaptive_cycle()
    portfolio = system.portfolio_manager.get_portfolio_summary()
    metrics = system.portfolio_manager.get_performance_metrics()

    portfolio_panel = html.Ul(
        [
            html.Li(f"Total Value: {portfolio.get('total_value', 0):,.2f}"),
            html.Li(f"Cash: {portfolio.get('cash_balance', 0):,.2f}"),
            html.Li(f"Positions: {portfolio.get('positions_count', 0)}"),
            html.Li(f"Return %: {metrics.get('total_return_pct', 0):.2f}"),
        ]
    )

    status = f"Cycle beendet um {datetime.now().strftime('%H:%M:%S')} | Decisions: {len(decisions)}"
    return decisions, portfolio_panel, _read_last_execution_rows(), status


if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8050)

