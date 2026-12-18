import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

from data.catalog import STOCK_CATALOG
from models.arima_engine import compute_rsi
from ui_helpers import inject_theme, render_footer, render_sidebar

st.set_page_config(page_title="Live Screener | EquityPulse", page_icon="🔎", layout="wide")
inject_theme()
render_sidebar()

if not st.session_state.get("authenticated", False):
    st.warning("Please log in on the **Home** page first.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    render_footer()
    st.stop()


@st.cache_data(ttl=300, show_spinner=False)
def scan_market(symbols: list[str]) -> pd.DataFrame:
    data = yf.download(symbols, period="6mo", auto_adjust=True, progress=False, group_by="ticker")
    rows = []
    for sym in symbols:
        try:
            sub = data[sym].dropna()
            if len(sub) < 50:
                continue
            close = sub["Close"]
            last = float(close.iloc[-1])
            r_1m = ((last / float(close.iloc[-22])) - 1) * 100 if len(close) >= 22 else 0.0
            rsi_val = float(compute_rsi(close, 14).dropna().iloc[-1])
            sma20 = float(close.rolling(20).mean().iloc[-1])
            sma50 = float(close.rolling(50).mean().iloc[-1])
            setup = "Bullish Trend" if (last > sma20 and sma20 > sma50) else ("Oversold Bounce" if rsi_val < 35 else "Consolidating")
            action = "Accumulate / Trend" if setup == "Bullish Trend" else ("Watch Reversal" if setup == "Oversold Bounce" else "Wait / Range")
            name, sector = STOCK_CATALOG.get(sym, (sym, ""))
            rows.append({
                "Symbol": sym,
                "Company": name,
                "Sector": sector,
                "Last Close": round(last, 2),
                "1M Return %": round(r_1m, 2),
                "RSI (14)": round(rsi_val, 1),
                "Setup": setup,
                "Actionable Insight": action,
            })
        except Exception:
            continue
    return pd.DataFrame(rows).sort_values("1M Return %", ascending=False) if rows else pd.DataFrame()


st.markdown('<h1 class="serif-title">Live Screener (55+ Equities)</h1>', unsafe_allow_html=True)
st.caption("2D moving actionable insight charts across major NSE India & US equities.")

with st.spinner("Scanning live market data..."):
    df = scan_market(list(STOCK_CATALOG.keys()))

if df.empty:
    st.error("Unable to load screener data right now.")
    render_footer()
    st.stop()

f1, f2 = st.columns([1.2, 2])
setup_filter = f1.selectbox("Filter Setup", ["All Stocks", "Bullish Trend", "Oversold Bounce", "Consolidating"])
sectors = ["All Sectors"] + sorted(df["Sector"].unique().tolist())
sector_filter = f2.selectbox("Filter Sector", sectors)

view = df.copy()
if setup_filter != "All Stocks":
    view = view[view["Setup"] == setup_filter]
if sector_filter != "All Sectors":
    view = view[view["Sector"] == sector_filter]

c1, c2, c3 = st.columns(3)
c1.metric("Stocks Matched", len(view))
c2.metric("Bullish Trends", int((view["Setup"] == "Bullish Trend").sum()))
c3.metric("Oversold (RSI < 35)", int((view["Setup"] == "Oversold Bounce").sum()))

if not view.empty:
    top_movers = view.head(14)
    color_map = {
        "Bullish Trend": "#7D9B76",
        "Oversold Bounce": "#D96B43",
        "Consolidating": "#C8A96E",
    }

    ch_left, ch_right = st.columns([1.35, 1.0])

    with ch_left:
        frames = []
        for k in range(1, len(top_movers) + 1):
            sub_k = top_movers.iloc[:k]
            frames.append(
                go.Frame(
                    name=str(k),
                    data=[
                        go.Bar(
                            x=sub_k["Symbol"],
                            y=sub_k["1M Return %"],
                            marker=dict(color=[color_map.get(s, "#C8A96E") for s in sub_k["Setup"]]),
                            text=sub_k["Actionable Insight"],
                            hovertemplate="<b>%{x}</b><br>1M Return: %{y:+.2f}%<br>Insight: %{text}<extra></extra>",
                        )
                    ],
                )
            )

        first = top_movers.iloc[:1]
        fig_2d_bar = go.Figure(
            data=[
                go.Bar(
                    x=first["Symbol"],
                    y=first["1M Return %"],
                    marker=dict(color=[color_map.get(s, "#C8A96E") for s in first["Setup"]]),
                    text=first["Actionable Insight"],
                    hovertemplate="<b>%{x}</b><br>1M Return: %{y:+.2f}%<br>Insight: %{text}<extra></extra>",
                )
            ],
            frames=frames,
        )
        fig_2d_bar.update_layout(
            title="Actionable 1M Momentum & Setup Signals (Animated 2D)",
            template="plotly_dark",
            paper_bgcolor="#161411",
            plot_bgcolor="#161411",
            height=380,
            margin=dict(l=12, r=12, t=42, b=12),
            yaxis=dict(title="1-Month Return %", zeroline=True, zerolinecolor="rgba(200,169,110,0.35)"),
            xaxis=dict(title="Equity"),
            updatemenus=[
                dict(
                    type="buttons",
                    showactive=False,
                    x=1.0,
                    y=1.16,
                    xanchor="right",
                    buttons=[
                        dict(
                            label="▶ Play",
                            method="animate",
                            args=[None, dict(frame=dict(duration=180, redraw=True), fromcurrent=True, transition=dict(duration=140))],
                        ),
                        dict(
                            label="❚❚ Pause",
                            method="animate",
                            args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate")],
                        ),
                    ],
                )
            ],
        )
        st.plotly_chart(fig_2d_bar, use_container_width=True)

    with ch_right:
        fig_2d_quad = go.Figure()
        fig_2d_quad.add_vline(x=35, line_dash="dash", line_color="#D96B43", annotation_text="Oversold (35)")
        fig_2d_quad.add_vline(x=65, line_dash="dash", line_color="#C8A96E", annotation_text="Overbought (65)")
        fig_2d_quad.add_hline(y=0, line_dash="dot", line_color="#9A9185")

        for setup_name, grp in view.groupby("Setup"):
            fig_2d_quad.add_trace(
                go.Scatter(
                    x=grp["RSI (14)"],
                    y=grp["1M Return %"],
                    mode="markers",
                    name=setup_name,
                    text=grp["Symbol"] + " — " + grp["Actionable Insight"],
                    hovertemplate="<b>%{text}</b><br>RSI: %{x} | 1M: %{y:+.2f}%<extra></extra>",
                    marker=dict(
                        size=10,
                        color=color_map.get(setup_name, "#C8A96E"),
                        line=dict(color="#0D0C0A", width=1),
                    ),
                )
            )
        fig_2d_quad.update_layout(
            title="2D Actionable Matrix (RSI vs 1M Return %)",
            template="plotly_dark",
            paper_bgcolor="#161411",
            plot_bgcolor="#161411",
            height=380,
            margin=dict(l=12, r=12, t=42, b=12),
            xaxis=dict(title="RSI (14)"),
            yaxis=dict(title="1M Return %"),
            legend=dict(orientation="h", y=-0.22),
        )
        st.plotly_chart(fig_2d_quad, use_container_width=True)

st.dataframe(view, use_container_width=True, hide_index=True, height=400)
render_footer()
