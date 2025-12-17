import sqlite3
import pandas as pd
import sys
from analytics.resampler import load_ticks

def log(msg):
    print(msg, flush=True)

log("--- Inspecting DB ---")
conn = sqlite3.connect("data/market.db")
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
log(f"Tables: {tables}")

symbol = None
if tables and ('ticks',) in tables:
    cursor.execute("SELECT DISTINCT symbol FROM ticks LIMIT 1")
    sym = cursor.fetchone()
    if sym:
        symbol = sym[0]
        log(f"Found symbol: {symbol}")
        
    cursor.execute("SELECT timestamp FROM ticks LIMIT 5")
    rows = cursor.fetchall()
    log("Sample timestamps:")
    for row in rows:
        log(f"'{row[0]}'") # Quote it to see whitespace
conn.close()

if symbol:
    log("\n--- Attempting load_ticks ---")
    try:
        df = load_ticks(symbol)
        log("Success!")
        log(str(df.head()))
    except Exception as e:
        log(f"Caught exception: {e}")
        import traceback
        traceback.print_exc()
else:
    log("No symbol found to test load_ticks")
