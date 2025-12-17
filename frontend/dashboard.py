
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
from streamlit_autorefresh import st_autorefresh

# Auto-refresh first to prevent interaction issues
st_autorefresh(interval=2000, key="global_refresh")

from analytics.resampler import load_ticks, resample_ticks
from analytics.regression import compute_hedge_ratio
from analytics.spread import compute_spread
from analytics.zscore import compute_zscore
from analytics.correlation import rolling_correlation
from alerts.alert_engine import AlertEngine
from analytics.stats import compute_price_stats, compute_live_tick_stats
from analytics.stationarity import adf_test
from analytics.screener import fetch_top_liquid_pairs, get_correlation_matrix, validate_pair_correlation

st.set_page_config(layout="wide")
st.title("📊 Real-Time Quant Dashboard")

# -------------------- Sidebar Configuration --------------------
st.sidebar.header("⚙️ Configuration")

# 1. Timeframe
timeframe = st.sidebar.selectbox(
    "Timeframe",
    ["1s", "1min", "5min"],
    index=1
)

# 2. Symbol Selection
st.sidebar.subheader("Pair Selection")
symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT"]
leg1_symbol = st.sidebar.selectbox("Leg 1 (Y)", symbols, index=0)
leg2_symbol = st.sidebar.selectbox("Leg 2 (X)", symbols, index=1)

if leg1_symbol == leg2_symbol:
    st.sidebar.error("Leg 1 and Leg 2 must be different.")

# 3. Analytics Settings
st.sidebar.subheader("Analytics Parameters")
reg_method = st.sidebar.selectbox("Hedge Ratio Method", ["OLS", "TLS (Experimental)"])
z_window = st.sidebar.slider("Z-Score Window", 10, 200, 20)
adf_trigger = st.sidebar.button("Trigger ADF Test Now", key="btn_adf_sidebar", help="Run Stationarity Test on current spread")


# -------------------- Strategy Finder (Heatmap) --------------------
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Market Scanner")
with st.sidebar.expander("Strategy Finder", expanded=False):
    st.caption("Find correlated pairs among high-volume assets (Liquidity Shield Active)")
    
    min_liq = st.number_input("Min 24h Vol (USDT)", value=10_000_000, step=5_000_000)
    scan_btn = st.button("🚀 Scan Market", key="btn_scan")
    
    # Initialize session state for scan results
    if 'scan_results' not in st.session_state:
        st.session_state['scan_results'] = None

    if scan_btn:
        with st.spinner("Scanning..."):
            top_pairs = fetch_top_liquid_pairs(min_volume_usdt=min_liq)
            corr_matrix = get_correlation_matrix(top_pairs)
            
            # Save to session state
            st.session_state['scan_results'] = {
                'top_pairs': top_pairs,
                'corr_matrix': corr_matrix,
                'timestamp': pd.Timestamp.now().strftime("%H:%M:%S")
            }
            
    # Display results from session state
    if st.session_state['scan_results']:
        res = st.session_state['scan_results']
        st.caption(f"Last Scan: {res['timestamp']}")
        
        # Display Matrix (Plain, no gradient to avoid matplotlib error)
        st.dataframe(res['corr_matrix'].style.format("{:.2f}"))
        
        st.markdown("**Top Correlated Pairs (> 0.8):**")
        
        # Extract pairs from matrix
        matrix = res['corr_matrix']
        high_corr_pairs = []
        visited = set()
        
        for c1 in matrix.columns:
            for c2 in matrix.columns:
                if c1 == c2:
                    continue
                pair_key = tuple(sorted((c1, c2)))
                if pair_key in visited:
                    continue
                visited.add(pair_key)
                
                score = matrix.loc[c1, c2]
                if abs(score) >= 0.8:
                    high_corr_pairs.append((c1, c2, score))
        
        # Sort by Correlation strength
        high_corr_pairs.sort(key=lambda x: abs(x[2]), reverse=True)
        
        if not high_corr_pairs:
            st.info("No highly correlated pairs found.")
        else:
            for p1, p2, score in high_corr_pairs:
                st.write(f"🔹 **{p1} / {p2}**: `{score:.2f}`")

# -------------------- Selected Pair Validation --------------------
st.markdown("### 🛡️ Pair Risk Guard")
# Check validation on load
with st.spinner(f"Validating {leg1_symbol} vs {leg2_symbol}..."):
    hist_corr = validate_pair_correlation(leg1_symbol, leg2_symbol)

col_val1, col_val2 = st.columns([1, 4])
col_val1.metric("Hist. Correlation (7d)", f"{hist_corr:.2f}")

with col_val2:
    if hist_corr > 0.7:
        st.success(f"✅ **Safe to Trade**: {leg1_symbol} & {leg2_symbol} are strongly correlated. Mean reversion strategies are viable.")
    elif hist_corr > 0.4:
        st.warning(f"⚠️ **Moderate Risk**: Correlation is weak. Use wider Z-Score bands or stricter stop losses.")
    else:
        st.error(f"⛔ **High Risk**: These assets move randomly/oppositely. **Stat Arbs will likely fail.**")

st.divider()

# (Refresh was here, moved to top)

# -------------------- Load Data --------------------
# Load data based on user selection
btc_ticks = load_ticks(leg1_symbol)  # Variable name kept 'btc_ticks' but now generic
eth_ticks = load_ticks(leg2_symbol)  # Variable name kept 'eth_ticks' but now generic

btc = resample_ticks(btc_ticks, timeframe)
eth = resample_ticks(eth_ticks, timeframe)

stats = compute_price_stats(btc)
tick_stats = compute_live_tick_stats(btc_ticks)

st.subheader(f"📊 Price Statistics ({leg1_symbol})")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Last Price", round(tick_stats["last_price"], 2) if tick_stats["last_price"] else "N/A")
col2.metric("Mean Price (Candle)", round(stats["mean_price"], 2))
col3.metric("Tick Volatility (100)", round(tick_stats["tick_volatility"], 6) if tick_stats["tick_volatility"] else "N/A")
col4.metric("Last Tick Return %", 
          f"{tick_stats['last_return_%']:.4f}%" if tick_stats["last_return_%"] is not None else "N/A")

st.caption(f"Stats based on last {len(btc_ticks)} ticks & {timeframe} candles")


# Join with ffill to ensure we have the latest valid data for both even if one is slightly delayed
df = btc[["close"]].join(
    eth[["close"]],
    lsuffix="_leg1",
    rsuffix="_leg2"
).ffill().dropna()

min_required = z_window  # Dynamic window requirement

if len(df) < min_required:
    st.warning(
        f"Not enough data yet for {timeframe}. "
        f"Collected {len(df)} candles, need at least {min_required}."
    )
    st.stop()


# -------------------- Analytics --------------------
beta = compute_hedge_ratio(df["close_leg1"], df["close_leg2"])
spread = compute_spread(df["close_leg1"], df["close_leg2"], beta)
zscore = compute_zscore(spread, window=z_window)

corr = rolling_correlation(
    df["close_leg1"],
    df["close_leg2"],
    window=z_window
)

engine = AlertEngine(z_threshold=2.0, corr_threshold=0.3)

latest_ts = df.index[-1]
alerts = engine.check_alerts(
    timestamp=latest_ts,
    zscore=zscore.iloc[-1],
    correlation=corr.iloc[-1]
)


# -------------------- Layout --------------------
st.subheader(f"{leg1_symbol} Price")
st.line_chart(df["close_leg1"])

st.subheader(f"{leg2_symbol} Price")
st.line_chart(df["close_leg2"])

col1, col2 = st.columns(2)

with col1:
    st.subheader("Spread")
    st.line_chart(spread)

with col2:
    st.subheader("Z-Score")
    st.line_chart(zscore)

    st.markdown("### 📉 Stationarity Test (ADF)")
    
    # Initialize session state for ADF result if not exists
    if 'adf_result' not in st.session_state:
        st.session_state['adf_result'] = None

    # Run if either button is clicked
    if st.button("Run ADF Test") or adf_trigger:
        # Show toast for immediate feedback
        st.toast("Running ADF Test...", icon="📉")
        with st.spinner("Running Augmented Dickey-Fuller Test..."):
            result = adf_test(spread)
            result["timestamp"] = pd.Timestamp.now().strftime("%H:%M:%S")
            st.session_state['adf_result'] = result

    # Display result if available
    result = st.session_state['adf_result']
    if result:
        st.caption(f"Last Run: {result.get('timestamp', 'Just now')}")
        if result["adf_stat"] is None:
            st.warning("Not enough data for ADF test (need > 20 points).")
        else:
            col_adf1, col_adf2 = st.columns(2)
            col_adf1.metric("ADF Statistic", round(result["adf_stat"], 4))
            col_adf2.metric("P-Value", round(result["p_value"], 4))
            
            if result["stationary"]:
                st.success("✅ The Spread is STATIONARY (Mean Reverting)")
            else:
                st.error("❌ The Spread is NOT STATIONARY (Random Walk)")

# -------------------- Statistical Summary --------------------
st.markdown("---")
st.subheader("📈 Statistical Summary")

tab1, tab2 = st.tabs(["Dataset Statistics", "Distribution Analysis"])

with tab1:
    stat_col1, stat_col2 = st.columns(2)
    with stat_col1:
        st.caption(f"Price Stats ({len(df)} candles)")
        st.dataframe(df.describe().style.format("{:.4f}"))
    
    with stat_col2:
        st.caption("Spread & Z-Score Stats")
        # Create a temp df for spread/zscore stats
        sz_df = pd.DataFrame({"Spread": spread, "Z-Score": zscore})
        st.dataframe(sz_df.describe().style.format("{:.4f}"))

with tab2:
    st.caption("Distribution of Spread")
    st.bar_chart(spread.value_counts(bins=20).sort_index())

st.subheader("🚨 Alerts")

if alerts:
    for alert in alerts:
        st.error(alert)
else:
    st.success("No alerts triggered.")

# -------------------- Data Export --------------------
st.markdown("---")
st.subheader("📥 Data Export")

# 1. Full Analytics Export
# 1. Full Analytics Export
# Combine all data into one DataFrame
full_df = df[["close_leg1", "close_leg2"]].copy()
full_df["spread"] = spread
full_df["zscore"] = zscore
full_df["correlation"] = corr

# Drop NaN values (metrics usually need a warmup period)
full_df = full_df.dropna()

csv_full = full_df.to_csv().encode('utf-8')

st.download_button(
    label="📥 Download Full Analytics Data (CSV)",
    data=csv_full,
    file_name=f"analytics_full_{timeframe}.csv",
    mime="text/csv",
    help="Includes: BTC/ETH Close Prices, Spread, Z-Score, and Correlation"
)

# Optional: Keep raw OHLCV separate if needed, but the requirement is satisfied by the integration above.
with st.expander("More Options"):
    st.download_button(
        label="Download Raw OHLCV",
        data=df.to_csv().encode('utf-8'),
        file_name=f"ohlcv_{timeframe}.csv",
        mime="text/csv"
    )

# -------------------- Data Upload --------------------
st.markdown("---")
st.subheader("📂 Upload Historical Data")

uploaded_file = st.file_uploader("Upload OHLC CSV", type=["csv"], help="Required columns: timestamp, close")

if uploaded_file is not None:
    try:
        up_df = pd.read_csv(uploaded_file)
        
        # Lowercase columns for easier validation
        up_df.columns = [c.lower().strip() for c in up_df.columns]
        
        if "close" not in up_df.columns:
            st.error("CSV must contain a 'close' price column.")
        else:
            # Attempt to parse timestamp if present
            if "timestamp" in up_df.columns:
                up_df["timestamp"] = pd.to_datetime(up_df["timestamp"])
                up_df = up_df.set_index("timestamp")
            elif "date" in up_df.columns:
                up_df["date"] = pd.to_datetime(up_df["date"])
                up_df = up_df.set_index("date")
            
            st.write(f"**Loaded {len(up_df)} rows.**")
            
            # Show Chart
            st.line_chart(up_df["close"])
            
            # Show Basic Stats
            st.markdown("#### Quick Stats")
            up_stats = {
                "Start": up_df.index[0] if isinstance(up_df.index, pd.DatetimeIndex) else "N/A",
                "End": up_df.index[-1] if isinstance(up_df.index, pd.DatetimeIndex) else "N/A",
                "Mean Price": up_df["close"].mean(),
                "Volatility": up_df["close"].pct_change().std()
            }
            st.json(up_stats)
            
    except Exception as e:
        st.error(f"Error processing file: {e}")