"""
Explain significant price moves with simple feature attribution.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor


@dataclass
class MarketExplanation:
    summary: str
    top_drivers: Dict[str, float]


class MarketExplainer:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=120, random_state=42)

    def explain(self, frame: pd.DataFrame, news_score: float = 0.0) -> MarketExplanation:
        if frame.empty or len(frame) < 80:
            return MarketExplanation(
                summary="Zu wenig Daten fuer eine belastbare Ursachenanalyse.",
                top_drivers={},
            )

        df = frame.copy()
        df["ret_1d"] = df["close"].pct_change(1)
        df["ret_5d"] = df["close"].pct_change(5)
        df["vol_10"] = df["close"].pct_change().rolling(10).std()
        df["range"] = (df["high"] - df["low"]) / df["close"].replace(0, np.nan)
        df["vol_chg"] = df["volume"].pct_change().replace([np.inf, -np.inf], np.nan)
        df["news_score"] = news_score
        df["target"] = df["close"].pct_change().shift(-1)

        features = ["ret_1d", "ret_5d", "vol_10", "range", "vol_chg", "news_score"]
        train = df.dropna(subset=features + ["target"])
        if len(train) < 50:
            return MarketExplanation(
                summary="Nicht genügend aufbereitete Daten für ein Modell.",
                top_drivers={},
            )

        x = train[features]
        y = train["target"]
        self.model.fit(x, y)

        importance = dict(zip(features, self.model.feature_importances_))
        top = dict(sorted(importance.items(), key=lambda kv: kv[1], reverse=True)[:3])

        parts = [f"{k}: {v:.2f}" for k, v in top.items()]
        summary = "Wahrscheinliche Kurstreiber: " + ", ".join(parts)
        return MarketExplanation(summary=summary, top_drivers=top)

