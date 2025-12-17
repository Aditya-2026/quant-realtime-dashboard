def compute_spread(series_y, series_x, hedge_ratio):
    """
    Spread = y - beta * x
    """
    spread = series_y - hedge_ratio * series_x
    spread.name = "spread"
    return spread
