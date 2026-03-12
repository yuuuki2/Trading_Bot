"""
Kaggle data loader.
Supports local CSV files and modular kagglehub dataset sources.
"""

from __future__ import annotations

import glob
import json
import logging
import os
from typing import Dict, List, Optional

import pandas as pd

try:
    import kagglehub
    from kagglehub import KaggleDatasetAdapter

    KAGGLEHUB_AVAILABLE = True
except Exception:
    kagglehub = None
    KaggleDatasetAdapter = None
    KAGGLEHUB_AVAILABLE = False


class KaggleDataLoader:
    """Loads and standardizes market data from local files and KaggleHub."""

    REQUIRED_COLS = ["open", "high", "low", "close", "volume"]

    def __init__(self, base_dir: Optional[str] = None, sources_file: Optional[str] = None):
        self.logger = logging.getLogger(__name__)
        project_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
        self.kaggle_dir = base_dir or os.path.join(project_dir, "data", "kaggle")
        self.sources_file = sources_file or os.getenv(
            "KAGGLE_SOURCES_FILE", os.path.join(self.kaggle_dir, "sources.json")
        )
        self.enable_kagglehub = os.getenv("ENABLE_KAGGLEHUB", "true").lower() == "true"

    def list_files(self) -> List[str]:
        os.makedirs(self.kaggle_dir, exist_ok=True)
        return glob.glob(os.path.join(self.kaggle_dir, "*.csv"))

    def load_all(self) -> Dict[str, pd.DataFrame]:
        datasets: Dict[str, pd.DataFrame] = {}

        # 1) Local CSV files
        for csv_path in self.list_files():
            symbol = self._infer_symbol_from_name(os.path.basename(csv_path))
            try:
                df = pd.read_csv(csv_path)
                norm = self._normalize_dataframe(df)
                if not norm.empty:
                    datasets[symbol] = norm
            except Exception as exc:
                self.logger.warning("Failed loading local CSV %s: %s", csv_path, str(exc))

        # 2) Optional KaggleHub sources
        if self.enable_kagglehub:
            hub_data = self._load_from_kagglehub_sources()
            for symbol, frame in hub_data.items():
                if symbol in datasets:
                    merged = pd.concat([datasets[symbol], frame]).sort_index()
                    merged = merged[~merged.index.duplicated(keep="last")]
                    datasets[symbol] = merged
                else:
                    datasets[symbol] = frame

        return datasets

    def _load_from_kagglehub_sources(self) -> Dict[str, pd.DataFrame]:
        out: Dict[str, pd.DataFrame] = {}

        if not KAGGLEHUB_AVAILABLE:
            self.logger.info("kagglehub not installed. Skipping KaggleHub sources.")
            return out

        if not os.path.exists(self.sources_file):
            self.logger.info("No Kaggle sources config found at %s", self.sources_file)
            return out

        try:
            with open(self.sources_file, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        except Exception as exc:
            self.logger.warning("Could not parse Kaggle sources config: %s", str(exc))
            return out

        sources = cfg.get("sources", []) if isinstance(cfg, dict) else []
        for src in sources:
            try:
                dataset = src["dataset"]
                file_path = src.get("file_path", "")
                symbol = str(src.get("symbol", "")).upper().strip()
                symbol_column = src.get("symbol_column")

                load_kwargs = {}
                sql_query = src.get("sql_query")
                if sql_query:
                    load_kwargs["sql_query"] = sql_query

                pandas_kwargs = src.get("pandas_kwargs")
                if pandas_kwargs and isinstance(pandas_kwargs, dict):
                    load_kwargs["pandas_kwargs"] = pandas_kwargs

                df = kagglehub.load_dataset(
                    KaggleDatasetAdapter.PANDAS,
                    dataset,
                    file_path,
                    **load_kwargs,
                )

                if not isinstance(df, pd.DataFrame) or df.empty:
                    continue

                if symbol_column and symbol_column in df.columns:
                    for sym, sub in df.groupby(symbol_column):
                        norm = self._normalize_dataframe(sub)
                        if not norm.empty:
                            out[str(sym).upper()] = norm
                else:
                    inferred_symbol = symbol or self._infer_symbol_from_dataset(dataset, file_path)
                    norm = self._normalize_dataframe(df)
                    if not norm.empty:
                        out[inferred_symbol] = norm

            except Exception as exc:
                self.logger.warning("KaggleHub source failed (%s): %s", src, str(exc))

        return out

    def _infer_symbol_from_dataset(self, dataset: str, file_path: str) -> str:
        if file_path:
            name = os.path.basename(file_path).split(".")[0].upper()
            if name and name not in {"DATA", "PRICES", "STOCK"}:
                return name
        return dataset.split("/")[-1].replace("-", "_").upper()

    def _infer_symbol_from_name(self, filename: str) -> str:
        return filename.split(".")[0].upper()

    def _normalize_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        if df.empty:
            return pd.DataFrame()

        rename_map = {}
        for col in df.columns:
            lc = col.strip().lower()
            if lc in {"date", "datetime", "timestamp"}:
                rename_map[col] = "date"
            elif lc in {"open", "o"}:
                rename_map[col] = "open"
            elif lc in {"high", "h"}:
                rename_map[col] = "high"
            elif lc in {"low", "l"}:
                rename_map[col] = "low"
            elif lc in {"close", "adj close", "adj_close", "c"}:
                rename_map[col] = "close"
            elif lc in {"volume", "vol", "v"}:
                rename_map[col] = "volume"

        df = df.rename(columns=rename_map)

        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
            df = df.dropna(subset=["date"]).set_index("date")

        for col in self.REQUIRED_COLS:
            if col not in df.columns:
                return pd.DataFrame()

        out = df[self.REQUIRED_COLS].copy()
        out = out.apply(pd.to_numeric, errors="coerce").dropna()
        out = out.sort_index()
        return out
