import requests
import pandas as pd
import streamlit as st

@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_top_liquid_pairs(min_volume_usdt=10000000, limit=15):
    """
    Fetches top USDT pairs by 24h volume from Binance.
    Returns a list of symbols.
    """
    try:
        url = "https://api.binance.com/api/v3/ticker/24hr"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        # Convert to DF
        df = pd.DataFrame(data)
        df["quoteVolume"] = pd.to_numeric(df["quoteVolume"])
        df["symbol"] = df["symbol"].astype(str)
        
        # Filter USDT pairs only (excluding leveraged tokens like UP/DOWN usually)
        df = df[df["symbol"].str.endswith("USDT")]
        
        # Filter by liquidity
        df = df[df["quoteVolume"] > min_volume_usdt]
        
        # Sort by Volume Descending
        df = df.sort_values("quoteVolume", ascending=False)
        
        top_symbols = df["symbol"].head(limit).tolist()
        return top_symbols
        
    except Exception as e:
        print(f"Error fetching top pairs: {e}")
        return ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"] # Fallback

@st.cache_data(ttl=600)  # Cache matrix for 10 minutes
def get_correlation_matrix(symbols):
    """
    Fetches historical klines for the list of symbols and returns correlation matrix.
    """
    price_data = {}
    
    base_url = "https://api.binance.com/api/v3/klines"
    
    valid_symbols = []
    
    for sym in symbols:
        try:
            params = {
                "symbol": sym,
                "interval": "1h",  # 1 hour candles
                "limit": 168       # 7 days * 24h
            }
            resp = requests.get(base_url, params=params, timeout=5)
            data = resp.json()
            
            # format: [timestamp, open, high, low, close, ...]
            # We only need Close
            closes = [float(x[4]) for x in data]
            
            if len(closes) > 100:
                price_data[sym] = closes
                valid_symbols.append(sym)
                
        except Exception as e:
            print(f"Error fetching {sym}: {e}")
            continue
            
    # Create DF
    # We must ensure lengths match or pad
    # Simplest way: Dict to DataFrame (pandas aligns index if we had dates, but simple list works if synced)
    # Binance returns latest first or last? it returns ascending time.
    # So lists should be aligned by 'limit'.
    
    # Truncate to min length to be safe
    if not price_data:
        return pd.DataFrame()

    min_len = min(len(v) for v in price_data.values())
    truncated_data = {k: v[-min_len:] for k, v in price_data.items()}
    
    df = pd.DataFrame(truncated_data)
    
    return df.corr()

def validate_pair_correlation(sym1, sym2):
    """
    Quick check for specific pair correlation.
    """
    matrix = get_correlation_matrix([sym1, sym2])
    if matrix.empty:
        return 0.0
    return matrix.loc[sym1, sym2]
