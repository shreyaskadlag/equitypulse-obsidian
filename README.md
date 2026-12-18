# EquityPulse — Private-Wealth Equity Intelligence

[![Live App](https://img.shields.io/badge/Streamlit-Live_App-C8A96E?style=for-the-badge&logo=streamlit&logoColor=0D0C0A)](https://equitypulse-obsidian.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.10+-EAE2D6?style=for-the-badge&logo=python&logoColor=0D0C0A)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-7D9B76?style=for-the-badge)](#license)

**EquityPulse** is a multi-page equity research, time-series forecasting, and momentum screening web application built with **Python, Streamlit, Plotly, and Statsmodels (Auto-ARIMA)**. Styled in a custom **Deep Obsidian & Brushed Champagne Brass** interface, it covers **55+ NSE India & US equities** without requiring manual exchange suffixes (`.NS` / `.BO`).

🔗 **Live Demo:** [equitypulse-obsidian.streamlit.app](https://equitypulse-obsidian.streamlit.app/)

---

## Key Features

### 1. Forecast Lab (`pages/1_Forecast_Lab.py`)
* **Smart Search:** Search stocks by company name or partial symbol (`jio`, `tcs`, `reliance`, `apple`) without typing `.NS` or `.BO`.
* **Log-Return Auto-ARIMA Forecasting:** Projects **7D to 90D** target prices with **95% confidence bands**, AIC/BIC order selection, and CSV export.
* **Actionable Trade Card:** Computes a composite **EquityPulse Score (0–100)** along with **Entry Zone**, **Target Price**, **1.5× ATR Stop-Loss**, and **Risk-Reward Ratio**.
* **1-Year SMA(20/50) Crossover Backtest:** Compares active strategy returns and win rate against Buy & Hold.
* **Visual Showcase:** Upload custom chart screenshots or image URLs with titles and research notes pinned to the active session.

### 2. Live Screener (`pages/2_Live_Screener.py`)
* **55+ Equity Scan:** Filters major NSE India & US equities by setup (`Bullish Trend`, `Oversold Bounce`, `Consolidating`) and sector.
* **Animated 2D Actionable Momentum Chart:** Play/Pause frame animation highlighting 1-month returns and trade signals.
* **2D RSI vs. 1M Return Matrix:** Interactive quadrant scatter plot with Oversold (`35`) and Overbought (`65`) threshold lines.

### 3. Tiku AI Research Assistant (`pages/3_Tiku_AI.py`)
* **Side-by-Side Comparisons:** Run commands like `compare jio vs reliance` for an instant metrics table.
* **Data-Driven SWOT Analysis:** Generates strengths, weaknesses, opportunities, and threats from live trend, volatility, and forecast data.
* **Quick Strategy & Signal Lookups:** Supports `backtest`, `forecast`, `target`, `stop loss`, and `how to use`.

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend / UI** | Streamlit, Custom Obsidian & Champagne Brass CSS |
| **Visualization** | Plotly (2D animated charts, confidence bands, quadrant matrices) |
| **Data & Ingestion** | `yfinance`, `requests`, Pandas, NumPy |
| **Modeling & Backtesting** | Statsmodels (`ARIMA`, `acf`), Scikit-learn (`RMSE`, `MAE`), custom ATR/RSI/SMA engines |
| **Auth & Storage** | SQLite (`users.db` with PBKDF2-SHA256 password hashing) |
| **Testing** | Pytest |

---

## Project Structure

```text
equitypulse-obsidian/
├── .streamlit/
│   └── config.toml          # Obsidian theme & custom sidebar navigation setting
├── assets/
│   └── logo.png             # Brand banner displayed in sidebar & landing page
├── auth/
│   ├── __init__.py
│   └── auth_db.py           # SQLite authentication (PBKDF2 hashing)
├── data/
│   ├── __init__.py
│   ├── catalog.py           # 55+ NSE India & US equity catalog
│   └── providers.py         # Yahoo Finance search, OHLCV & news sentiment
├── models/
│   ├── __init__.py
│   ├── ai_assistant.py      # Tiku AI comparative research & SWOT engine
│   └── arima_engine.py      # Log-return Auto-ARIMA, backtesting & scoring
├── pages/
│   ├── 1_Forecast_Lab.py    # Forecasting, backtest & visual showcase
│   ├── 2_Live_Screener.py   # 2D animated momentum & RSI screener
│   └── 3_Tiku_AI.py         # Interactive research assistant
├── tests/
│   └── test_core.py         # Unit tests for forecasting, scoring & backtesting
├── .gitignore
├── app.py                   # Landing page, workspace hub & authentication
├── pyproject.toml           # Pytest configuration
├── requirements.txt         # Python dependencies
└── ui_helpers.py            # Shared CSS, sidebar navigation & footer

# 1. Clone the repository
git clone [https://github.com/shreyaskadlag/equitypulse-obsidian.git](https://github.com/shreyaskadlag/equitypulse-obsidian.git)
cd equitypulse-obsidian

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run unit tests
pytest

# 4. Launch the app
streamlit run app.py

Disclaimer
EquityPulse is built for educational, analytical, and portfolio research purposes only. Forecasts and trade cards are generated from historical statistical models and do not constitute financial or investment advice.

Author
Shreyas Kadlag — Computer Engineering Graduate | Aspiring Data & BI Analyst

GitHub: github.com/shreyaskadlag

LinkedIn: https://www.linkedin.com/in/shreyas-kadlag/

Email: shreyaskadlag2606@gmail.com
