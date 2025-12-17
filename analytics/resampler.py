import pandas as pd
import sqlite3

DB_NAME = "data/market.db"


def load_ticks(symbol):
    conn = sqlite3.connect(DB_NAME, timeout=30.0)
    
    # Calculate cutoff time (24 hours ago)
    cutoff_time = (pd.Timestamp.now() - pd.Timedelta(days=1)).isoformat()
    
    query = """
    SELECT timestamp, price, qty
    FROM ticks
    WHERE symbol = ? AND timestamp >= ?
    ORDER BY timestamp ASC
    """
    
    df = pd.read_sql(query, conn, params=(symbol, cutoff_time))
    conn.close()

    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"], format="mixed")
        df.set_index("timestamp", inplace=True)
    else:
        # Return empty dataframe with correct columns if no data found
        df = pd.DataFrame(columns=["price", "qty"])
        df.index.name = "timestamp"

    return df


def resample_ticks(df, timeframe):
    ohlcv = df["price"].resample(timeframe).ohlc()
    volume = df["qty"].resample(timeframe).sum()

    ohlcv["volume"] = volume
    return ohlcv.dropna()
