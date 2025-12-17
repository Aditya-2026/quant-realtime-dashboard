def rolling_correlation(series_x, series_y, window=20):
    """
    Computes rolling correlation between two price series
    """
    corr = series_x.rolling(window).corr(series_y)
    corr.name = "rolling_corr"
    return corr
