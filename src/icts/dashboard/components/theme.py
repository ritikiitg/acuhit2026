"""
Premium Theme — Custom CSS injection for dark glassmorphism design v2.

Ultra-premium dark theme with animated gradients, particle effects,
staggered card animations, neon glows, and smooth transitions.
"""

from __future__ import annotations

import streamlit as st

# ── Color Palette ────────────────────────────────────────────────────
COLORS = {
    "bg_primary": "#060a1e",
    "bg_secondary": "#0d1133",
    "bg_card": "rgba(13, 17, 51, 0.65)",
    "bg_card_hover": "rgba(25, 32, 75, 0.85)",
    "accent_blue": "#4f8cff",
    "accent_cyan": "#00d4ff",
    "accent_purple": "#7c5cff",
    "accent_pink": "#ff5c93",
    "accent_green": "#00e68a",
    "accent_orange": "#ff9f43",
    "accent_red": "#ff4757",
    "accent_yellow": "#ffd32a",
    "text_primary": "#e8eaf6",
    "text_secondary": "#9fa8da",
    "text_muted": "#5c6bc0",
    "border": "rgba(79, 140, 255, 0.12)",
    "border_glow": "rgba(79, 140, 255, 0.35)",
    "gradient_1": "linear-gradient(135deg, #4f8cff 0%, #7c5cff 100%)",
    "gradient_2": "linear-gradient(135deg, #00d4ff 0%, #4f8cff 100%)",
    "gradient_3": "linear-gradient(135deg, #ff5c93 0%, #ff9f43 100%)",
    "gradient_success": "linear-gradient(135deg, #00e68a 0%, #00d4ff 100%)",
    "gradient_danger": "linear-gradient(135deg, #ff4757 0%, #ff5c93 100%)",
    "gradient_warning": "linear-gradient(135deg, #ff9f43 0%, #ffd32a 100%)",
}

# Severity color mapping
SEVERITY_COLORS = {
    "low": COLORS["accent_blue"],
    "medium": COLORS["accent_orange"],
    "high": COLORS["accent_pink"],
    "critical": COLORS["accent_red"],
}

DIRECTION_COLORS = {
    "improving": COLORS["accent_green"],
    "stable": COLORS["accent_blue"],
    "worsening": COLORS["accent_red"],
}


def inject_custom_css() -> None:
    """Inject the premium dark glassmorphism CSS theme v2."""
    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&display=swap');

    /* ── Global Reset ──────────────────────────────────────────── */
    .stApp {{
        background: {COLORS['bg_primary']};
        background-image:
            radial-gradient(ellipse at 20% 50%, rgba(79,140,255,0.06) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 20%, rgba(124,92,255,0.05) 0%, transparent 50%),
            radial-gradient(ellipse at 50% 80%, rgba(0,212,255,0.04) 0%, transparent 50%);
        color: {COLORS['text_primary']};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    .stApp > header {{
        background: transparent !important;
    }}

    /* ── Sidebar ───────────────────────────────────────────────── */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {COLORS['bg_secondary']} 0%, {COLORS['bg_primary']} 100%) !important;
        border-right: 1px solid {COLORS['border']};
    }}

    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {{
        color: {COLORS['text_primary']} !important;
    }}

    [data-testid="stSidebar"] .stRadio > div {{
        gap: 2px !important;
    }}

    [data-testid="stSidebar"] .stRadio label {{
        color: {COLORS['text_secondary']} !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        padding: 10px 16px !important;
        border-radius: 12px !important;
        cursor: pointer;
    }}

    [data-testid="stSidebar"] .stRadio label:hover {{
        color: {COLORS['accent_cyan']} !important;
        background: rgba(0, 212, 255, 0.08) !important;
        transform: translateX(4px);
    }}

    [data-testid="stSidebar"] .stRadio [aria-checked="true"] + label,
    [data-testid="stSidebar"] .stRadio label[data-checked="true"] {{
        color: {COLORS['accent_cyan']} !important;
        background: rgba(0, 212, 255, 0.12) !important;
        border-left: 3px solid {COLORS['accent_cyan']};
    }}

    /* ── Glass Cards ───────────────────────────────────────────── */
    .glass-card {{
        background: {COLORS['bg_card']};
        backdrop-filter: blur(24px);
        -webkit-backdrop-filter: blur(24px);
        border: 1px solid {COLORS['border']};
        border-radius: 20px;
        padding: 28px;
        margin-bottom: 20px;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }}

    .glass-card::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        border-radius: 20px;
        padding: 1px;
        background: linear-gradient(135deg, rgba(79,140,255,0.15), transparent 60%);
        -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
        -webkit-mask-composite: xor;
        mask-composite: exclude;
        pointer-events: none;
    }}

    .glass-card:hover {{
        background: {COLORS['bg_card_hover']};
        border-color: {COLORS['border_glow']};
        box-shadow: 0 8px 40px rgba(79, 140, 255, 0.1), 0 0 80px rgba(79, 140, 255, 0.03);
        transform: translateY(-3px);
    }}

    /* ── KPI Cards ─────────────────────────────────────────────── */
    .kpi-card {{
        background: {COLORS['bg_card']};
        backdrop-filter: blur(20px);
        border: 1px solid {COLORS['border']};
        border-radius: 20px;
        padding: 22px 24px;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }}

    .kpi-card::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        border-radius: 20px 20px 0 0;
    }}

    .kpi-card.blue::before {{ background: {COLORS['gradient_2']}; }}
    .kpi-card.purple::before {{ background: {COLORS['gradient_1']}; }}
    .kpi-card.green::before {{ background: {COLORS['gradient_success']}; }}
    .kpi-card.pink::before {{ background: {COLORS['gradient_3']}; }}
    .kpi-card.orange::before {{ background: {COLORS['gradient_warning']}; }}
    .kpi-card.cyan::before {{ background: linear-gradient(135deg, #00d4ff 0%, #00e68a 100%); }}

    .kpi-card:hover {{
        transform: translateY(-5px);
        box-shadow: 0 16px 48px rgba(79, 140, 255, 0.12);
        border-color: {COLORS['border_glow']};
    }}

    .kpi-value {{
        font-size: 2.4rem;
        font-weight: 900;
        background: {COLORS['gradient_2']};
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 10px 0 6px;
        line-height: 1.1;
        font-family: 'JetBrains Mono', 'Inter', monospace;
    }}

    .kpi-label {{
        font-size: 0.78rem;
        color: {COLORS['text_muted']};
        text-transform: uppercase;
        letter-spacing: 2px;
        font-weight: 600;
    }}

    .kpi-delta {{
        font-size: 0.78rem;
        font-weight: 700;
        margin-top: 6px;
        font-family: 'JetBrains Mono', monospace;
    }}

    .kpi-delta.positive {{ color: {COLORS['accent_green']}; }}
    .kpi-delta.negative {{ color: {COLORS['accent_red']}; }}

    /* ── Alert Cards ───────────────────────────────────────────── */
    .alert-card {{
        background: {COLORS['bg_card']};
        backdrop-filter: blur(20px);
        border-left: 4px solid;
        border-radius: 0 16px 16px 0;
        padding: 18px 24px;
        margin-bottom: 14px;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    }}

    .alert-card.low {{ border-left-color: {COLORS['accent_blue']}; }}
    .alert-card.medium {{ border-left-color: {COLORS['accent_orange']}; }}
    .alert-card.high {{ border-left-color: {COLORS['accent_pink']}; }}
    .alert-card.critical {{
        border-left-color: {COLORS['accent_red']};
        background: rgba(255, 71, 87, 0.06);
    }}

    .alert-card:hover {{
        transform: translateX(6px);
        box-shadow: 0 4px 24px rgba(0,0,0,0.25);
    }}

    /* ── Severity Badges ───────────────────────────────────────── */
    .badge {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 14px;
        border-radius: 24px;
        font-size: 0.68rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.2px;
    }}

    .badge.low {{ background: rgba(79,140,255,0.15); color: {COLORS['accent_blue']}; }}
    .badge.medium {{ background: rgba(255,159,67,0.15); color: {COLORS['accent_orange']}; }}
    .badge.high {{ background: rgba(255,92,147,0.15); color: {COLORS['accent_pink']}; }}
    .badge.critical {{
        background: rgba(255,71,87,0.15);
        color: {COLORS['accent_red']};
        animation: badge-pulse 2s ease infinite;
    }}
    .badge.improving {{ background: rgba(0,230,138,0.15); color: {COLORS['accent_green']}; }}
    .badge.stable {{ background: rgba(79,140,255,0.15); color: {COLORS['accent_blue']}; }}
    .badge.worsening {{
        background: rgba(255,71,87,0.15);
        color: {COLORS['accent_red']};
        animation: badge-pulse 2s ease infinite;
    }}

    @keyframes badge-pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.6; }}
    }}

    /* ── Headers ────────────────────────────────────────────────── */
    .page-header {{
        font-size: 2.4rem;
        font-weight: 900;
        background: {COLORS['gradient_1']};
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
        letter-spacing: -0.5px;
    }}

    .page-subtitle {{
        color: {COLORS['text_secondary']};
        font-size: 1.05rem;
        margin-bottom: 28px;
        font-weight: 400;
        line-height: 1.6;
        max-width: 800px;
    }}

    .section-header {{
        color: {COLORS['text_primary']};
        font-weight: 700;
        font-size: 1.15rem;
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 16px;
    }}

    /* ── Progress / Score Bars ─────────────────────────────────── */
    .score-bar {{
        height: 8px;
        border-radius: 4px;
        background: rgba(255,255,255,0.05);
        overflow: hidden;
        margin: 8px 0;
    }}

    .score-bar-fill {{
        height: 100%;
        border-radius: 4px;
        transition: width 1.2s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
    }}

    .score-bar-fill::after {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        animation: shimmer-bar 2s infinite;
    }}

    @keyframes shimmer-bar {{
        0% {{ transform: translateX(-100%); }}
        100% {{ transform: translateX(100%); }}
    }}

    /* ── Data Tables ───────────────────────────────────────────── */
    .stDataFrame {{
        border: 1px solid {COLORS['border']} !important;
        border-radius: 16px !important;
        overflow: hidden !important;
    }}

    /* ── Buttons ────────────────────────────────────────────────── */
    .stButton > button {{
        background: {COLORS['gradient_1']} !important;
        color: white !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 14px 32px !important;
        font-weight: 700 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1) !important;
        letter-spacing: 0.5px;
        font-size: 0.9rem !important;
        position: relative;
        overflow: hidden;
    }}

    .stButton > button:hover {{
        transform: translateY(-3px) !important;
        box-shadow: 0 12px 36px rgba(79, 140, 255, 0.35) !important;
    }}

    .stButton > button:active {{
        transform: translateY(-1px) !important;
    }}

    /* ── Select boxes ──────────────────────────────────────────── */
    .stSelectbox > div > div {{
        background: {COLORS['bg_card']} !important;
        border: 1px solid {COLORS['border']} !important;
        border-radius: 14px !important;
        color: {COLORS['text_primary']} !important;
    }}

    .stMultiSelect > div > div {{
        background: {COLORS['bg_card']} !important;
        border: 1px solid {COLORS['border']} !important;
        border-radius: 14px !important;
    }}

    /* ── Metrics ───────────────────────────────────────────────── */
    [data-testid="stMetric"] {{
        background: {COLORS['bg_card']};
        border: 1px solid {COLORS['border']};
        border-radius: 16px;
        padding: 18px;
        transition: all 0.3s ease;
    }}

    [data-testid="stMetric"]:hover {{
        border-color: {COLORS['border_glow']};
    }}

    /* ── Animations ────────────────────────────────────────────── */
    @keyframes fadeInUp {{
        from {{ opacity: 0; transform: translateY(24px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}

    .fade-in {{
        animation: fadeInUp 0.7s cubic-bezier(0.4, 0, 0.2, 1) forwards;
    }}

    .fade-in-d1 {{ animation: fadeInUp 0.7s cubic-bezier(0.4, 0, 0.2, 1) 0.1s forwards; opacity: 0; }}
    .fade-in-d2 {{ animation: fadeInUp 0.7s cubic-bezier(0.4, 0, 0.2, 1) 0.2s forwards; opacity: 0; }}
    .fade-in-d3 {{ animation: fadeInUp 0.7s cubic-bezier(0.4, 0, 0.2, 1) 0.3s forwards; opacity: 0; }}
    .fade-in-d4 {{ animation: fadeInUp 0.7s cubic-bezier(0.4, 0, 0.2, 1) 0.4s forwards; opacity: 0; }}

    @keyframes pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.4; }}
    }}

    .pulse {{ animation: pulse 2s ease-in-out infinite; }}

    @keyframes glow-pulse {{
        0%, 100% {{ box-shadow: 0 0 8px rgba(0,230,138,0.4); }}
        50% {{ box-shadow: 0 0 16px rgba(0,230,138,0.7); }}
    }}

    .status-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
        animation: glow-pulse 2s ease-in-out infinite;
    }}

    .status-dot.green {{ background: {COLORS['accent_green']}; }}
    .status-dot.cyan {{ background: {COLORS['accent_cyan']}; box-shadow: 0 0 8px rgba(0,212,255,0.4); }}
    .status-dot.orange {{ background: {COLORS['accent_orange']}; box-shadow: 0 0 8px rgba(255,159,67,0.4); }}

    /* ── Scrollbar ─────────────────────────────────────────────── */
    ::-webkit-scrollbar {{ width: 5px; }}
    ::-webkit-scrollbar-track {{ background: {COLORS['bg_primary']}; }}
    ::-webkit-scrollbar-thumb {{
        background: {COLORS['text_muted']};
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{ background: {COLORS['accent_blue']}; }}

    /* ── Hide Streamlit branding ───────────────────────────────── */
    #MainMenu {{ visibility: hidden; }}
    footer {{ visibility: hidden; }}

    /* ── Spinner ───────────────────────────────────────────────── */
    .stSpinner > div {{
        border-top-color: {COLORS['accent_cyan']} !important;
    }}

    /* ── Dividers ──────────────────────────────────────────────── */
    hr {{
        border-color: {COLORS['border']} !important;
        opacity: 0.5;
    }}

    /* ── Expander ──────────────────────────────────────────────── */
    .streamlit-expanderHeader {{
        background: {COLORS['bg_card']} !important;
        border: 1px solid {COLORS['border']} !important;
        border-radius: 12px !important;
    }}

    /* ── Alert Cards ───────────────────────────────────────────── */
    .alert-card {{
        background: {COLORS['bg_card']};
        border: 1px solid {COLORS['border']};
        border-radius: 16px;
        padding: 18px 22px;
        margin-bottom: 14px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        border-left: 4px solid {COLORS['accent_blue']};
    }}

    .alert-card:hover {{
        background: {COLORS['bg_card_hover']};
        border-color: {COLORS['border_glow']};
        box-shadow: 0 6px 30px rgba(79, 140, 255, 0.08);
        transform: translateX(4px);
    }}

    .alert-card.low {{
        border-left-color: {COLORS['accent_blue']};
    }}

    .alert-card.medium {{
        border-left-color: {COLORS['accent_orange']};
    }}

    .alert-card.high {{
        border-left-color: {COLORS['accent_pink']};
        background: rgba(255, 92, 147, 0.04);
    }}

    .alert-card.critical {{
        border-left-color: {COLORS['accent_red']};
        background: rgba(255, 71, 87, 0.06);
        box-shadow: 0 0 20px rgba(255, 71, 87, 0.08);
    }}

    .alert-card.critical:hover {{
        box-shadow: 0 0 30px rgba(255, 71, 87, 0.15);
    }}

    /* ── File Upload ───────────────────────────────────────────── */
    .stFileUploader {{
        border: 2px dashed {COLORS['border']} !important;
        border-radius: 16px !important;
        padding: 20px !important;
        transition: all 0.3s ease;
    }}

    .stFileUploader:hover {{
        border-color: {COLORS['accent_cyan']} !important;
    }}
    </style>
    """, unsafe_allow_html=True)


def render_kpi_card(label: str, value: str, color: str = "blue", delta: str = "", delta_positive: bool = True, delay: int = 0) -> str:
    """Render a premium KPI card HTML with optional staggered animation."""
    delta_html = ""
    if delta:
        cls = "positive" if delta_positive else "negative"
        arrow = "↑" if delta_positive else "↓"
        delta_html = f'<div class="kpi-delta {cls}">{arrow} {delta}</div>'

    anim_class = f"fade-in-d{delay}" if delay > 0 else "fade-in"

    return f"""
    <div class="kpi-card {color} {anim_class}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        {delta_html}
    </div>
    """


def render_glass_card(title: str, content: str, icon: str = "", delay: int = 0) -> str:
    """Render a glass card with title, icon, and content."""
    anim_class = f"fade-in-d{delay}" if delay > 0 else "fade-in"
    icon_html = f'<span style="font-size: 1.3rem; margin-right: 8px;">{icon}</span>' if icon else ""

    return f"""
    <div class="glass-card {anim_class}">
        <div class="section-header">{icon_html}{title}</div>
        <div style="color: {COLORS['text_secondary']}; line-height: 1.6;">{content}</div>
    </div>
    """


def render_alert_card(severity: str, claim: str, finding: str, risk: float, patient_id: str = "") -> str:
    """Render a contradiction alert card."""
    patient_html = f'<span style="color: {COLORS["text_muted"]}; font-size: 0.78rem; font-family: JetBrains Mono, monospace;">{patient_id}</span>' if patient_id else ""

    sev_icon = {"low": "ℹ️", "medium": "⚠️", "high": "🔴", "critical": "🚨"}.get(severity, "⚠️")

    return (
        f'<div class="alert-card {severity} fade-in">'
        f'<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">'
        f'<div style="display: flex; align-items: center; gap: 10px;">'
        f'<span>{sev_icon}</span>'
        f'<span class="badge {severity}">{severity.upper()}</span>'
        f'{patient_html}'
        f'</div>'
        f'<span style="color: {COLORS["accent_red"]}; font-weight: 700; font-size: 0.85rem; font-family: JetBrains Mono, monospace;">+{risk:.0%} risk</span>'
        f'</div>'
        f'<div style="color: {COLORS["text_primary"]}; font-size: 0.92rem; margin-bottom: 6px;">'
        f'<strong>Note claims:</strong> {claim}'
        f'</div>'
        f'<div style="color: {COLORS["accent_orange"]}; font-size: 0.88rem;">'
        f'<strong>Data shows:</strong> {finding}'
        f'</div>'
        f'</div>'
    )


def render_score_bar(score: float, color: str = "") -> str:
    """Render a horizontal score bar (0-100) with shimmer animation."""
    if not color:
        if score >= 70:
            color = COLORS['accent_green']
        elif score >= 40:
            color = COLORS['accent_orange']
        else:
            color = COLORS['accent_red']

    return f"""
    <div class="score-bar">
        <div class="score-bar-fill" style="width: {score}%; background: {color};"></div>
    </div>
    """


def render_badge(text: str, badge_class: str = "") -> str:
    """Render a badge."""
    return f'<span class="badge {badge_class}">{text}</span>'


def render_stat_row(label: str, value: str, icon: str = "", color: str = "") -> str:
    """Render a single stat row for inline display."""
    color = color or COLORS['text_primary']
    icon_html = f'<span style="margin-right: 6px;">{icon}</span>' if icon else ""
    return f"""
    <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid {COLORS['border']};">
        <span style="color: {COLORS['text_secondary']}; font-size: 0.88rem;">{icon_html}{label}</span>
        <span style="color: {color}; font-weight: 700; font-family: 'JetBrains Mono', monospace; font-size: 0.92rem;">{value}</span>
    </div>
    """
