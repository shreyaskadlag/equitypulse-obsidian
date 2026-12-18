import streamlit as st
from data.providers import fetch_daily_ohlcv
from models.ai_assistant import answer_tiku
from models.arima_engine import compute_stockgro_score, forecast_log_return_arima
from ui_helpers import TIKU_SVG_ICON, inject_theme, render_footer, render_sidebar

st.set_page_config(page_title="Tiku AI | EquityPulse", page_icon="✨", layout="wide")
inject_theme()
render_sidebar()

if not st.session_state.get("authenticated", False):
    st.warning("Please log in on the **Home** page first.")
    if st.button("← Go to Home"):
        st.switch_page("app.py")
    render_footer()
    st.stop()

ticker = st.session_state.get("active_ticker", "JIOFIN.NS")
currency = "₹" if ticker.endswith(".NS") or ticker.endswith(".BO") else "$"

tiku_header = (
    '<div style="display:flex;align-items:center;gap:14px;padding:16px 20px;'
    'background:rgba(22,20,17,0.82);border:1px solid rgba(200,169,110,0.34);border-radius:14px;margin-bottom:16px;">'
    f'{TIKU_SVG_ICON}'
    '<div>'
    '<div style="font-weight:700;font-size:1.1rem;color:#EAE2D6;">Tiku AI Research Assistant</div>'
    f'<div style="font-size:0.84rem;color:#9A9185;">Active stock: <b style="color:#C8A96E;">{ticker}</b> · '
    'Try: <code>compare jio vs reliance</code> · <code>swot</code> · <code>backtest</code> · <code>how to use</code></div>'
    '</div></div>'
)
st.markdown(tiku_header, unsafe_allow_html=True)

df = fetch_daily_ohlcv(ticker, period="2y")
fc_res, score = None, None
if not df.empty and len(df) >= 60:
    try:
        fc_res = forecast_log_return_arima(df["Close"], steps=30)
    except Exception:
        fc_res = None
    score = compute_stockgro_score(df, fc_res)

if "ai_messages" not in st.session_state:
    st.session_state.ai_messages = []

if not st.session_state.ai_messages:
    st.info("Hi, I'm **Tiku AI**. Ask me to compare two stocks, generate a SWOT, run a 1Y backtest, or explain how to use EquityPulse.")

for m in st.session_state.ai_messages:
    if m["role"] == "assistant":
        with st.chat_message("assistant", avatar="✨"):
            st.markdown(f"**Tiku AI**\n\n{m['content']}")
    else:
        with st.chat_message("user"):
            st.markdown(m["content"])

prompt = st.chat_input(f"Ask Tiku AI about {ticker} or compare two stocks...")
if prompt:
    st.session_state.ai_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    reply = answer_tiku(prompt, ticker, currency, df, fc_res, None, score)
    st.session_state.ai_messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant", avatar="✨"):
        st.markdown(f"**Tiku AI**\n\n{reply}")

render_footer()
