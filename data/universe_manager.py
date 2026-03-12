"""
Universe manager for broad symbol coverage.
"""

from __future__ import annotations

import os
from typing import List


class UniverseManager:
    def __init__(self, universe_file: str | None = None):
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        default_file = os.path.join(project_root, "data", "universe", "tickers.txt")
        self.universe_file = universe_file or os.getenv("UNIVERSE_FILE", default_file)

    def load_symbols(self, default_symbols: List[str] | None = None) -> List[str]:
        symbols = []
        if default_symbols:
            symbols.extend(default_symbols)

        if os.path.exists(self.universe_file):
            with open(self.universe_file, "r", encoding="utf-8") as f:
                for line in f:
                    token = line.strip()
                    if not token or token.startswith("#"):
                        continue
                    symbols.append(token.upper())

        # Deduplicate while preserving order.
        seen = set()
        deduped = []
        for s in symbols:
            if s not in seen:
                deduped.append(s)
                seen.add(s)

        max_symbols = int(os.getenv("MAX_SYMBOLS", "0"))
        if max_symbols > 0:
            return deduped[:max_symbols]
        return deduped
