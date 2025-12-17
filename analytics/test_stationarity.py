from analytics.resampler import load_ticks, resample_ticks
from analytics.regression import compute_hedge_ratio
from analytics.spread import compute_spread
from analytics.stationarity import adf_test

btc_ticks = load_ticks("BTCUSDT")
eth_ticks = load_ticks("ETHUSDT")

btc = resample_ticks(btc_ticks, "1min")
eth = resample_ticks(eth_ticks, "1min")

df = btc[["close"]].join(
    eth[["close"]],
    lsuffix="_btc",
    rsuffix="_eth"
).dropna()

beta = compute_hedge_ratio(df["close_btc"], df["close_eth"])
spread = compute_spread(df["close_btc"], df["close_eth"], beta)

result = adf_test(spread)

print("ADF Statistic:", result["adf_stat"])
print("p-value:", result["p_value"])
print("Stationary:", result["stationary"])
