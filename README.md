# 📊 Real-Time Quant Analytics Dashboard

A full-stack real-time quantitative analytics application that ingests live cryptocurrency tick data, performs statistical arbitrage analysis, and provides an interactive trader-focused dashboard.

This project demonstrates end-to-end system design — from real-time market data ingestion to quantitative modeling and live visualization — similar to tools used in professional quantitative trading environments.

## 🚀 Key Capabilities

### 📡 Real-Time Data Pipeline
- **Live WebSocket Ingestion**: Streams live trade data from Binance WebSocket for multiple symbols (BTC, ETH).
- **Efficient Buffering & Storage**:
  - High-frequency ticks buffered in memory.
  - Persisted to SQLite for reliability and replay.
- **Dynamic Resampling**: Converts tick data into OHLCV candles at:
  - 1 second
  - 1 minute
  - 5 minutes

### 🧠 Quantitative Analytics Engine
- **Statistical Arbitrage Core**:
  - **Hedge Ratio ($\beta$)**: Computed dynamically using Ordinary Least Squares (OLS) regression.
  - **Spread Construction**: Market-neutral spread between asset pairs.
  - **Z-Score Signal**: Rolling normalization of spread to identify mean-reversion opportunities.
- **Validation & Risk Controls**:
  - **ADF Stationarity Test**: Ensures spread is mean-reverting before enabling trading logic.
  - **Rolling Correlation**: Detects regime breakdowns between asset pairs.
  - **Risk Guard**: Automatically flags low-correlation or unstable regimes.

### 🖥️ Interactive Dashboard (Streamlit)
- **Live Price Charts**: BTC and ETH displayed independently for clarity.
- **Spread & Z-Score Visualization**: Real-time statistical signals.
- **Statistical Summary Panel**: Mean, volatility, returns, volume.
- **Alerts System**:
  - Z-score threshold alerts (±2).
  - Correlation breakdown warnings.
- **Data Export**: Download processed analytics (prices, spread, z-score) as CSV.

---

## 🏗️ System Architecture

![alt text](image.png)

## 🛠️ Setup & Usage

### 1️⃣ Prerequisites
- Python 3.9+
- pip

### 2️⃣ Installation
```bash
git clone <repo-url>
cd quant-realtime-dashboard
pip install -r requirements.txt
```

### 3️⃣ Running the Application

**✅ Method A — Single Command (Recommended)**

Runs ingestion and dashboard together:
```bash
python app.py
```

**🔧 Method B — Manual Mode (Debugging)**

*Terminal 1 — Ingestion*
```bash
python -m ingestion.websocket_client
```

*Terminal 2 — Dashboard*
```bash
streamlit run frontend/dashboard.py
```

---

## 📊 Quant Methodology

### Pairs Trading Logic
We analyze two assets $Y$ (BTC) and $X$ (ETH):

**1️⃣ Hedge Ratio ($\beta$)**
Computed via OLS regression:
$$ Y = \beta X + \epsilon $$

**2️⃣ Spread Construction**
$$ Spread = Y - \beta X $$

**3️⃣ Z-Score Signal**
$$ Z = \frac{Spread - \mu_{window}}{\sigma_{window}} $$

**Trading Interpretation**
- **$Z > +2$** → Short spread
- **$Z < -2$** → Long spread
- **$Z \approx 0$** → Exit

### Risk Management
- **ADF Test**: p-value < 0.05 → spread is stationary.
- **Correlation Filter**: Trading disabled if rolling correlation < 0.3.

---

## 📦 Key Dependencies
- **streamlit**: Dashboard framework
- **pandas, numpy**: Data manipulation
- **statsmodels**: OLS & ADF tests
- **websockets**: Real-time streaming
- **plotly**: Interactive visualization
- **sqlite3**: Persistent storage

---

## 📁 Project Structure
```
├── analytics/       # Quant logic (Regression, Z-Score, Screener)
├── data/            # SQLite database (market.db)
├── frontend/        # Dashboard UI code
├── ingestion/       # WebSocket data collection
├── storage/         # Database persistence layer
├── app.py           # Unified entry point
└── requirements.txt # Python dependencies
```

## 🤖 AI Usage Transparency
This project was developed with the assistance of AI tools (ChatGPT/Claude) to accelerate development.
- **Usage**: Generating initial boilerplate for WebSocket ingestion, Streamlit UI components, and mathematical functions (OLS, ADF).
- **Refinement**: All AI-generated code was validated, refactored, and integrated into the final modular architecture by the developer.

---

## 🎯 Design Philosophy
- Modular & extensible architecture
- Clear separation of concerns
- Quant correctness over visual noise
- Trader-oriented UX

This project is designed as a prototype that can scale into a production-grade real-time analytics stack.

---

## ✅ Final Status (Evaluator Checklist)

| Requirement | Status |
| :--- | :--- |
| WebSocket ingestion | ✅ Done |
| Tick storage | ✅ Done |
| Resampling (1s/1m/5m) | ✅ Done |
| Hedge ratio (OLS) | ✅ Done |
| Spread & Z-score | ✅ Done |
| ADF & correlation | ✅ Done |
| Live dashboard | ✅ Done |
| Alerts | ✅ Done |
| Data export | ✅ Done |
