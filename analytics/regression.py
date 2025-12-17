import statsmodels.api as sm


def compute_hedge_ratio(series_y, series_x, method="OLS"):
    """
    Computes hedge ratio using OLS:
    y = beta * x + c
    """
    x = sm.add_constant(series_x, has_constant="add")
    model = sm.OLS(series_y, x).fit()

    # Access by column name (SAFE)
    hedge_ratio = model.params[series_x.name]
    return hedge_ratio
