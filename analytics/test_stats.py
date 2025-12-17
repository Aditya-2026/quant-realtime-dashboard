import pandas as pd
import pytest
from analytics.stats import compute_live_tick_stats

def test_compute_live_tick_stats_empty():
    df = pd.DataFrame(columns=["price"])
    stats = compute_live_tick_stats(df)
    assert stats["last_price"] is None
    assert stats["tick_volatility"] is None

def test_compute_live_tick_stats_basic():
    data = {
        "price": [100, 101, 102, 101, 100]
    }
    df = pd.DataFrame(data)
    
    stats = compute_live_tick_stats(df, window=3)
    
    assert stats["last_price"] == 100
    assert stats["last_return_%"] == pytest.approx((100/101 - 1) * 100)
    assert stats["tick_volatility"] is not None
    # Volatility of last 3 returns: 101->102, 102->101, 101->100
    # Returns: ~0.0099, ~-0.0098, ~-0.0099
    
def test_compute_live_tick_stats_not_enough_data():
    data = {"price": [100, 101]}
    df = pd.DataFrame(data)
    stats = compute_live_tick_stats(df, window=5)
    
    assert stats["last_price"] == 101
    assert pd.isna(stats["tick_volatility"])  # Window > data length
