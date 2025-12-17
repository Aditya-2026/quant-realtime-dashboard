from analytics.resampler import load_ticks, resample_ticks
from analytics.regression import compute_hedge_ratio
from analytics.spread import compute_spread
from analytics.zscore import compute_zscore

# Load data
btc_ticks = load_ticks("BTCUSDT")
eth_ticks = load_ticks("ETHUSDT")

btc = resample_ticks(btc_ticks, "1min")
eth = resample_ticks(eth_ticks, "1min")

df = btc[["close"]].join(
    eth[["close"]],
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

# Z-score
zscore = compute_zscore(spread, window=20)

print("Last spread values:")
print(spread.tail())

print("\nLast z-score values:")
print(zscore.tail())
