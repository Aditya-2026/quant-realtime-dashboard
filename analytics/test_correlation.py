from analytics.resampler import load_ticks, resample_ticks
from analytics.correlation import rolling_correlation

btc_ticks = load_ticks("BTCUSDT")
eth_ticks = load_ticks("ETHUSDT")

btc = resample_ticks(btc_ticks, "1min")
eth = resample_ticks(eth_ticks, "1min")

df = btc[["close"]].join(
    eth[["close"]],
    lsuffix="_btc",
    rsuffix="_eth"
).dropna()

corr = rolling_correlation(
    df["close_btc"],
    df["close_eth"],
    window=20
)

print("Last rolling correlation values:")
print(corr.tail())
