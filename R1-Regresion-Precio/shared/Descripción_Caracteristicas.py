"""
descripcion_features_btc.py
Descripción detallada de cada feature calculado sobre datos históricos de BTC-USD.
Fuente: shared/features.py  |  calcular_indicadores()
"""

DESCRIPCION_FEATURES = {

    # ── Osciladores de momentum ────────────────────────────────────────────────

    "rsi": (
        "Relative Strength Index (período 14). "
        "Mide la velocidad y magnitud de los movimientos de precio en una escala de 0 a 100. "
        "Valores por encima de 70 sugieren sobrecompra; por debajo de 30, sobreventa. "
        "Se calcula como 100 - 100/(1 + RS), donde RS es la razón entre el promedio "
        "exponencial de ganancias y pérdidas de los últimos 14 días."
    ),

    "rsi_normalizado": (
        "RSI recentrado a cero y escalado a [-1, 1] mediante (RSI - 50) / 50. "
        "Facilita la convergencia de modelos de ML al eliminar el offset de 50 "
        "y normalizar el rango original [0, 100]."
    ),

    "stoch_k": (
        "Línea %K del oscilador estocástico (período 14). "
        "Mide la posición del precio de cierre relativa al rango High-Low de los "
        "últimos 14 días: 100 * (Close - Low_14) / (High_14 - Low_14). "
        "Escala de 0 a 100; valores extremos indican posible agotamiento de tendencia."
    ),

    "stoch_d": (
        "Línea %D del oscilador estocástico: media móvil simple de 3 períodos de %K. "
        "Actúa como señal suavizada de %K. "
        "Los cruces entre %K y %D se usan como señales de entrada/salida."
    ),

    # ── MACD ──────────────────────────────────────────────────────────────────

    "macd": (
        "Moving Average Convergence Divergence. "
        "Diferencia entre la EMA de 12 períodos y la EMA de 26 períodos del precio de cierre. "
        "Valores positivos indican que la tendencia de corto plazo supera a la de largo plazo."
    ),

    "macd_signal": (
        "Línea de señal del MACD: EMA de 9 períodos aplicada sobre la línea MACD. "
        "Se usa para detectar cruces con el MACD que anticipan cambios de tendencia."
    ),

    "macd_hist": (
        "Histograma MACD: diferencia entre la línea MACD y su señal (macd - macd_signal). "
        "La magnitud indica la fuerza del impulso; el cambio de signo señala un cruce "
        "entre ambas líneas."
    ),

    # ── Medias móviles ─────────────────────────────────────────────────────────

    "ema_12": (
        "Media móvil exponencial de 12 períodos del precio de cierre. "
        "Pondera más los precios recientes; captura tendencias de corto plazo. "
        "Componente intermedio del cálculo del MACD."
    ),

    "ema_26": (
        "Media móvil exponencial de 26 períodos del precio de cierre. "
        "Tendencia de medio plazo. "
        "Componente de largo plazo del cálculo del MACD."
    ),

    "sma_20": (
        "Media móvil simple de 20 períodos del precio de cierre. "
        "Aproxima el precio promedio del último mes de trading. "
        "Base de las Bandas de Bollinger y referencia dinámica de soporte/resistencia."
    ),

    "sma_50": (
        "Media móvil simple de 50 períodos del precio de cierre. "
        "Tendencia de medio-largo plazo (~2 meses). "
        "Los cruces del precio con esta media son señales técnicas ampliamente seguidas."
    ),

    # ── Bandas de Bollinger ────────────────────────────────────────────────────

    "bb_upper": (
        "Banda superior de Bollinger: SMA_20 + 2 desviaciones estándar móviles (20 días). "
        "Funciona como resistencia dinámica; precios cercanos a esta banda pueden indicar "
        "sobrecompra en contextos de baja volatilidad."
    ),

    "bb_lower": (
        "Banda inferior de Bollinger: SMA_20 - 2 desviaciones estándar móviles (20 días). "
        "Funciona como soporte dinámico; precios cercanos pueden indicar sobreventa."
    ),

    "bb_width": (
        "Ancho de las Bandas de Bollinger normalizado: (bb_upper - bb_lower) / SMA_20. "
        "Mide la volatilidad relativa del mercado. "
        "Valores bajos ('squeeze') suelen preceder movimientos bruscos de precio."
    ),

    # ── Volatilidad y riesgo ───────────────────────────────────────────────────

    "atr": (
        "Average True Range de 14 períodos (suavizado con EMA). "
        "Mide la volatilidad absoluta diaria del mercado como el promedio del rango "
        "verdadero (max entre High-Low, |High-Close_prev|, |Low-Close_prev|). "
        "No indica dirección; sirve para dimensionar stops y posiciones."
    ),

    "volatilidad_20d": (
        "Volatilidad histórica de 20 días: desviación estándar de los log-retornos "
        "diarios en una ventana móvil de 20 períodos. "
        "Expresada en unidades de log-retorno diario; anualizable multiplicando por √252."
    ),

    # ── Retornos ───────────────────────────────────────────────────────────────

    "log_retorno": (
        "Log-retorno diario: ln(Close_t / Close_{t-1}). "
        "Aproxima el retorno porcentual y tiene propiedades estadísticas más "
        "convenientes (aditividad temporal, simetría) que el retorno aritmético."
    ),

    "retorno_1d": (
        "Retorno aritmético de 1 día: (Close_t - Close_{t-1}) / Close_{t-1}. "
        "Cambio porcentual en el precio de cierre respecto al día anterior."
    ),

    "retorno_5d": (
        "Retorno aritmético acumulado de 5 días (≈ 1 semana de trading). "
        "(Close_t - Close_{t-5}) / Close_{t-5}."
    ),

    "retorno_20d": (
        "Retorno aritmético acumulado de 20 días (≈ 1 mes de trading). "
        "(Close_t - Close_{t-20}) / Close_{t-20}."
    ),

    # ── Volumen ────────────────────────────────────────────────────────────────

    "obv": (
        "On-Balance Volume. "
        "Suma acumulativa del volumen diario ponderado por la dirección del precio: "
        "+Volume si Close sube, -Volume si baja. "
        "Detecta divergencias entre precio y flujo de volumen (presión compradora/vendedora)."
    ),

    "vol_ratio": (
        "Ratio de volumen relativo: Volume_t / SMA_20(Volume). "
        "Valores > 1 indican actividad inusualmente alta respecto al promedio mensual, "
        "lo que suele asociarse con movimientos significativos o noticias relevantes."
    ),

    # ── Features de rango y estructura de velas ───────────────────────────────

    "rango_hl": (
        "Rango High-Low normalizado por el cierre: (High - Low) / Close. "
        "Mide la amplitud intradiaria relativa. "
        "Valores altos indican mayor incertidumbre o volatilidad intradía."
    ),

    "rango_co": (
        "Cuerpo de la vela normalizado: (Close - Open) / Open. "
        "Positivo en velas alcistas, negativo en bajistas. "
        "La magnitud refleja la convicción del movimiento durante la sesión."
    ),

    # ── Posición relativa del precio ───────────────────────────────────────────

    "precio_vs_sma20": (
        "Distancia porcentual del precio de cierre respecto a la SMA_20: "
        "Close / SMA_20 - 1. "
        "Positivo cuando el precio está por encima de la media; negativo cuando está por debajo. "
        "Indica cuánto se ha desviado el precio de su tendencia mensual."
    ),

    "precio_vs_sma50": (
        "Distancia porcentual del precio de cierre respecto a la SMA_50: "
        "Close / SMA_50 - 1. "
        "Similar a precio_vs_sma20 pero respecto a la tendencia de medio-largo plazo."
    ),

    "ema_ratio": (
        "Ratio entre EMA_12 y EMA_26, normalizado: EMA_12 / EMA_26 - 1. "
        "Versión normalizada del MACD; expresa la divergencia entre tendencias "
        "de corto y largo plazo como fracción de la EMA lenta. "
        "Positivo cuando la tendencia corta supera a la larga."
    ),
}


if __name__ == "__main__":
    print(f"Total de features descritos: {len(DESCRIPCION_FEATURES)}\n")
    for nombre, descripcion in DESCRIPCION_FEATURES.items():
        print(f"{'─' * 60}")
        print(f"  {nombre}")
        print(f"{'─' * 60}")
        print(f"  {descripcion}\n")
