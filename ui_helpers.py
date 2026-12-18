import os
import streamlit as st

LOGO_PATH = os.path.join(os.path.dirname(__file__), "assets", "logo.png")

AUTHOR_NAME = "Shreyas Kadlag"
COPYRIGHT_YEAR = "2026"
GITHUB_URL = "https://github.com/shreyaskadlag"
LINKEDIN_URL = "https://www.linkedin.com/in/shreyas-kadlag/"
CONTACT_EMAIL = "shreyaskadlag2606@gmail.com"

TIKU_SVG_ICON = (
    '<svg width="32" height="32" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" '
    'style="vertical-align:middle;border-radius:10px;flex-shrink:0;">'
    '<rect width="32" height="32" rx="9" fill="#C8A96E" fill-opacity="0.16" stroke="#C8A96E" stroke-width="1.5"/>'
    '<circle cx="11.5" cy="14" r="2.2" fill="#EAE2D6"/>'
    '<circle cx="20.5" cy="14" r="2.2" fill="#EAE2D6"/>'
    '<path d="M11 19.5C12.3 21.5 14 22.3 16 22.3C18 22.3 19.7 21.5 21 19.5" '
    'stroke="#C8A96E" stroke-width="2" stroke-linecap="round"/>'
    '<path d="M16 5.5L17 8L19.5 9L17 10L16 12.5L15 10L12.5 9L15 8L16 5.5Z" fill="#D96B43"/>'
    '</svg>'
)

SHARED_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
    --bg: #0D0C0A;
    --surface: rgba(22, 20, 17, 0.80);
    --text: #EAE2D6;
    --muted: #9A9185;
    --brass: #C8A96E;
    --amber: #D96B43;
    --olive: #7D9B76;
}

@keyframes floatOrb {
    0%, 100% { transform: translateY(0px) rotate(0deg); }
    50% { transform: translateY(-7px) rotate(1.2deg); }
}
@keyframes pulseBrass {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.55; transform: scale(1.3); }
}
@keyframes fadeUp {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
    color: var(--text);
}
.stApp {
    background:
        radial-gradient(ellipse at 18% 8%, rgba(200, 169, 110, 0.08), transparent 45%),
        radial-gradient(ellipse at 86% 92%, rgba(217, 107, 67, 0.07), transparent 45%),
        #0D0C0A;
}
section[data-testid="stSidebar"] {
    background: #12100D;
    border-right: 1px solid rgba(200, 169, 110, 0.22);
}

.brass-card {
    background: var(--surface);
    border: 1px solid rgba(200, 169, 110, 0.30);
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 14px;
    backdrop-filter: blur(18px);
    animation: fadeUp 0.45s ease-out;
}
.brass-card:hover {
    border-color: rgba(200, 169, 110, 0.58);
}
.lbl {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    color: var(--brass);
    margin-bottom: 6px;
}
.kv {
    display: flex;
    justify-content: space-between;
    padding: 7px 0;
    border-bottom: 1px solid rgba(200, 169, 110, 0.14);
    font-size: 0.88rem;
}
.kv:last-child { border-bottom: none; }
.serif-title {
    font-family: 'Cormorant Garamond', serif;
    color: #EAE2D6;
    margin-bottom: 0;
}
.kicker {
    display: inline-flex; align-items: center; gap: 8px;
    padding: 5px 12px; border-radius: 999px;
    border: 1px solid rgba(200, 169, 110, 0.42);
    background: rgba(200, 169, 110, 0.08);
    color: var(--brass); font-size: 0.72rem;
    letter-spacing: 0.14em; text-transform: uppercase; font-weight: 600;
}
.brass-dot {
    width: 7px; height: 7px; border-radius: 50%;
    background: var(--brass); animation: pulseBrass 2s infinite;
}
.floating-art { animation: floatOrb 6s ease-in-out infinite; }

.ep-footer {
    margin-top: 40px;
    padding: 18px 22px;
    border-top: 1px solid rgba(200, 169, 110, 0.25);
    background: rgba(22, 20, 17, 0.72);
    border-radius: 12px;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    font-size: 0.82rem;
    color: var(--muted);
}
.ep-footer a {
    color: var(--brass);
    text-decoration: none;
    font-weight: 500;
    margin-left: 14px;
}
.ep-footer a:hover {
    color: var(--text);
    text-decoration: underline;
}
</style>
"""


def inject_theme() -> None:
    st.markdown(SHARED_CSS, unsafe_allow_html=True)


def show_brand_logo(width: int | None = None, use_container_width: bool = False) -> None:
    """Renders assets/logo.png cleanly whenever present."""
    if os.path.exists(LOGO_PATH):
        if use_container_width:
            st.image(LOGO_PATH, use_container_width=True)
        elif width is not None:
            st.image(LOGO_PATH, width=width)
        else:
            st.image(LOGO_PATH)


def render_sidebar() -> None:
    with st.sidebar:
        show_brand_logo(use_container_width=True)
        st.markdown(
            '<div style="padding:8px 0 12px 0;border-bottom:1px solid rgba(200,169,110,0.2);margin-bottom:12px;">'
            '<div style="font-family:Cormorant Garamond,serif;font-size:1.5rem;font-weight:700;color:#EAE2D6;line-height:1.1;">EquityPulse</div>'
            '<div style="font-family:IBM Plex Mono,monospace;font-size:0.64rem;color:#C8A96E;letter-spacing:0.14em;">PREDICT · ANALYZE · INVEST</div>'
            '</div>',
            unsafe_allow_html=True,
        )
        st.page_link("app.py", label="Home", icon="🏠")
        st.page_link("pages/1_Forecast_Lab.py", label="Forecast Lab", icon="📈")
        st.page_link("pages/2_Live_Screener.py", label="Live Screener", icon="🔎")
        st.page_link("pages/3_Tiku_AI.py", label="Tiku AI", icon="✨")

        st.markdown("<hr style='border:none;border-top:1px solid rgba(200,169,110,0.18);margin:16px 0;'>", unsafe_allow_html=True)
        if st.session_state.get("authenticated", False):
            st.caption(f"Signed in as **{st.session_state.get('user_name', '')}**")
            if st.button("Log out", use_container_width=True, key="sidebar_logout"):
                st.session_state.authenticated = False
                st.session_state.user_name = ""
                st.session_state.ai_messages = []
                st.switch_page("app.py")


def render_footer() -> None:
    """Renders a consistent professional footer across all pages."""
    st.markdown(
        f'<div class="ep-footer">'
        f'<div><strong style="color:#EAE2D6;">© {COPYRIGHT_YEAR} EquityPulse</strong> · '
        f'Engineered by <span style="color:#C8A96E;">{AUTHOR_NAME}</span> · Quantitative &amp; Analytics Research</div>'
        f'<div>'
        f'<a href="{GITHUB_URL}" target="_blank">GitHub</a>'
        f'<a href="{LINKEDIN_URL}" target="_blank">LinkedIn</a>'
        f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
