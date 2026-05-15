"""
shared/data_loader.py
Descarga datos históricos de criptomonedas usando yfinance.
"""

import pandas as pd
import yfinance as yf

TICKERS = {
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
    "BNB": "BNB-USD",
    "SOL": "SOL-USD",
}

def cargar(simbolo: str, start: str = "2016-01-01", end: str = "2025-12-31") -> pd.DataFrame:
    """
    Descarga datos diarios OHLCV de una cripto desde Yahoo Finance.

    Parámetros:
        simbolo : "BTC", "ETH", etc.
        start   : fecha inicio (YYYY-MM-DD)
        end     : fecha fin    (YYYY-MM-DD)

    Retorna:
        DataFrame con columnas [Open, High, Low, Close, Volume]
        indexado por fecha.
    """
    ticker = TICKERS.get(simbolo.upper(), simbolo + "-USD")
    print(f"Descargando {ticker} desde Yahoo Finance ({start} → {end})...")

    df = yf.download(ticker, start=start, end=end, interval="1d", progress=False)

    # yfinance a veces devuelve MultiIndex en columnas — aplanarlo
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)

    df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
    df.index = pd.to_datetime(df.index)
    df = df.dropna()

    # Calcular log-retorno diario (útil para EDA)
    df["log_retorno"] = (df["Close"] / df["Close"].shift(1)).apply(lambda x: x.__class__.__mro__[0].__name__ and __import__("math").log(x) if x > 0 else float("nan"))

    import numpy as np
    df["log_retorno"] = np.log(df["Close"] / df["Close"].shift(1))

    print(f"  Shape: {df.shape} | {df.index[0].date()} → {df.index[-1].date()}")
    return df
