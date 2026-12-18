# EquityPulse — Obsidian & Brushed Brass Edition (v17)

Complete multi-page equity intelligence platform in **Deep Obsidian (`#0D0C0A`)**, **Smoked Charcoal (`#161411`)**, **Warm Alabaster (`#EAE2D6`)**, **Brushed Champagne Brass (`#C8A96E`)**, **Terracotta Amber (`#D96B43`)**, and **Sage Olive (`#7D9B76`)**.

## What Was Added in v17
- **Shared Footer (`render_footer()` in `ui_helpers.py`):** Displays copyright year (`2026`), creator credit (`Engineered by Shreyas Kadlag`), GitHub link, LinkedIn link, and Email link across `app.py` and all three pages in `pages/`.
- **2D Moving Actionable Insight Charts:** Live Screener features an animated Play/Pause 1M Momentum bar chart with actionable setup tooltips and a 2D RSI vs 1M Return matrix.

## Run & Test Locally
```powershell
pip install -r requirements.txt
pytest
streamlit run app.py
```
