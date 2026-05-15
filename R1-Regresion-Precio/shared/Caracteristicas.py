"""
shared/features.py
Calcula indicadores técnicos y prepara targets para modelos de ML.
"""

import numpy as np
import pandas as pd


# ── Lista de columnas que usan los modelos como features ──────────────────────
COLUMNAS_FEATURES = [
    "rsi",
    "macd",
    "macd_signal",
    "macd_hist",
    "bb_upper",
    "bb_lower",
    "bb_width",
    "atr",
    "ema_12",
    "ema_26",
    "sma_20",
    "sma_50",
    "retorno_1d",
    "retorno_5d",
    "retorno_20d",
    "volatilidad_20d",
    "obv",
    "stoch_k",
    "stoch_d",
    "log_retorno",
    "rango_hl",
    "rango_co",
    "vol_ratio",
    "precio_vs_sma20",
    "precio_vs_sma50",
    "ema_ratio",
    "rsi_normalizado",
]


# ── Funciones auxiliares ───────────────────────────────────────────────────────

def _ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


def _rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(span=period, adjust=False).mean()
    avg_loss = loss.ewm(span=period, adjust=False).mean()
    rs = avg_gain / (avg_loss + 1e-8)
    return 100 - (100 / (1 + rs))


def _atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    tr = pd.concat([
        high - low,
        (high - close.shift(1)).abs(),
        (low - close.shift(1)).abs(),
    ], axis=1).max(axis=1)
    return tr.ewm(span=period, adjust=False).mean()


def _obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    direction = np.sign(close.diff()).fillna(0)
    return (direction * volume).cumsum()


def _stochastic(high: pd.Series, low: pd.Series, close: pd.Series,
                k_period: int = 14, d_period: int = 3):
    low_min = low.rolling(k_period).min()
    high_max = high.rolling(k_period).max()
    k = 100 * (close - low_min) / (high_max - low_min + 1e-8)
    d = k.rolling(d_period).mean()
    return k, d


# ── Función principal ──────────────────────────────────────────────────────────

def calcular_indicadores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Recibe un DataFrame con columnas [Open, High, Low, Close, Volume]
    y agrega todos los indicadores técnicos usados como features.
    """
    df = df.copy()
    close = df["Close"]
    high  = df["High"]
    low   = df["Low"]
    vol   = df["Volume"]

    # RSI
    df["rsi"] = _rsi(close, 14)

    # MACD
    ema12 = _ema(close, 12)
    ema26 = _ema(close, 26)
    df["ema_12"]      = ema12
    df["ema_26"]      = ema26
    df["macd"]        = ema12 - ema26
    df["macd_signal"] = _ema(df["macd"], 9)
    df["macd_hist"]   = df["macd"] - df["macd_signal"]

    # Bandas de Bollinger (SMA 20 ± 2σ)
    sma20 = close.rolling(20).mean()
    std20 = close.rolling(20).std()
    df["sma_20"]   = sma20
    df["bb_upper"] = sma20 + 2 * std20
    df["bb_lower"] = sma20 - 2 * std20
    df["bb_width"] = (df["bb_upper"] - df["bb_lower"]) / (sma20 + 1e-8)

    # SMA 50
    df["sma_50"] = close.rolling(50).mean()

    # ATR
    df["atr"] = _atr(high, low, close, 14)

    # Retornos
    df["retorno_1d"]  = close.pct_change(1)
    df["retorno_5d"]  = close.pct_change(5)
    df["retorno_20d"] = close.pct_change(20)

    # Volatilidad histórica (std de log-retornos a 20 días)
    if "log_retorno" not in df.columns:
        df["log_retorno"] = np.log(close / close.shift(1))
    df["volatilidad_20d"] = df["log_retorno"].rolling(20).std()

    # OBV
    df["obv"] = _obv(close, vol)

    # Estocástico K y D
    df["stoch_k"], df["stoch_d"] = _stochastic(high, low, close)

    # Features adicionales
    df["rango_hl"]       = (high - low) / (close + 1e-8)
    df["rango_co"]       = (close - df["Open"]) / (df["Open"] + 1e-8)
    df["vol_ratio"]      = vol / (vol.rolling(20).mean() + 1e-8)
    df["precio_vs_sma20"] = close / (sma20 + 1e-8) - 1
    df["precio_vs_sma50"] = close / (df["sma_50"] + 1e-8) - 1
    df["ema_ratio"]       = ema12 / (ema26 + 1e-8) - 1
    df["rsi_normalizado"] = (df["rsi"] - 50) / 50

    return df


# ── Targets ────────────────────────────────────────────────────────────────────

def crear_target_precio(df: pd.DataFrame, horizonte: int = 1) -> pd.Series:
    """Precio de cierre en t+horizonte."""
    return df["Close"].shift(-horizonte).rename(f"target_precio_h{horizonte}")


def crear_target_log_retorno(df: pd.DataFrame, horizonte: int = 1) -> pd.Series:
    """Log-retorno entre t y t+horizonte."""
    return np.log(
        df["Close"].shift(-horizonte) / df["Close"]
    ).rename(f"target_logret_h{horizonte}")


# ── Split temporal ─────────────────────────────────────────────────────────────

def split_temporal(df: pd.DataFrame, fecha_corte: str):
    """
    Divide el DataFrame en train / test por fecha.
    No hace shuffle — respeta el orden temporal.

    Retorna: (df_train, df_test)
    """
    fecha = pd.Timestamp(fecha_corte)
    df_train = df[df.index < fecha].copy()
    df_test  = df[df.index >= fecha].copy()
    return df_train, df_test
