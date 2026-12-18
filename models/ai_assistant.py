import pandas as pd

from data.providers import fetch_daily_ohlcv, search_stocks
from models.arima_engine import compute_stockgro_score, forecast_log_return_arima, run_sma_backtest


APP_GUIDE = """I'm **Tiku AI** — your equity intelligence assistant inside **EquityPulse**.

**What this multi-page platform covers:**
- **Home:** Private-wealth editorial portal in Deep Obsidian & Brushed Champagne Brass with Login / Register.
- **Forecast Lab:** Smart Search (no `.NS` needed), Log-Return Auto-ARIMA forecasting, Composite Score, Trade Idea Card, 1-Year SMA Backtest, and pinned Visual Showcase.
- **Live Screener:** Scans 55+ NSE India & US equities with 2D moving actionable insight charts.
- **Tiku AI:** Compare any two stocks side by side, generate SWOT reports, and run strategy backtests."""

HOW_TO_USE = """**How to use EquityPulse (Step-by-Step):**
1. **Sign In:** Log in or create an account on the **Home** page.
2. **Open Forecast Lab:** Use the left sidebar to jump to **Forecast Lab**.
3. **Search Any Stock:** Type `jio`, `tcs`, `infosys`, or `apple` — no `.NS` required — and click the matching stock button.
4. **Check Future Prediction & Trade Card:** View the projected target price, 95% CI band, Composite Score, Entry Zone, Stop-Loss, and Risk-Reward ratio.
5. **Pin Charts in Visual Showcase:** Upload a screenshot or paste a URL with a title and research note.
6. **Explore Live Screener:** Open **Live Screener** to view 2D actionable momentum & RSI charts across 55+ stocks.
7. **Ask Tiku AI:** Open **Tiku AI** and try `compare jio vs reliance`, `swot`, or `backtest`."""


def _quick_resolve(token: str) -> str:
    hits = search_stocks(token, max_results=1)
    return hits[0]["symbol"] if hits else token.upper()


def _handle_compare(raw_q: str) -> str:
    lower = raw_q.lower()
    cleaned = lower.replace("compare", "").replace("versus", "vs").strip()
    parts = [p.strip() for p in cleaned.split("vs") if p.strip()]
    if len(parts) < 2:
        return "Try: `compare jio vs reliance` or `compare tcs vs infy`."

    sym_a = _quick_resolve(parts[0])
    sym_b = _quick_resolve(parts[1])
    rows = []
    for sym in [sym_a, sym_b]:
        d = fetch_daily_ohlcv(sym, period="1y")
        if d.empty or len(d) < 60:
            continue
        fc = forecast_log_return_arima(d["Close"], steps=30)
        sc = compute_stockgro_score(d, fc)
        cur = "₹" if sym.endswith(".NS") or sym.endswith(".BO") else "$"
        r_1m = ((float(d["Close"].iloc[-1]) / float(d["Close"].iloc[-22])) - 1) * 100 if len(d) >= 22 else 0.0
        rows.append(
            f"| **{sym}** | {cur}{float(d['Close'].iloc[-1]):,.2f} | {r_1m:+.2f}% | {sc['rsi']} | "
            f"{sc['ann_vol']}% | **{sc['overall']}/100** | {cur}{sc['target']:,.2f} ({sc['exp_pct']:+.2f}%) |"
        )
    if len(rows) < 2:
        return f"Could not load enough data to compare `{sym_a}` and `{sym_b}`."

    table_rows = "\n".join(rows)
    return f"""**Side-by-Side Research: `{sym_a}` vs `{sym_b}`**

| Symbol | Last Close | 1M Return | RSI (14) | Volatility | Equity Score | 30D ARIMA Target |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
{table_rows}"""


def _handle_swot(ticker: str, currency: str, df: pd.DataFrame, score: dict) -> str:
    last_close = float(df["Close"].iloc[-1])
    high_1y = float(df["High"].tail(252).max())
    low_1y = float(df["Low"].tail(252).min())
    dist_high = ((last_close - high_1y) / high_1y) * 100

    strength = f"Trend Score **{score['trend']}/100** with price at **{currency}{last_close:,.2f}**." if score["trend"] >= 60 else f"Defined support near 1Y low of **{currency}{low_1y:,.2f}**."
    weakness = f"Annualized volatility is elevated at **{score['ann_vol']}%**." if score["ann_vol"] >= 28 else f"Momentum RSI at **{score['rsi']}** indicates limited near-term breakout velocity."
    opportunity = f"Auto-ARIMA projects **{score['exp_pct']:+.2f}%** toward **{currency}{score['target']:,.2f}** (R:R `1 : {score['rr_ratio']}`)."
    threat = f"Currently **{dist_high:.1f}%** from 1Y high (**{currency}{high_1y:,.2f}**); break below stop-loss **{currency}{score['stop_loss']:,.2f}** invalidates setup."

    return f"""**SWOT Snapshot for {ticker} (Data-Driven)**
- **Strengths:** {strength}
- **Weaknesses:** {weakness}
- **Opportunities:** {opportunity}
- **Threats:** {threat}"""


def answer_tiku(
    question: str,
    ticker: str,
    currency: str,
    df: pd.DataFrame,
    fc_res: dict | None,
    fc_df: pd.DataFrame | None,
    score: dict | None,
) -> str:
    q = question.strip().lower()

    if any(k in q for k in ["how to use", "steps", "guide", "tutorial", "help"]):
        return HOW_TO_USE

    if any(k in q for k in ["cover", "feature", "about this app", "what can you do"]):
        return APP_GUIDE

    if any(k in q for k in ["who are you", "your name"]) or q in ("hi", "hello", "hey"):
        return """Hi, I'm **Tiku AI** — your research assistant inside **EquityPulse**.

Try live commands:
- `compare jio vs reliance`
- `swot`
- `backtest`
- `forecast` / `target` / `stop loss`
- `how to use` / `what does it cover`"""

    if "compare" in q and ("vs" in q or "versus" in q):
        return _handle_compare(question)

    if df is None or df.empty or score is None:
        return "Load a stock in **Forecast Lab** first so I can analyze its real data."

    if "swot" in q:
        return _handle_swot(ticker, currency, df, score)

    if "backtest" in q or "strategy" in q:
        bt = run_sma_backtest(df.tail(252))
        return f"""**1-Year SMA(20/50) Crossover Backtest — {ticker}**
- **Strategy Return:** **{bt['strat_return']:+.2f}%**
- **Buy & Hold Return:** **{bt['bh_return']:+.2f}%**
- **Active-Day Win Rate:** **{bt['win_rate']}%**"""

    last_close = float(df["Close"].iloc[-1])
    last_date = pd.to_datetime(df["Date"].iloc[-1]).strftime("%d %b %Y")

    if any(k in q for k in ["forecast", "predict", "target", "stop loss", "entry", "risk", "reward"]):
        order_str = f"ARIMA{fc_res['order']}" if fc_res is not None else "N/A"
        return f"""**Actionable Signal — {ticker} ({order_str})**
- **Verdict:** {score['verdict']} (**{score['overall']}/100**)
- **Entry Zone:** {currency}{score['entry_low']:,.2f} – {currency}{score['entry_high']:,.2f}
- **Target Price:** {currency}{score['target']:,.2f} ({score['exp_pct']:+.2f}%)
- **Stop-Loss (1.5× ATR):** {currency}{score['stop_loss']:,.2f}
- **Risk-Reward Ratio:** `1 : {score['rr_ratio']}`"""

    if any(k in q for k in ["last close", "price", "current", "latest", "score"]):
        return f"""**{ticker} Snapshot** (Last bar: **{last_date}**)
- **Last Close:** {currency}{last_close:,.2f}
- **Composite Score:** **{score['overall']}/100** ({score['verdict']})
- **RSI (14):** {score['rsi']} | **Annualized Volatility:** {score['ann_vol']}%"""

    return f"""**Tiku AI Snapshot for {ticker}** (Last close: **{currency}{last_close:,.2f}** on {last_date}):
- **Composite Score:** **{score['overall']}/100** — {score['verdict']}
- **Target / Stop-Loss:** {currency}{score['target']:,.2f} / {currency}{score['stop_loss']:,.2f} (`1 : {score['rr_ratio']}`)

*Ask me: `compare jio vs reliance`, `swot`, `backtest`, `forecast`, or `how to use`.*"""
