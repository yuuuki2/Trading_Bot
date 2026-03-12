"""
Indicator compatibility layer.
Uses TA-Lib when available and falls back to lightweight pandas implementations.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


try:
    import talib as _talib
    TALIB_AVAILABLE = True
except Exception:  # pragma: no cover
    _talib = None
    TALIB_AVAILABLE = False


def SMA(series: pd.Series, timeperiod: int = 20) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.SMA(series, timeperiod=timeperiod)
    return series.rolling(timeperiod).mean()


def EMA(series: pd.Series, timeperiod: int = 20) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.EMA(series, timeperiod=timeperiod)
    return series.ewm(span=timeperiod, adjust=False).mean()


def RSI(series: pd.Series, timeperiod: int = 14) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.RSI(series, timeperiod=timeperiod)
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / timeperiod, min_periods=timeperiod, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / timeperiod, min_periods=timeperiod, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def MACD(series: pd.Series, fastperiod: int = 12, slowperiod: int = 26, signalperiod: int = 9):
    if TALIB_AVAILABLE:
        return _talib.MACD(series, fastperiod=fastperiod, slowperiod=slowperiod, signalperiod=signalperiod)
    ema_fast = EMA(series, fastperiod)
    ema_slow = EMA(series, slowperiod)
    macd = ema_fast - ema_slow
    signal = macd.ewm(span=signalperiod, adjust=False).mean()
    hist = macd - signal
    return macd, signal, hist


def WILLR(high: pd.Series, low: pd.Series, close: pd.Series, timeperiod: int = 14) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.WILLR(high, low, close, timeperiod=timeperiod)
    hh = high.rolling(timeperiod).max()
    ll = low.rolling(timeperiod).min()
    return -100 * ((hh - close) / (hh - ll).replace(0, np.nan))


def CCI(high: pd.Series, low: pd.Series, close: pd.Series, timeperiod: int = 14) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.CCI(high, low, close, timeperiod=timeperiod)
    tp = (high + low + close) / 3
    sma_tp = tp.rolling(timeperiod).mean()
    md = (tp - sma_tp).abs().rolling(timeperiod).mean()
    return (tp - sma_tp) / (0.015 * md.replace(0, np.nan))


def BBANDS(series: pd.Series, timeperiod: int = 20, nbdev: float = 2.0):
    if TALIB_AVAILABLE:
        return _talib.BBANDS(series, timeperiod=timeperiod, nbdevup=nbdev, nbdevdn=nbdev)
    mid = series.rolling(timeperiod).mean()
    std = series.rolling(timeperiod).std()
    upper = mid + nbdev * std
    lower = mid - nbdev * std
    return upper, mid, lower


def ATR(high: pd.Series, low: pd.Series, close: pd.Series, timeperiod: int = 14) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.ATR(high, low, close, timeperiod=timeperiod)
    prev_close = close.shift(1)
    tr = pd.concat(
        [(high - low), (high - prev_close).abs(), (low - prev_close).abs()],
        axis=1,
    ).max(axis=1)
    return tr.rolling(timeperiod).mean()


def OBV(close: pd.Series, volume: pd.Series) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.OBV(close, volume)
    direction = np.sign(close.diff()).fillna(0)
    return (direction * volume).cumsum()


def AD(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.AD(high, low, close, volume)
    clv = ((close - low) - (high - close)) / (high - low).replace(0, np.nan)
    clv = clv.fillna(0)
    return (clv * volume).cumsum()


def CDLDOJI(open_: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.CDLDOJI(open_, high, low, close)
    body = (close - open_).abs()
    candle = (high - low).replace(0, np.nan)
    return (body / candle < 0.1).astype(int) * 100


def CDLHAMMER(open_: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.CDLHAMMER(open_, high, low, close)
    body = (close - open_).abs()
    lower_shadow = np.minimum(open_, close) - low
    upper_shadow = high - np.maximum(open_, close)
    cond = (lower_shadow > 2 * body) & (upper_shadow < body)
    return cond.astype(int) * 100


def CDLENGULFING(open_: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    if TALIB_AVAILABLE:
        return _talib.CDLENGULFING(open_, high, low, close)
    prev_open = open_.shift(1)
    prev_close = close.shift(1)
    bull = (close > open_) & (prev_close < prev_open) & (close >= prev_open) & (open_ <= prev_close)
    bear = (close < open_) & (prev_close > prev_open) & (open_ >= prev_close) & (close <= prev_open)
    out = pd.Series(0, index=close.index)
    out[bull] = 100
    out[bear] = -100
    return out
