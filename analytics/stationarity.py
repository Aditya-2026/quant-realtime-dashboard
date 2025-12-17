from statsmodels.tsa.stattools import adfuller


def adf_test(series):
    """
    Performs Augmented Dickey-Fuller test
    """
    series = series.dropna()

    if len(series) < 20:
        return {
            "adf_stat": None,
            "p_value": None,
            "stationary": False
        }

    result = adfuller(series)

    adf_stat = result[0]
    p_value = result[1]

    return {
        "adf_stat": adf_stat,
        "p_value": p_value,
        "stationary": p_value < 0.05
    }
