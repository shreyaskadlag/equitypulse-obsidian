import streamlit as st
from auth.auth_db import create_user, verify_user
from ui_helpers import inject_theme, render_footer, render_sidebar, show_brand_logo

st.set_page_config(
    page_title="EquityPulse — Private-Wealth Equity Intelligence",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_theme()
render_sidebar()

for k, v in {
    "authenticated": False,
    "user_name": "",
    "active_ticker": "JIOFIN.NS",
    "active_name": "Jio Financial Services",
    "ai_messages": [],
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

HERO_SVG = (
    '<svg class="floating-art" viewBox="0 0 420 290" fill="none" xmlns="http://www.w3.org/2000/svg" '
    'style="width:100%;max-width:440px;">'
    '<rect x="8" y="10" width="404" height="270" rx="16" fill="#161411" fill-opacity="0.88" '
    'stroke="#C8A96E" stroke-opacity="0.45" stroke-width="1"/>'
    '<ellipse cx="210" cy="145" rx="150" ry="52" stroke="#C8A96E" stroke-opacity="0.22" stroke-width="1" transform="rotate(-14 210 145)"/>'
    '<ellipse cx="210" cy="145" rx="115" ry="38" stroke="#D96B43" stroke-opacity="0.28" stroke-width="1" transform="rotate(11 210 145)"/>'
    '<path d="M36 220 C 95 204, 130 160, 178 172 C 228 184, 260 112, 308 106 C 340 102, 364 82, 386 68" '
    'stroke="#C8A96E" stroke-width="2.5" stroke-linecap="round"/>'
    '<path d="M308 106 C 340 102, 364 82, 386 68" stroke="#D96B43" stroke-width="3" stroke-dasharray="5 4" stroke-linecap="round"/>'
    '<circle cx="308" cy="106" r="5" fill="#C8A96E" stroke="#0D0C0A" stroke-width="2"/>'
    '<circle cx="386" cy="68" r="5" fill="#7D9B76" stroke="#0D0C0A" stroke-width="2"/>'
    '<text x="34" y="44" fill="#9A9185" font-size="10" font-family="monospace" letter-spacing="1.8">EQUITYPULSE // ACTIONABLE INSIGHTS</text>'
    '<text x="34" y="256" fill="#C8A96E" font-size="11" font-family="monospace">ARIMA · ATR · 55+ EQUITIES</text>'
    '</svg>'
)

c_h1, c_h2 = st.columns([1.35, 1.0])
with c_h1:
    show_brand_logo(width=360)
    st.markdown(
        '<div class="brass-card" style="padding:32px 36px;margin-top:8px;">'
        '<div class="kicker"><span class="brass-dot"></span>PRIVATE-WEALTH EQUITY INTELLIGENCE</div>'
        '<h1 class="serif-title" style="font-size:3.2rem;line-height:1.04;margin:14px 0 10px 0;">Precision Forecasting<br>for Serious Capital.</h1>'
        '<div style="font-size:0.98rem;color:#9A9185;line-height:1.65;max-width:560px;">'
        'Log-return Auto-ARIMA projections, ATR-based risk framing, a 55+ equity momentum screener, '
        'and Tiku AI comparative research — crafted in Deep Obsidian &amp; Brushed Champagne Brass.'
        '</div></div>',
        unsafe_allow_html=True,
    )
with c_h2:
    st.markdown(f'<div style="display:flex;justify-content:center;padding-top:16px;">{HERO_SVG}</div>', unsafe_allow_html=True)

st.write("")

if not st.session_state.authenticated:
    c_l, c_r = st.columns([1.15, 1.0])
    with c_l:
        st.markdown("### Inside Your Workspace")
        fc1, fc2 = st.columns(2)
        with fc1:
            st.markdown(
                '<div class="brass-card"><div class="lbl">Module 01</div>'
                '<div class="serif-title" style="font-size:1.45rem;">Forecast Lab</div>'
                '<div style="font-size:0.87rem;color:#9A9185;line-height:1.55;margin-top:6px;">Smart search (no .NS needed), 7D–90D Auto-ARIMA targets, 95% CI bands, 1Y SMA backtests, and Visual Showcase.</div></div>',
                unsafe_allow_html=True,
            )
        with fc2:
            st.markdown(
                '<div class="brass-card"><div class="lbl">Module 02</div>'
                '<div class="serif-title" style="font-size:1.45rem;">Live Screener</div>'
                '<div style="font-size:0.87rem;color:#9A9185;line-height:1.55;margin-top:6px;">2D moving actionable insight charts across 55+ NSE &amp; US equities by setup, RSI (14), and 1M return.</div></div>',
                unsafe_allow_html=True,
            )
    with c_r:
        with st.container(border=True):
            st.markdown('<div class="lbl">Client Access</div>', unsafe_allow_html=True)
            t_in, t_reg = st.tabs(["Log In", "Create Account"])
            with t_in:
                with st.form("home_login"):
                    u = st.text_input("Username", placeholder="e.g. shreyas")
                    p = st.text_input("Password", type="password", placeholder="••••••••")
                    if st.form_submit_button("Enter Workspace", use_container_width=True, type="primary"):
                        ok, full_name = verify_user(u, p)
                        if ok:
                            st.session_state.authenticated = True
                            st.session_state.user_name = full_name
                            st.rerun()
                        else:
                            st.error("Invalid username or password.")
            with t_reg:
                with st.form("home_reg"):
                    rn = st.text_input("Full Name", placeholder="Your name")
                    ru = st.text_input("Username", placeholder="Min 3 characters")
                    rp = st.text_input("Password", type="password", placeholder="Min 6 characters")
                    if st.form_submit_button("Create Account", use_container_width=True):
                        ok, msg = create_user(ru, rn, rp)
                        st.success(msg) if ok else st.error(msg)
else:
    st.success(f"Welcome, **{st.session_state.user_name}**. Navigate via the sidebar or select a module below.")
    st.write("")
    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown(
            '<div class="brass-card"><div class="lbl">Page 01</div><div class="serif-title" style="font-size:1.45rem;">Forecast Lab</div>'
            '<div style="font-size:0.87rem;color:#9A9185;margin-top:6px;">Auto-ARIMA targets, Trade Card, 1Y SMA backtest &amp; pinned Visual Showcase.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Forecast Lab →", use_container_width=True, type="primary"):
            st.switch_page("pages/1_Forecast_Lab.py")
    with p2:
        st.markdown(
            '<div class="brass-card"><div class="lbl">Page 02</div><div class="serif-title" style="font-size:1.45rem;">Live Screener</div>'
            '<div style="font-size:0.87rem;color:#9A9185;margin-top:6px;">2D moving actionable insight charts across 55+ NSE India &amp; US equities.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Live Screener →", use_container_width=True):
            st.switch_page("pages/2_Live_Screener.py")
    with p3:
        st.markdown(
            '<div class="brass-card"><div class="lbl">Page 03</div><div class="serif-title" style="font-size:1.45rem;">Tiku AI Research</div>'
            '<div style="font-size:0.87rem;color:#9A9185;margin-top:6px;">Run side-by-side comparisons, SWOT analyses, and strategy backtests.</div></div>',
            unsafe_allow_html=True,
        )
        if st.button("Open Tiku AI →", use_container_width=True):
            st.switch_page("pages/3_Tiku_AI.py")

render_footer()
