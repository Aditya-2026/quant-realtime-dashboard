from analytics.resampler import load_ticks, resample_ticks
from analytics.regression import compute_hedge_ratio
from analytics.spread import compute_spread
from analytics.zscore import compute_zscore
from analytics.correlation import rolling_correlation
from alerts.alert_engine import AlertEngine

btc_ticks = load_ticks("BTCUSDT")
eth_ticks = load_ticks("ETHUSDT")

btc = resample_ticks(btc_ticks, "1min")
eth = resample_ticks(eth_ticks, "1min")

df = btc[["close"]].join(
    eth[["close"]],
    lsuffix="_btc",
    rsuffix="_eth"
).dropna()

if len(df) < 20:
    print("Not enough data for alerts yet.")
    exit()

beta = compute_hedge_ratio(df["close_btc"], df["close_eth"])
spread = compute_spread(df["close_btc"], df["close_eth"], beta)

zscore = compute_zscore(spread, window=20)
corr = rolling_correlation(df["close_btc"], df["close_eth"], window=20)

engine = AlertEngine(z_threshold=2.0, corr_threshold=0.3)

latest_ts = df.index[-1]
engine.check_alerts(
    timestamp=latest_ts,
    zscore=zscore.iloc[-1],
    correlation=corr.iloc[-1]
)
