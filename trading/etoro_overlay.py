"""
Exports final trade decisions as an eToro-friendly overlay plan (manual execution).
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Dict, List

import pandas as pd


class EtoroOverlayExporter:
    def __init__(self):
        self.out_dir = os.path.join(os.path.dirname(__file__), "..", "logs")
        os.makedirs(self.out_dir, exist_ok=True)

    def export(self, decisions: List[Dict]) -> str:
        rows = []
        for d in decisions:
            rows.append(
                {
                    "timestamp": datetime.now().isoformat(timespec="seconds"),
                    "symbol": d.get("symbol"),
                    "action": d.get("action"),
                    "confidence": d.get("confidence"),
                    "position_size": d.get("position_size"),
                    "reasoning": d.get("reasoning"),
                    "execution_note": "Manual in eToro (API not officially supported).",
                }
            )

        df = pd.DataFrame(rows)
        path = os.path.join(self.out_dir, f"etoro_overlay_{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.csv")
        df.to_csv(path, index=False)
        return path
