import pandas as pd


def compute_price_stats(candles):
    """
    candles: OHLCV DataFrame
    """

    if candles.empty:
        return {
            "last_price": 0.0,
            "mean_price": 0.0,
            "volatility": 0.0,
            "last_return_%": 0.0,
            "total_volume": 0.0
        }

    close = candles["close"]
    returns = close.pct_change()

    stats = {
        "last_price": close.iloc[-1],
        "mean_price": close.mean(),
        "volatility": returns.std(),
        "last_return_%": returns.iloc[-1] * 100 if not pd.isna(returns.iloc[-1]) else None,
        "total_volume": candles["volume"].sum()
    }

    return stats


def compute_live_tick_stats(ticks_df, window=100):
    """
    Compute stats based on raw ticks for lower latency.
    ticks_df: DataFrame with 'price' column.
    """
    if ticks_df.empty:
        return {
            "last_price": None,
            "mean_price": None,
            "tick_volatility": None,
            "last_return_%": None
        }

    prices = ticks_df["price"]
    returns = prices.pct_change()

    # Rolling volatility on tick returns
    volatility = returns.rolling(window).std().iloc[-1]

    stats = {
        "last_price": prices.iloc[-1],
        "mean_price": prices.mean(),  # Mean of the loaded ticks
        "tick_volatility": volatility,
        "last_return_%": returns.iloc[-1] * 100 if not pd.isna(returns.iloc[-1]) else 0.0
    }

    return stats
