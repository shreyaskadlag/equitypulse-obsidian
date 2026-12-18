from datetime import timedelta
from io import StringIO
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.catalog import resolve_stock_name
from data.providers import fetch_daily_ohlcv, fetch_news, score_headline_sentiment, search_stocks
from models.arima_engine import compute_stockgro_score, forecast_log_return_arima, run_sma_backtest
from ui_helpers import inject_theme, render_footer, render_sidebar

st.set_page_config(page_title="Forecast Lab | EquityPulse", page_icon="📈", layout="wide")
inject_theme()
render_sidebar()

if not st.session_state.get("authenticated", False):
    st.warning("Please log in on the **Home** page first.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    render_footer()
    st.stop()


@st.cache_data(ttl=300, show_spinner=False)
def cached_search(q: str) -> list[dict]:
    return search_stocks(q, max_results=6)


@st.cache_data(ttl=180, show_spinner=False)
def cached_daily(ticker: str) -> pd.DataFrame:
    return fetch_daily_ohlcv(ticker, period="2y")


@st.cache_data(ttl=300, show_spinner=False)
def cached_forecast(ticker: str, last_date_str: str, horizon_days: int, prices_tuple: tuple):
    return forecast_log_return_arima(pd.Series(list(prices_tuple), dtype=float), steps=horizon_days)


@st.cache_data(ttl=300, show_spinner=False)
def cached_backtest(ticker: str, last_date_str: str, df_json: str) -> dict:
    return run_sma_backtest(pd.read_json(StringIO(df_json)).tail(252))


st.markdown('<h1 class="serif-title">Forecast Lab</h1>', unsafe_allow_html=True)
st.caption("Smart search (no `.NS` needed), Log-Return Auto-ARIMA targets, and 1-Year SMA Crossover Backtest.")

s_col, h_col, r_col = st.columns([3.2, 1.2, 0.7])
with s_col:
    query = st.text_input("Search stock", value="", placeholder="Type e.g. jio, tata, reliance, hdfc, apple...", label_visibility="collapsed")
with h_col:
    horizon = st.selectbox("Horizon", ["7 Days", "14 Days", "30 Days", "60 Days", "90 Days"], index=2, label_visibility="collapsed")
with r_col:
    if st.button("Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

if query.strip():
    matches = cached_search(query)
    if matches:
        cols = st.columns(min(len(matches), 3))
        for i, item in enumerate(matches):
            if cols[i % 3].button(f"{item['name']} ({item['symbol']})", key=f"fl_{item['symbol']}", use_container_width=True):
                st.session_state.active_ticker = item["symbol"]
                st.session_state.active_name = item["name"]
                st.rerun()

ticker = st.session_state.get("active_ticker", "JIOFIN.NS")
company = st.session_state.get("active_name", "Jio Financial Services")
_, sector = resolve_stock_name(ticker)
horizon_days = int(horizon.split()[0])
cur = "₹" if ticker.endswith(".NS") or ticker.endswith(".BO") else "$"

df = cached_daily(ticker)
if df.empty or len(df) < 60:
    st.error(f"Not enough valid data for `{ticker}`.")
    render_footer()
    st.stop()

last_close = float(df["Close"].iloc[-1])
last_date = pd.to_datetime(df["Date"].iloc[-1]).strftime("%d %b %Y")
prices_tuple = tuple(round(float(x), 6) for x in df["Close"].dropna().values)

fc_res, fc_df = None, None
try:
    fc_res = cached_forecast(ticker, last_date, horizon_days, prices_tuple)
    fut_dates = pd.bdate_range(start=pd.to_datetime(df["Date"].iloc[-1]) + timedelta(days=1), periods=horizon_days)
    fc_df = pd.DataFrame({
        "Date": fut_dates,
        "Predicted Price": np.round(fc_res["pred_prices"], 2),
        "Lower 95% CI": np.round(fc_res["lower_prices"], 2),
        "Upper 95% CI": np.round(fc_res["upper_prices"], 2),
    })
except Exception:
    fc_res = None

score = compute_stockgro_score(df, fc_res)

m1, m2, m3, m4 = st.columns(4)
m1.metric(f"{company} ({ticker})", f"{cur}{last_close:,.2f}", last_date)
m2.metric("Composite Score", f"{score['overall']}/100", score["verdict"])
m3.metric(f"{horizon} Target", f"{cur}{score['target']:,.2f}", f"{score['exp_pct']:+.2f}%")
m4.metric("Stop-Loss (ATR)", f"{cur}{score['stop_loss']:,.2f}", f"R:R 1:{score['rr_ratio']}")

left, right = st.columns([2.9, 1.2])
with left:
    tab1, tab2, tab3, tab4 = st.tabs(["Future Prediction", "1Y SMA Backtest", "Latest News", "Visual Showcase"])
    with tab1:
        if fc_df is None:
            st.warning("ARIMA forecast unavailable.")
        else:
            rec = df.tail(90)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=rec["Date"], y=rec["Close"], name="Historical Close", line=dict(color="#EAE2D6", width=2)))
            fig.add_trace(go.Scatter(x=fc_df["Date"], y=fc_df["Predicted Price"], name=f"ARIMA{fc_res['order']}", line=dict(color="#D96B43", width=2.8, dash="dash")))
            fig.add_trace(go.Scatter(x=fc_df["Date"], y=fc_df["Upper 95% CI"], line=dict(width=0), showlegend=False))
            fig.add_trace(go.Scatter(x=fc_df["Date"], y=fc_df["Lower 95% CI"], fill="tonexty", fillcolor="rgba(200,169,110,0.16)", line=dict(width=0), name="95% Confidence Band"))
            fig.update_layout(height=420, template="plotly_dark", paper_bgcolor="#161411", plot_bgcolor="#161411", margin=dict(l=12, r=12, t=16, b=12))
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(fc_df, use_container_width=True, hide_index=True, height=220)
            st.download_button("Download Forecast CSV", fc_df.to_csv(index=False).encode("utf-8"), f"{ticker}_{horizon_days}d.csv", "text/csv")

    with tab2:
        bt = cached_backtest(ticker, last_date, df.to_json())
        c1, c2, c3 = st.columns(3)
        c1.metric("SMA(20/50) Strategy", f"{bt['strat_return']:+.2f}%")
        c2.metric("Buy & Hold (1Y)", f"{bt['bh_return']:+.2f}%")
        c3.metric("Win Rate", f"{bt['win_rate']}%")
        bt_df = bt["df"]
        f_bt = go.Figure()
        f_bt.add_trace(go.Scatter(x=bt_df["Date"], y=bt_df["equity_strat"], name="SMA(20/50)", line=dict(color="#C8A96E", width=2.4)))
        f_bt.add_trace(go.Scatter(x=bt_df["Date"], y=bt_df["equity_bh"], name="Buy & Hold", line=dict(color="#9A9185", width=1.8, dash="dot")))
        f_bt.update_layout(height=360, template="plotly_dark", paper_bgcolor="#161411", plot_bgcolor="#161411")
        st.plotly_chart(f_bt, use_container_width=True)

    with tab3:
        items = fetch_news(ticker)
        if not items:
            st.info("No recent news found.")
        else:
            for item in items[:6]:
                c = item.get("content", item)
                title = c.get("title") or item.get("title") or "Market Update"
                link = (c.get("canonicalUrl") or {}).get("url") or item.get("link") or "#"
                st.markdown(f"- [{title}]({link}) · *{score_headline_sentiment(title)}*")

    with tab4:
        st.caption("Upload custom ML backtest charts, model diagnostics, or screenshots to keep them pinned in this session.")
        up_file = st.file_uploader("Upload Chart / Image", type=["png", "jpg", "jpeg", "webp"], key="showcase_uploader")
        img_url = st.text_input("Or paste an image URL", placeholder="https://...", key="showcase_url")
        card_title = st.text_input("Chart Title", value=st.session_state.get("showcase_title", f"{ticker} Research Note"))
        card_note = st.text_area("Notes / Observations", value=st.session_state.get("showcase_note", ""), placeholder="e.g. Support holding near 50-DMA, watching breakout...")

        if up_file is not None:
            st.session_state["showcase_bytes"] = up_file.getvalue()
        elif img_url.strip():
            st.session_state["showcase_bytes"] = img_url.strip()

        st.session_state["showcase_title"] = card_title
        st.session_state["showcase_note"] = card_note

        if "showcase_bytes" in st.session_state:
            st.markdown(f'<div class="brass-card"><div class="lbl">{card_title}</div></div>', unsafe_allow_html=True)
            st.image(st.session_state["showcase_bytes"], use_container_width=True)
            if card_note.strip():
                st.caption(card_note)
            if st.button("Clear Showcase Image"):
                st.session_state.pop("showcase_bytes", None)
                st.rerun()
        else:
            st.info("No custom image pinned yet. Upload a file or paste a URL above.")

with right:
    st.markdown(
        f'<div class="brass-card"><div class="lbl">Actionable Trade Card</div>'
        f'<div class="kv"><span>Entry Zone</span><b>{cur}{score["entry_low"]:,.2f}–{score["entry_high"]:,.2f}</b></div>'
        f'<div class="kv"><span>Target</span><b style="color:#7D9B76;">{cur}{score["target"]:,.2f}</b></div>'
        f'<div class="kv"><span>Stop-Loss</span><b style="color:#D96B43;">{cur}{score["stop_loss"]:,.2f}</b></div>'
        f'<div class="kv"><span>Risk-Reward</span><b>1 : {score["rr_ratio"]}</b></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="brass-card"><div class="lbl">Score Breakdown</div>'
        f'<div class="kv"><span>Trend (SMA)</span><b>{score["trend"]}/100</b></div>'
        f'<div class="kv"><span>Momentum (RSI)</span><b>{score["momentum"]}/100</b></div>'
        f'<div class="kv"><span>Stability</span><b>{score["risk"]}/100</b></div>'
        f'<div class="kv"><span>ARIMA Forecast</span><b>{score["forecast"]}/100</b></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.markdown('<div class="lbl">Return Simulator</div>', unsafe_allow_html=True)
        amt = st.number_input(f"Invest ({cur})", min_value=100, value=10000, step=500)
        est_val = (amt / last_close) * score["target"]
        st.write(f"Est. Value: **{cur}{est_val:,.2f}** (`{est_val - amt:+,.2f}`)")

render_footer()
