from analytics.resampler import load_ticks, resample_ticks
from analytics.regression import compute_hedge_ratio
from analytics.spread import compute_spread

# Load ticks
btc_ticks = load_ticks("BTCUSDT")
eth_ticks = load_ticks("ETHUSDT")

# Resample to 1-minute candles
btc_candles = resample_ticks(btc_ticks, "1min")
eth_candles = resample_ticks(eth_ticks, "1min")

# Align
df = btc_candles[["close"]].join(
    eth_candles[["close"]],
    lsuffix="_btc",
    rsuffix="_eth"
).dropna()

# Hedge ratio
beta = compute_hedge_ratio(df["close_btc"], df["close_eth"])

# Spread
spread = compute_spread(
    df["close_btc"],
    df["close_eth"],
    beta
)

print("Hedge Ratio:", beta)
print("\nLast 5 spread values:")
print(spread.tail())
