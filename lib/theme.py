from __future__ import annotations

import html

import streamlit as st

from .tokens import COLORS as C

CSS = f"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap');

html, body, [class*="css"], .stApp {{
    font-family: 'Inter', sans-serif;
    color: {C["ink"]};
}}
.stApp {{ background: {C["bg"]}; }}

[data-testid="stHeader"], [data-testid="stToolbar"], #MainMenu, footer {{
    visibility: hidden;
    height: 0;
}}

.block-container {{
    padding: 1.3rem 2rem 2rem 2rem;
    max-width: 1280px;
}}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {{
    background: {C["sidebar"]};
    border-right: 1px solid {C["sidebar_border"]};
    width: 252px !important;
    min-width: 252px !important;
}}
[data-testid="stSidebarContent"] {{
    padding: 20px 18px 18px 18px;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
}}
[data-testid="stSidebar"] label p,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{
    color: #C9D5E4 !important;
    font-size: 11.5px !important;
    font-weight: 600 !important;
    letter-spacing: .02em;
    margin-bottom: 4px;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"] {{
    background: {C["sidebar_input"]} !important;
    border: 1px solid {C["sidebar_border"]} !important;
    border-radius: 8px !important;
    min-height: 44px;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] input {{
    background: transparent !important;
    color: {C["sidebar_text"]} !important;
    font-size: 13.5px !important;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] button {{
    background: transparent !important;
    color: #C9D5E4 !important;
    border: none !important;
}}
[data-testid="stSidebar"] [data-testid="stSelectbox"] [role="group"]:focus-within {{
    border-color: #6B8398 !important;
    box-shadow: none !important;
}}
div[role="listbox"] {{ background: {C["sidebar_input"]} !important; color: {C["sidebar_text"]} !important; }}
div[role="option"] {{ color: {C["sidebar_text"]} !important; }}
div[role="option"]:hover, div[role="option"][data-focused="true"] {{ background: {C["sidebar"]} !important; }}

.side-logo {{ display: flex; align-items: center; gap: 11px; margin-bottom: 18px; }}
.side-logo svg {{ flex: 0 0 40px; }}
.side-logo .name {{
    margin: 0;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 15.5px;
    line-height: 1.2;
    color: {C["sidebar_text"]};
}}
.side-logo .sub {{ margin: 0; font-size: 11px; color: {C["sidebar_muted"]}; }}
.side-rule {{ height: 1px; background: {C["sidebar_border"]}; margin: 0 0 16px 0; }}
.side-label {{
    margin: 0 0 10px 0;
    font-size: 11.5px;
    letter-spacing: .06em;
    text-transform: uppercase;
    color: {C["sidebar_muted"]};
    font-weight: 600;
}}
.side-foot {{
    margin-top: auto;
    padding-top: 22px;
    font-size: 11px;
    line-height: 1.5;
    color: {C["sidebar_muted"]};
}}

/* ---------- header ---------- */
.page-eyebrow {{
    margin: 0 0 2px 0;
    font-size: 11.5px;
    letter-spacing: .06em;
    text-transform: uppercase;
    color: {C["muted"]};
    font-weight: 600;
}}
.page-title {{
    margin: 0 0 4px 0;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 31px;
    line-height: 1.15;
    font-weight: 700;
    color: {C["ink"]};
}}
.page-sub {{ margin: 0; font-size: 13px; color: {C["muted"]}; }}
.head-rule {{ height: 1px; background: {C["border"]}; margin: 14px 0 16px 0; }}

/* ---------- page nav (sidebar radio) ---------- */
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stRadio"]) {{
    width: 100% !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] {{ margin: 0 0 18px 0; width: 100% !important; }}
[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioGroup"] {{
    display: flex !important;
    flex-direction: column !important;
    gap: 6px !important;
    align-items: stretch !important;
    width: 100% !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioGroup"] > div {{
    width: 100% !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"] {{
    width: 100% !important;
    display: flex !important;
    justify-content: flex-start !important;
    background: transparent !important;
    border: 1px solid {C["sidebar_border"]} !important;
    border-radius: 8px !important;
    padding: 9px 12px !important;
    margin: 0 !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"] p {{
    margin: 0 !important;
    color: #C9D5E4 !important;
    font-size: 12.5px !important;
    font-weight: 600 !important;
    white-space: nowrap;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"][data-selected="true"] {{
    background: {C["primary"]} !important;
    border-color: {C["primary"]} !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"][data-selected="true"] p {{
    color: #FFFFFF !important;
}}
[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"] > div > div:first-child {{ display: none !important; }}
[data-testid="stSidebar"] [data-testid="stRadio"] [data-testid="stRadioOption"] > div {{
    gap: 0 !important;
    width: 100% !important;
}}

.section-label {{
    margin: 22px 0 8px 2px;
    font-size: 10.5px;
    letter-spacing: .08em;
    text-transform: uppercase;
    color: {C["muted"]};
    font-weight: 600;
}}

/* ---------- tabs ---------- */
.stTabs [role="tablist"] {{
    justify-content: flex-end !important;
    gap: 8px !important;
    border-bottom: none !important;
    background: transparent !important;
    margin-top: -4px;
}}
.stTabs [data-testid="stTab"] {{
    height: auto !important;
    padding: 8px 18px !important;
    background: {C["surface"]} !important;
    border: 1px solid {C["border"]} !important;
    border-radius: 8px !important;
    box-shadow: none !important;
}}
.stTabs [data-testid="stTab"] p {{
    margin: 0 !important;
    color: {C["ink"]} !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    white-space: nowrap;
}}
.stTabs [data-testid="stTab"][aria-selected="true"] {{
    background: {C["primary"]} !important;
    border-color: {C["primary"]} !important;
}}
.stTabs [data-testid="stTab"][aria-selected="true"] p {{ color: #FFFFFF !important; }}
.stTabs .react-aria-SelectionIndicator {{ display: none !important; }}
.stTabs [role="tablist"]::after {{ display: none !important; }}
.stTabs [data-testid="stTabPanel"] {{ padding-top: 14px; }}

/* ---------- alert strip ---------- */
.alert-strip {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(0, 1fr));
    gap: 10px;
    margin: 4px 0 16px 0;
}}
.alert-item {{
    display: flex;
    align-items: flex-start;
    gap: 9px;
    background: {C["surface"]};
    border: 1px solid {C["border"]};
    border-left: 3px solid {C["compare"]};
    border-radius: 10px;
    padding: 10px 12px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, .05);
}}
.alert-item.bad {{ background: {C["bad_tint"]}; border-color: #F5C6C0; border-left-color: {C["bad"]}; }}
.alert-item.warn {{ background: {C["warn_tint"]}; border-color: #F2D48A; border-left-color: {C["warn"]}; }}
.alert-item.good {{ background: #ECFDF3; border-color: #B7E4C7; border-left-color: {C["good"]}; }}
.alert-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-top: 5px;
    flex: 0 0 8px;
    background: {C["muted"]};
}}
.alert-item.bad .alert-dot {{ background: {C["bad"]}; }}
.alert-item.warn .alert-dot {{ background: {C["warn"]}; }}
.alert-item.good .alert-dot {{ background: {C["good"]}; }}
.alert-body {{ min-width: 0; }}
.alert-status {{
    display: inline-block;
    margin-right: 6px;
    font-size: 9.5px;
    letter-spacing: .06em;
    text-transform: uppercase;
    font-weight: 700;
    color: {C["muted"]};
}}
.alert-item.bad .alert-status {{ color: {C["bad_text"]}; }}
.alert-item.warn .alert-status {{ color: {C["warn_text"]}; }}
.alert-item.good .alert-status {{ color: {C["good_text"]}; }}
.alert-text {{ font-size: 11.5px; line-height: 1.45; color: {C["ink"]}; }}
.alert-link {{
    margin-left: 7px;
    font-size: 10.5px;
    font-weight: 600;
    color: {C["primary"]};
    text-decoration: none;
    white-space: nowrap;
}}

/* ---------- kpi cards ---------- */
.kpi-card {{
    background: {C["surface"]};
    border: 1px solid {C["border"]};
    border-radius: 12px;
    padding: 14px 14px 12px 14px;
    height: 128px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    gap: 5px;
    box-shadow: 0 1px 2px rgba(15, 23, 42, .06), 0 4px 12px rgba(15, 23, 42, .04);
}}
.kpi-card.tone-bad {{ background: {C["bad_tint"]}; border-color: #F5C6C0; }}
.kpi-card.tone-warn {{ background: {C["warn_tint"]}; border-color: #F2D48A; }}
.kpi-card.tone-good {{ background: #ECFDF3; border-color: #B7E4C7; }}
.kpi-label {{
    margin: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 10.5px;
    letter-spacing: .05em;
    text-transform: uppercase;
    color: {C["muted"]};
    font-weight: 600;
    line-height: 1.3;
}}
.kpi-value {{
    margin: 0;
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 26px;
    line-height: 1.1;
    color: {C["ink"]};
}}
.kpi-card.tone-bad .kpi-value {{ color: {C["bad_text"]}; }}
.kpi-card.tone-warn .kpi-value {{ color: {C["warn_text"]}; }}
.kpi-card.tone-good .kpi-value {{ color: {C["good_text"]}; }}
.kpi-value.small {{ font-size: 20px; line-height: 1.2; }}
.kpi-delta {{ margin: 0; font-size: 11.5px; font-weight: 600; line-height: 1.3; }}
.kpi-delta.up {{ color: {C["good_text"]}; }}
.kpi-delta.down {{ color: {C["bad_text"]}; }}
.kpi-note {{ margin: 0; font-size: 11.5px; font-weight: 600; color: {C["muted"]}; }}
.kpi-sub {{ margin: 2px 0 0 0; font-size: 11px; color: {C["muted"]}; line-height: 1.35; }}
.kpi-status {{
    display: inline-block;
    font-size: 9.5px;
    font-weight: 700;
    letter-spacing: .05em;
    text-transform: uppercase;
    border-radius: 20px;
    padding: 2px 7px;
    line-height: 1.35;
}}
.kpi-status.bad {{ background: #FEE4E2; color: {C["bad_text"]}; }}
.kpi-status.warn {{ background: #FEF0C7; color: {C["warn_text"]}; }}
.kpi-status.good {{ background: #D1FADF; color: {C["good_text"]}; }}

/* ---------- chart cards ---------- */
.chart-head {{ margin-bottom: 2px; }}
.chart-head h3 {{
    margin: 0;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 13.5px;
    font-weight: 700;
    line-height: 1.35;
    color: {C["ink"]};
}}
.chart-sub {{
    margin: 3px 0 0 0;
    font-size: 10.5px;
    line-height: 1.4;
    color: {C["muted"]};
}}
div[data-testid="stPlotlyChart"] {{ margin-top: 0; }}

.st-key-panel_revenue,
.st-key-panel_churn,
.st-key-panel_year,
.st-key-panel_type,
.st-key-panel_wilayah,
.st-key-panel_orderband,
.st-key-panel_jenisorder,
.st-key-panel_pareto,
.st-key-panel_accounts,
.st-key-p2_scatter,
.st-key-p2_bands,
.st-key-p2_drivers,
.st-key-p2_segments,
.st-key-p2_models,
.st-key-p2_table,
.st-key-p2_forecast,
.st-key-p2_wape,
.st-key-p2_ftable,
.st-key-p2_season {{
    background: {C["surface"]} !important;
    border: 1px solid {C["border"]} !important;
    border-radius: 12px !important;
    box-sizing: border-box !important;
    box-shadow: 0 1px 2px rgba(15, 23, 42, .05), 0 4px 12px rgba(15, 23, 42, .03) !important;
}}

.st-key-p2_wape,
.st-key-p2_ftable {{ min-height: 350px !important; }}
.st-key-p2_scatter,
.st-key-p2_bands {{ min-height: 366px !important; }}
.st-key-panel_pareto,
.st-key-panel_accounts {{ min-height: 340px !important; }}

.metric-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 11.5px;
}}
.metric-table th {{
    text-align: right;
    color: {C["muted"]};
    font-weight: 600;
    padding: 5px 4px;
    border-bottom: 1px solid {C["border"]};
}}
.metric-table td {{
    text-align: right;
    padding: 5px 4px;
    border-bottom: 1px solid #EEF2F6;
    color: {C["ink"]};
}}
.metric-table th:first-child,
.metric-table td:first-child {{ text-align: left; }}
.metric-table tr.recommended td {{ font-weight: 700; }}

.share-wrap {{
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 7px;
}}
.share-track {{
    width: 58px;
    height: 5px;
    background: {C["primary_soft"]};
    border-radius: 99px;
    overflow: hidden;
    flex: 0 0 58px;
}}
.share-fill {{
    display: block;
    height: 100%;
    background: {C["primary"]};
    border-radius: 99px;
}}
.share-flag {{
    font-size: 9px;
    font-weight: 700;
    color: {C["warn_text"]};
    background: {C["warn_tint"]};
    border-radius: 4px;
    padding: 1px 4px;
    white-space: nowrap;
}}

.page-foot {{
    margin-top: 4px;
    font-size: 11px;
    color: {C["muted"]};
    line-height: 1.5;
}}

@media (max-width: 1100px) {{
    .alert-strip {{ grid-template-columns: 1fr; }}
}}
"""


def inject() -> None:
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def logo() -> str:
    return f"""
    <div class="side-logo">
      <svg width="40" height="40" viewBox="0 0 40 40" aria-hidden="true">
        <rect width="40" height="40" rx="8" fill="{C["brand"]}"></rect>
        <path d="M9 28V18l11-8 11 8v10M15 28v-7h10v7" fill="none" stroke="{C["ink"]}"
              stroke-width="2.4" stroke-linejoin="round"></path>
      </svg>
      <div>
        <p class="name">Graha Material</p>
        <p class="sub">Nusantara, BI 2026</p>
      </div>
    </div>
    <div class="side-rule"></div>
    """


def delta_line(
    delta: float | None,
    compare_label: str,
    good_when: str = "up",
    unit: str = "%",
    decimals: int = 2,
) -> str:
    if delta is None:
        return '<p class="kpi-sub">Pembanding belum tersedia</p>'
    positive = delta > 0
    good = (positive and good_when == "up") or ((not positive) and good_when == "down")
    cls = "up" if good else "down"
    arrow = "▲" if positive else "▼"
    num = f"{abs(delta):.{decimals}f}".replace(".", ",")
    suffix = "%" if unit == "%" else " poin"
    return f'<p class="kpi-delta {cls}">{arrow} {num}{suffix} vs {compare_label}</p>'


def kpi_card(
    label: str,
    value: str,
    delta_html: str = "",
    sub: str = "",
    tone: str = "neutral",
    small: bool = False,
) -> str:
    tone_cls = f" tone-{tone}" if tone != "neutral" else ""
    value_cls = " small" if small else ""
    sub_html = f'<p class="kpi-sub">{sub}</p>' if sub else ""
    return f"""
    <div class="kpi-card{tone_cls}">
      <p class="kpi-label">{label}</p>
      <p class="kpi-value{value_cls}">{value}</p>
      {delta_html}
      {sub_html}
    </div>
    """


def chart_head(title: str, sub: str = "") -> str:
    title_html = html.escape(title)
    sub_html = f'<p class="chart-sub">{html.escape(sub)}</p>' if sub else ""
    return f'<div class="chart-head"><h3>{title_html}</h3>{sub_html}</div>'



