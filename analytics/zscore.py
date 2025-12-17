def compute_zscore(spread, window=20):
    """
    Rolling z-score of spread
    """
    mean = spread.rolling(window).mean()
    std = spread.rolling(window).std()

    zscore = (spread - mean) / std
    zscore.name = "zscore"
    return zscore
