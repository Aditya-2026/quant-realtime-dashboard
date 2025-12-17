from analytics.resampler import load_ticks, resample_ticks

df = load_ticks("BTCUSDT")

candles_1s = resample_ticks(df, "1S")
candles_1m = resample_ticks(df, "1T")

print("1s candles:")
print(candles_1s.tail())

print("\n1m candles:")
print(candles_1m.tail())
