import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from html import escape as html_escape
import gspread
from google.oauth2.service_account import Credentials
import plotly.express as px
from datetime import datetime, date, timedelta
import numpy as np

# --- 1. SET COMPACT GLOBAL CONFIG ---
st.set_page_config(
    page_title="Vee Repairs - Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- 2. PREMIUM EXECUTIVE THEME & INTERFACE CUSTOMIZATION ---
st.config.set_option("theme.backgroundColor", "#f7f8fa")
st.config.set_option("theme.secondaryBackgroundColor", "#ffffff")
st.config.set_option("theme.textColor", "#111827")
st.config.set_option("theme.primaryColor", "#eab308")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --vr-ink: #111827;
    --vr-muted: #64748b;
    --vr-line: #e5e7eb;
    --vr-soft: #f8fafc;
    --vr-yellow: #eab308;
    --vr-yellow-soft: #fef9c3;
    --vr-green: #16a34a;
    --vr-red: #dc2626;
    --vr-amber: #ca8a04;
}

html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"],
[data-testid="stSidebar"], button, input, textarea, select {
    font-family: 'Inter', sans-serif !important;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(circle at 90% 0%, rgba(234,179,8,.055), transparent 25%),
        #f7f8fa;
}

[data-testid="stHeader"] { background: transparent !important; }
.block-container { padding-top: 1.25rem !important; padding-bottom: 3rem !important; max-width: 1500px; }
div[data-testid="stBlock"] { padding: 0 !important; }

.vr-header {
    background: rgba(255,255,255,.96);
    border: 1px solid var(--vr-line);
    border-radius: 18px;
    padding: 18px 22px;
    margin-bottom: 14px;
    box-shadow: 0 8px 30px rgba(15,23,42,.045);
}
.vr-brand { display:flex; align-items:center; gap:15px; }
.vr-brand img { width:58px; height:58px; object-fit:contain; }
.vr-eyebrow {
    color:#a16207; font-size:10px; font-weight:800;
    letter-spacing:1.35px; text-transform:uppercase; margin-bottom:3px;
}
.vr-title { color:var(--vr-ink); font-size:25px; line-height:1.15; font-weight:800; letter-spacing:-.6px; }
.vr-subtitle { color:var(--vr-muted); font-size:12px; margin-top:5px; }
.vr-status {
    display:inline-flex; align-items:center; gap:7px;
    padding:7px 11px; border-radius:999px;
    background:#f0fdf4; border:1px solid #bbf7d0;
    color:#166534; font-size:11px; font-weight:700;
}
.vr-dot { width:7px; height:7px; border-radius:50%; background:#22c55e; display:inline-block; }

.vr-section {
    display:flex; align-items:flex-end; justify-content:space-between;
    margin:24px 0 10px;
}
.vr-section-title { font-size:15px; font-weight:800; color:var(--vr-ink); letter-spacing:-.15px; }
.vr-section-note { font-size:11px; color:#94a3b8; }

.vr-filter {
    background:#fff; border:1px solid var(--vr-line); border-radius:14px;
    padding:11px 14px 4px; margin:2px 0 14px;
    box-shadow:0 3px 15px rgba(15,23,42,.025);
}
.vr-filter-label {
    color:#94a3b8; font-size:9px; font-weight:800;
    text-transform:uppercase; letter-spacing:1px; margin-bottom:2px;
}

.metric-box {
    background:#fff; border:1px solid var(--vr-line); border-radius:14px;
    padding:17px 18px; min-height:105px;
    box-shadow:0 5px 20px rgba(15,23,42,.035);
    transition:transform .15s ease, box-shadow .15s ease;
}
.metric-box:hover { transform:translateY(-1px); box-shadow:0 8px 25px rgba(15,23,42,.065); }
.metric-label {
    color:#64748b !important; font-size:9px; font-weight:800;
    text-transform:uppercase; letter-spacing:.8px;
}
.metric-number { color:var(--vr-ink) !important; font-size:25px; font-weight:800; letter-spacing:-.6px; margin-top:6px; }
.metric-caption { color:#94a3b8; font-size:10px; margin-top:4px; }

.breakdown-strip {
    background:#fff; border:1px solid var(--vr-line); border-left:4px solid #facc15;
    border-radius:13px; padding:13px 15px; margin:10px 0;
    box-shadow:0 3px 14px rgba(15,23,42,.025);
}
.breakdown-title {
    color:var(--vr-ink); font-size:10px; font-weight:800;
    text-transform:uppercase; letter-spacing:.8px; display:block; margin-bottom:8px;
}
.breakdown-sub-box { display:flex; flex-wrap:wrap; gap:7px; align-items:center; }
.breakdown-item {
    font-size:11px; color:#334155; font-weight:600; background:#f8fafc;
    padding:5px 9px; border-radius:7px; border:1px solid #e2e8f0;
}

.section-header {
    color:var(--vr-ink) !important; font-size:15px; font-weight:800;
    letter-spacing:-.15px; margin:5px 0 10px;
}
[data-testid="stDataFrame"] {
    border:1px solid var(--vr-line); border-radius:12px; overflow:hidden;
    box-shadow:0 3px 16px rgba(15,23,42,.025);
}
[data-testid="stDataFrame"] [role="columnheader"] {
    background:#f8fafc !important; color:#475569 !important;
    font-weight:800 !important; font-size:11px !important;
}
[data-testid="stDataFrame"] [role="gridcell"] { font-size:11px !important; }
div[data-testid="stTable"] th { background:#fef9c3 !important; color:#334155 !important; }
[data-testid="stRadio"] { margin: -4px 0 5px 0 !important; }
[data-testid="stRadio"] > label { font-size:10px !important; font-weight:700 !important; color:#64748b !important; margin-bottom:2px !important; }
[data-testid="stRadio"] [role="radiogroup"] { gap:12px !important; }
[data-testid="stRadio"] [role="radio"] { font-size:10px !important; }

.stTabs [data-baseweb="tab-list"] {
    gap:5px; background:#fff; border:1px solid var(--vr-line);
    padding:5px; border-radius:14px; box-shadow:0 4px 18px rgba(15,23,42,.035);
}
.stTabs [data-baseweb="tab"] {
    height:43px; padding:0 17px; border-radius:10px;
    color:#64748b; font-size:11px; font-weight:700;
}
.stTabs [aria-selected="true"] {
    background:#111827 !important; color:#fff !important;
}
.stTabs [data-baseweb="tab-highlight"] { display:none; }

.stButton > button {
    border:1px solid #d1d5db !important; border-radius:9px !important;
    font-weight:700 !important; font-size:11px !important;
    min-height:38px; background:#fff !important; color:#374151 !important;
}
.stButton > button:hover { border-color:#eab308 !important; color:#92400e !important; }

[data-testid="stSelectbox"] label, [data-testid="stTextInput"] label {
    color:#64748b !important; font-size:10px !important; font-weight:700 !important;
}
[data-baseweb="select"] > div {
    border-radius:9px !important; border-color:#e5e7eb !important; min-height:38px;
}

.vr-login-wrap { max-width:460px; margin:7vh auto 0; }
.login-card {
    background:#fff; border:1px solid var(--vr-line); border-radius:22px;
    padding:38px 40px; box-shadow:0 18px 55px rgba(15,23,42,.08); text-align:center;
}
.logo-container { display:flex; justify-content:center; margin-bottom:17px; }
.login-header { font-size:23px; font-weight:800; color:var(--vr-ink); letter-spacing:-.4px; }
.login-subtitle { font-size:12px; color:#64748b; margin:7px 0 22px; }
.login-badge {
    display:inline-block; padding:5px 9px; border-radius:999px;
    background:var(--vr-yellow-soft); color:#854d0e; font-size:9px;
    font-weight:800; text-transform:uppercase; letter-spacing:.9px; margin-bottom:14px;
}
</style>
""", unsafe_allow_html=True)

# Active Asset Links
DASHBOARD_LOGO_URL = "https://raw.githubusercontent.com/dataanalystsparta-netizen/logos/refs/heads/main/vee.png"
LOGIN_LOGO_URL = "https://raw.githubusercontent.com/dataanalystsparta-netizen/logos/refs/heads/main/vee.png"

# Workbook Config
SHEET_ID = '1dUqj3sp5Jva_nYjMzPyGAM6wwNfFINF6IRj5Z94FScU'
# Historical sales (2021–2025) are stored in a separate tab in the same workbook.
HISTORICAL_SALES_WORKSHEET_GID = int(st.secrets.get('HISTORICAL_SALES_WORKSHEET_GID', '1916879171'))
# Separate worksheet containing renewal transactions; every valid-agent record
# from this sheet is classified as Renewal in Sales Classification.
RENEWAL_SALES_WORKSHEET_GID = int(st.secrets.get('RENEWAL_SALES_WORKSHEET_GID', '948890707'))
SCOPES = ['https://www.googleapis.com/auth/spreadsheets', 'https://www.googleapis.com/auth/drive']

# --- 3. SECURE AUTHENTICATION & AUDIT TRAIL LOG SYSTEM ---
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "logged_login" not in st.session_state:
    st.session_state["logged_login"] = False

def log_login_event(email):
    try:
        creds_dict = dict(st.secrets["gcp_service_account"])
        creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
        client = gspread.authorize(creds)
        ss = client.open_by_key(SHEET_ID)
        try:
            log_sheet = ss.worksheet('logins')
        except gspread.exceptions.WorksheetNotFound:
            log_sheet = ss.add_worksheet(title='logins', rows='100', cols='3')
            log_sheet.append_row(['Timestamp', 'User Corporate Email', 'Activity Profile Status'])
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_sheet.append_row([current_time, email, 'Login Success'])
    except Exception:
        pass

def check_login():
    email_input = st.session_state["login_email"].strip().lower()
    password_input = st.session_state["login_password"].strip()
    allowed_users = st.secrets.get("users", {})
    if email_input in allowed_users and str(allowed_users[email_input]) == password_input:
        st.session_state["authenticated"] = True
        st.session_state["user_email"] = email_input
        del st.session_state["login_password"]
    else:
        st.error("Invalid email pattern or matching verification credentials.")

if not st.session_state["authenticated"]:
    st.session_state["logged_login"] = False
    st.markdown(f"""
        <div class="vr-login-wrap">
            <div class="login-card">
                <div class="logo-container">
                    <img src="{LOGIN_LOGO_URL}" width="92" style="display:block;margin:0 auto;">
                </div>
                <div class="login-badge">Secure Business Dashboard</div>
                <div class="login-header">Vee Repairs</div>
                <div class="login-subtitle">Leads & Sales Intelligence · Sign in to continue</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    _, form_col, _ = st.columns([1, 1.2, 1])
    with form_col:
        with st.form(key="login_gateway_form"):
            st.text_input("Email Address", key="login_email", placeholder="name@veerepairs.com")
            st.text_input("Security Access Password", type="password", key="login_password", placeholder="••••••••")
            st.form_submit_button("Verify Identity & Connect", on_click=check_login, use_container_width=True)
    st.stop()

if st.session_state["authenticated"] and not st.session_state["logged_login"]:
    log_login_event(st.session_state["user_email"])
    st.session_state["logged_login"] = True

# --- 4. BACKEND CONSOLE METRIC PROCESSOR ---
def normalize_phone_string(series):
    return (
        series.astype(str)
        .str.strip()
        .str.replace(r'\.0$', '', regex=True)
        .str.replace(r'\D', '', regex=True)
    )


def _monthly_raw_number(value):
    """Read the leading numeric value from display strings such as £1,250.00 (8.5%)."""
    import re
    match = re.search(r"[-+]?(?:\d[\d,]*\.?\d*|\.\d+)", str(value))
    if not match:
        return None
    try:
        return float(match.group(0).replace(",", ""))
    except (TypeError, ValueError):
        return None


def _monthly_percentage(value):
    """Extract a percentage shown in parentheses, or return None when absent."""
    import re
    match = re.search(r"[\(\[]\s*([-+]?\d+(?:\.\d+)?)%", str(value))
    return float(match.group(1)) if match else None


def _monthly_cell_gradient(value, base_hex, mode="Based on %", value_min=None, value_max=None):
    """Return a white-to-status-colour gradient based on either raw values or percentages."""
    if mode == "Based on values":
        metric = _monthly_raw_number(value)
        if metric is None:
            return ""
        if value_min is None or value_max is None:
            normalized = 0.0
        elif value_max == value_min:
            normalized = 0.5
        else:
            normalized = (metric - value_min) / (value_max - value_min)
        normalized = max(0.0, min(1.0, normalized))
    else:
        metric = _monthly_percentage(value)
        # A cell without a displayed percentage (for example, the Sales count)
        # remains unfilled in percentage mode rather than implying a false rate.
        if metric is None:
            return ""
        normalized = max(0.0, min(100.0, metric)) / 100.0

    # Keep the light end visible while making higher values distinctly darker.
    strength = 0.12 + normalized * 0.78
    base = tuple(int(base_hex[i:i + 2], 16) for i in (1, 3, 5))
    rgb = tuple(round(255 - (255 - channel) * strength) for channel in base)
    return f"background-color: rgb({rgb[0]}, {rgb[1]}, {rgb[2]}); color: #172033;"


def style_monthly_summary(frame, status_colours, mode="Based on %", scale_frame=None, total=False):
    """Style monthly rows by raw values or percentages; keep TOTAL completely uncoloured."""
    import numpy as np

    styled = frame.style

    # TOTAL is rendered in its own one-row table. Keep it visually distinct with
    # bold text and a top border only; never apply a gradient or background fill.
    if total:
        return styled.set_properties(**{
            "font-weight": "800",
            "border-top": "2px solid #64748b",
            "background-color": "#ffffff",
            "color": "#172033",
        })

    # The scale must come exclusively from the monthly rows. Aggregate totals
    # must never influence the intensity assigned to individual months.
    scale_frame = scale_frame if scale_frame is not None else frame
    for column in frame.columns:
        # Month is a label, not a metric, so it is intentionally left uncoloured.
        if column in ("Month", "Agent"):
            continue

        colour = status_colours.get(column, "#3b82f6")
        values_for_scale = [
            _monthly_raw_number(value)
            for value in scale_frame[column].tolist()
        ] if mode == "Based on values" and column in scale_frame.columns else []
        values_for_scale = [v for v in values_for_scale if v is not None and np.isfinite(v)]
        value_min = min(values_for_scale) if values_for_scale else None
        value_max = max(values_for_scale) if values_for_scale else None

        # Styler.apply() works on pandas versions where applymap() is removed.
        styled = styled.apply(
            lambda values, c=colour, m=mode, lo=value_min, hi=value_max: [
                _monthly_cell_gradient(value, c, m, lo, hi) for value in values
            ],
            axis=0,
            subset=[column],
        )
    return styled.set_properties(**{"font-weight": "600"})


def _monthly_html_is_zero_metric(value, column):
    """Return True when a displayed metric's leading numeric value is zero."""
    if column in ("Month", "Agent"):
        return False
    number = _monthly_raw_number(value)
    return number is not None and abs(number) < 1e-12


def _monthly_html_display_value(value, column):
    """Format dates and display zero-valued metrics as a dash."""
    if column == "Month" and isinstance(value, (pd.Timestamp, datetime, date)):
        try:
            return pd.Timestamp(value).strftime("%b %Y")
        except Exception:
            pass
    if pd.isna(value):
        return "-"
    if _monthly_html_is_zero_metric(value, column):
        return "-"
    return str(value)


def _monthly_html_sort_value(value, column):
    """Provide a stable numeric sort key for the custom HTML summary table."""
    if column == "Month":
        try:
            return str(int(pd.Timestamp(value).timestamp() * 1000))
        except Exception:
            return str(value).casefold()
    number = _monthly_raw_number(value)
    if number is not None:
        return str(number)
    return str(value).casefold()


def _monthly_html_cell_style(value, column, status_colours, mode, scale_frame):
    """Return the same value/% gradient styling used by the Streamlit tables."""
    if column in ("Month", "Agent") or column not in scale_frame.columns:
        return ""

    import numpy as np

    base_colour = status_colours.get(column, "#3b82f6")
    values_for_scale = []
    if mode == "Based on values":
        values_for_scale = [
            _monthly_raw_number(item) for item in scale_frame[column].tolist()
        ]
        values_for_scale = [
            item for item in values_for_scale
            if item is not None and np.isfinite(item)
        ]
    value_min = min(values_for_scale) if values_for_scale else None
    value_max = max(values_for_scale) if values_for_scale else None
    return _monthly_cell_gradient(
        value, base_colour, mode=mode, value_min=value_min, value_max=value_max
    )


def render_expandable_monthly_summary(
    monthly_frame,
    total_frame,
    detail_frames,
    status_colours,
    gradient_mode,
    table_id,
    *,
    detail_first_column_label="Agent",
):
    """Render one compact month table with inline +/- agent-detail rows."""
    if monthly_frame.empty:
        st.info("No monthly records are available for this summary.")
        return

    main_columns = list(monthly_frame.columns)
    detail_columns = list(next(iter(detail_frames.values())).columns) if detail_frames else []
    if not detail_columns:
        detail_columns = ["Agent"] + [col for col in main_columns if col != "Month"]

    # Normalize lookup keys once so month row expansion is independent of Timestamp type.
    normalized_details = {}
    for key, frame in (detail_frames or {}).items():
        try:
            month_key = pd.Timestamp(key).strftime("%Y-%m")
        except Exception:
            month_key = str(key)
        normalized_details[month_key] = frame

    def render_data_cell(row, column, scale_frame, *, total=False, first_column=False):
        value = row.get(column, "")
        display_value = _monthly_html_display_value(value, column)
        cell_classes = []
        if first_column:
            cell_classes.append("name-cell")
        if total:
            cell_classes.append("total-cell")
        class_attr = f' class="{" ".join(cell_classes)}"' if cell_classes else ""

        style = ""
        if total:
            style = "background-color:#ffffff;color:#172033;font-weight:800;"
        elif _monthly_html_is_zero_metric(value, column):
            # Zero-value cells are deliberately neutral: show a dash on white,
            # without a status gradient in either colour mode.
            style = "background-color:#ffffff;color:#64748b;"
        else:
            gradient_style = _monthly_html_cell_style(
                value, column, status_colours, gradient_mode, scale_frame
            )
            if gradient_style:
                style = gradient_style

        style_attr = f' style="{style}"' if style else ""
        sort_value = _monthly_html_sort_value(value, column)
        sort_attr = f' data-sort="{html_escape(sort_value, quote=True)}"'
        return (
            f'<td{class_attr}{style_attr}{sort_attr}>'
            f'{html_escape(display_value)}</td>'
        )

    html_parts = [f"""<div class="vee-monthly-table-wrap">
      <table id="{html_escape(table_id, quote=True)}" class="vee-monthly-table">
        <thead><tr>
          <th class="expand-head" aria-label="Expand month details"></th>"""]

    for column in main_columns:
        label = "Month" if column == "Month" else str(column)
        html_parts.append(
            f'<th data-sort-index="{len(html_parts)}">{html_escape(label)}</th>'
        )
    html_parts.append('</tr></thead><tbody>')

    for row_index, (_, month_row) in enumerate(monthly_frame.iterrows()):
        month_value = month_row.get("Month", "")
        try:
            month_key = pd.Timestamp(month_value).strftime("%Y-%m")
            month_label = pd.Timestamp(month_value).strftime("%b %Y")
        except Exception:
            month_key = str(month_value)
            month_label = str(month_value)
        group_id = f"{table_id}-group-{row_index}"
        detail_frame = normalized_details.get(month_key, pd.DataFrame(columns=detail_columns))
        detail_frame = detail_frame if detail_frame is not None else pd.DataFrame(columns=detail_columns)

        html_parts.append(
            f'<tr class="monthly-parent-row" data-group="{html_escape(group_id, quote=True)}">'
            f'<td class="expand-cell"><button type="button" class="vee-expand-button" '
            f'data-group="{html_escape(group_id, quote=True)}" aria-expanded="false" '
            f'title="Expand agent-wise performance" aria-label="Expand {html_escape(month_label, quote=True)}">+</button></td>'
        )
        for col_index, column in enumerate(main_columns):
            html_parts.append(
                render_data_cell(
                    month_row, column, monthly_frame,
                    first_column=(col_index == 0),
                )
            )
        html_parts.append('</tr>')

        # Detail rows sit directly below their month row and are hidden until + is clicked.
        html_parts.append(
            f'<tr class="monthly-detail-row" data-parent="{html_escape(group_id, quote=True)}">'
            f'<td colspan="{len(main_columns) + 1}"><div class="vee-agent-detail-panel">'
            f'<div class="vee-agent-detail-heading">Agent-wise performance <span>{html_escape(month_label)}</span></div>'
        )
        if detail_frame.empty:
            html_parts.append('<div class="vee-agent-empty">No agent-level details are available for this month.</div>')
        else:
            html_parts.append('<div class="vee-agent-table-scroll"><table class="vee-agent-detail-table"><thead><tr>')
            for col_index, column in enumerate(detail_columns):
                heading = detail_first_column_label if column == "Agent" else str(column)
                html_parts.append(f'<th>{html_escape(heading)}</th>')
            html_parts.append('</tr></thead><tbody>')
            for _, detail_row in detail_frame.iterrows():
                html_parts.append('<tr>')
                for col_index, column in enumerate(detail_columns):
                    html_parts.append(
                        render_data_cell(
                            detail_row, column, detail_frame,
                            first_column=(col_index == 0),
                        )
                    )
                html_parts.append('</tr>')
            html_parts.append('</tbody></table></div>')
        html_parts.append('</div></td></tr>')

    # TOTAL remains at the bottom and is deliberately plain white with no gradient fill.
    if total_frame is not None and not total_frame.empty:
        for _, total_row in total_frame.iterrows():
            html_parts.append('<tr class="monthly-total-row"><td class="expand-cell"></td>')
            for col_index, column in enumerate(main_columns):
                html_parts.append(
                    render_data_cell(
                        total_row, column, monthly_frame,
                        total=True, first_column=(col_index == 0),
                    )
                )
            html_parts.append('</tr>')

    html_parts.append('</tbody></table></div>')

    # Inline CSS and JavaScript follow the same + / - row design as the supplied Sparta example.
    html_parts.append(r"""<style>
      html, body { margin:0; padding:0; background:transparent; font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif; color:#172033; }
      .vee-monthly-table-wrap { width:100%; overflow-x:auto; border:1px solid #e2e8f0; border-radius:12px; background:#fff; box-shadow:0 4px 16px rgba(15,23,42,.035); }
      table.vee-monthly-table { width:100%; min-width:850px; border-collapse:separate; border-spacing:0; font-size:12px; font-variant-numeric:tabular-nums; }
      .vee-monthly-table th { padding:11px 12px; background:#f8fafc; color:#475569; text-align:center; white-space:nowrap; font-size:10px; font-weight:800; letter-spacing:.035em; border-bottom:1px solid #dbe3ed; }
      .vee-monthly-table th[data-sort-index] { cursor:pointer; user-select:none; }
      .vee-monthly-table th[data-sort-index]:hover { background:#eef2f7; }
      .vee-monthly-table th[data-order="asc"]:after { content:"  ▲"; color:#64748b; font-size:9px; }
      .vee-monthly-table th[data-order="desc"]:after { content:"  ▼"; color:#64748b; font-size:9px; }
      .vee-monthly-table th.expand-head, .vee-monthly-table td.expand-cell { width:42px; min-width:42px; max-width:42px; padding:6px; text-align:center; }
      .vee-monthly-table td { padding:10px 12px; text-align:center; white-space:nowrap; color:#172033; border-bottom:1px solid #edf1f6; }
      .vee-monthly-table td.name-cell { text-align:left; font-weight:750; color:#1e293b; }
      .vee-monthly-table tr.monthly-parent-row:hover td { filter:brightness(.985); }
      .vee-expand-button { width:25px; height:25px; padding:0; display:inline-flex; align-items:center; justify-content:center; border:1px solid #cbd5e1; border-radius:7px; color:#334155; background:#fff; font-size:16px; line-height:1; font-weight:800; cursor:pointer; box-shadow:0 1px 2px rgba(15,23,42,.035); transition:background .12s ease,transform .12s ease,border-color .12s ease; }
      .vee-expand-button:hover { background:#eff6ff; border-color:#94a3b8; transform:translateY(-1px); }
      .vee-expand-button[aria-expanded="true"] { background:#eff6ff; border-color:#93c5fd; color:#1d4ed8; }
      .monthly-detail-row { display:none; }
      .monthly-detail-row.shown { display:table-row; }
      .monthly-detail-row > td { padding:0 !important; background:#f8fafc; border-bottom:1px solid #dbe3ed; }
      .vee-agent-detail-panel { padding:13px 18px 16px 58px; background:linear-gradient(180deg,#f8fafc 0%,#ffffff 100%); }
      .vee-agent-detail-heading { margin:0 0 9px; color:#334155; font-size:10px; font-weight:850; letter-spacing:.075em; text-transform:uppercase; }
      .vee-agent-detail-heading span { margin-left:7px; color:#94a3b8; font-weight:700; letter-spacing:0; text-transform:none; }
      .vee-agent-table-scroll { width:100%; overflow-x:auto; border:1px solid #e2e8f0; border-radius:9px; background:#fff; }
      table.vee-agent-detail-table { width:100%; min-width:780px; border-collapse:collapse; font-size:11px; font-variant-numeric:tabular-nums; }
      .vee-agent-detail-table th { padding:9px 10px; background:#eef2f7; color:#475569; border-bottom:1px solid #dbe3ed; font-size:9px; font-weight:850; text-align:center; white-space:nowrap; }
      .vee-agent-detail-table td { padding:8px 10px; text-align:center; white-space:nowrap; color:#334155; border-bottom:1px solid #edf1f6; }
      .vee-agent-detail-table td.name-cell { text-align:left; font-weight:750; }
      .vee-agent-detail-table tbody tr:last-child td { border-bottom:0; }
      .vee-agent-empty { padding:12px; border:1px dashed #cbd5e1; border-radius:8px; color:#64748b; background:#fff; font-size:11px; }
      .monthly-total-row td { padding-top:12px; padding-bottom:12px; font-weight:850 !important; background:#fff !important; color:#172033 !important; border-top:2px solid #64748b; border-bottom:0; }
      .monthly-total-row td.name-cell { letter-spacing:.025em; }
      @media (max-width:700px) { .vee-agent-detail-panel { padding:11px 9px; } .vee-monthly-table th,.vee-monthly-table td { padding-left:8px; padding-right:8px; } }
    </style>""")

    html_parts.append(f"""<script>
    (function() {{
      const table = document.getElementById("{table_id}");
      if (!table) return;
      const tbody = table.tBodies[0];

      function resizeFrame() {{
        // Measure the full document, including any agent-detail rows just opened.
        const body = document.body;
        const root = document.documentElement;
        const height = Math.ceil(Math.max(
          body ? body.scrollHeight : 0,
          body ? body.offsetHeight : 0,
          root ? root.scrollHeight : 0,
          root ? root.offsetHeight : 0
        ) + 12);
        window.parent.postMessage({{isStreamlitMessage:true, type:"streamlit:setFrameHeight", height:height}}, "*");
      }}

      table.querySelectorAll(".vee-expand-button").forEach(button => {{
        button.addEventListener("click", () => {{
          const groupId = button.getAttribute("data-group");
          const detail = Array.from(tbody.querySelectorAll("tr.monthly-detail-row"))
            .find(row => row.getAttribute("data-parent") === groupId);
          if (!detail) return;
          const willExpand = !detail.classList.contains("shown");
          detail.classList.toggle("shown", willExpand);
          button.setAttribute("aria-expanded", willExpand ? "true" : "false");
          button.textContent = willExpand ? "−" : "+";
          button.title = willExpand ? "Collapse agent-wise performance" : "Expand agent-wise performance";
          // Resize after the browser has recalculated the newly visible detail row.
          requestAnimationFrame(() => {{
            resizeFrame();
            setTimeout(resizeFrame, 100);
          }});
        }});
      }});

      function sortCell(cell) {{
        if (!cell) return "";
        return cell.getAttribute("data-sort") || cell.textContent.trim();
      }}
      function compare(a, b, order) {{
        const aText = String(a).replace(/,/g, "").trim();
        const bText = String(b).replace(/,/g, "").trim();
        const aNum = Number(aText);
        const bNum = Number(bText);
        if (aText !== "" && bText !== "" && Number.isFinite(aNum) && Number.isFinite(bNum)) {{
          return order === "asc" ? aNum - bNum : bNum - aNum;
        }}
        return order === "asc" ? String(a).localeCompare(String(b)) : String(b).localeCompare(String(a));
      }}

      const headers = Array.from(table.querySelectorAll("thead th[data-sort-index]"));
      headers.forEach((header, headerPosition) => {{
        header.addEventListener("click", () => {{
          const order = header.getAttribute("data-order") === "asc" ? "desc" : "asc";
          headers.forEach(item => item.removeAttribute("data-order"));
          header.setAttribute("data-order", order);
          const columnIndex = headerPosition + 1;
          const parents = Array.from(tbody.querySelectorAll("tr.monthly-parent-row"));
          parents.sort((rowA, rowB) => compare(
            sortCell(rowA.children[columnIndex]),
            sortCell(rowB.children[columnIndex]),
            order
          ));
          parents.forEach(parent => {{
            tbody.appendChild(parent);
            const groupId = parent.getAttribute("data-group");
            const detail = Array.from(tbody.querySelectorAll("tr.monthly-detail-row"))
              .find(row => row.getAttribute("data-parent") === groupId);
            if (detail) tbody.appendChild(detail);
          }});
          const total = tbody.querySelector("tr.monthly-total-row");
          if (total) tbody.appendChild(total);
          resizeFrame();
        }});
      }});

      if (window.ResizeObserver) {{
        const observer = new ResizeObserver(() => resizeFrame());
        if (document.body) observer.observe(document.body);
        if (table) observer.observe(table);
      }}
      window.addEventListener("load", () => {{
        resizeFrame();
        setTimeout(resizeFrame, 120);
      }});
      // Recheck once after fonts/styles have settled; this also covers the
      // initial collapsed table on browsers that delay the first layout pass.
      setTimeout(resizeFrame, 60);
      setTimeout(resizeFrame, 220);
    }})();
    </script>""")

    # Give the collapsed monthly rows enough initial room to render in full.
    # scrolling=True is a safety net: expanded agent rows remain accessible
    # even if a browser/Streamlit version does not apply the dynamic frame resize.
    initial_height = 72 + (len(monthly_frame) * 42)
    if total_frame is not None and not total_frame.empty:
        initial_height += 48
    initial_height = max(300, min(initial_height, 900))
    components.html("".join(html_parts), height=initial_height, scrolling=True)

def section_header(title, note=None):
    note_html = f'<div class="vr-section-note">{note}</div>' if note else ''
    st.markdown(
        f'<div class="vr-section"><div class="vr-section-title">{title}</div>{note_html}</div>',
        unsafe_allow_html=True
    )

def filter_header():
    st.markdown('<div class="vr-filter"><div class="vr-filter-label">Dashboard controls</div>', unsafe_allow_html=True)


def _month_sort_key(value):
    try:
        return pd.to_datetime(value, format="%b %Y")
    except Exception:
        return pd.Timestamp.min


def apply_tab_date_filter(frame, date_col, key_prefix, month_col="Month_Display"):
    """Render an independent date selector and return the filtered frame."""
    df = frame.copy()
    date_series = pd.to_datetime(df[date_col], errors="coerce")
    valid = date_series.notna()
    df = df.loc[valid].copy()
    df["__filter_date"] = date_series.loc[valid]

    mode_options = [
        "All Records",
        "Today",
        "This Week",
        "This Month",
        "Last Month",
        "Month Dropdown",
        "Custom Date Range",
    ]

    c_mode, c_month, c_start, c_end = st.columns([1.35, 1.45, 1.15, 1.15])
    with c_mode:
        selected_mode = st.selectbox(
            "Date Filter",
            mode_options,
            key=f"{key_prefix}_date_mode",
        )

    month_values = []
    if month_col in df.columns:
        month_values = sorted(
            [m for m in df[month_col].dropna().astype(str).unique() if m not in ["NaT Unknown", "Unknown", "nan", "None", ""]],
            key=_month_sort_key,
            reverse=True,
        )

    with c_month:
        selected_month = st.selectbox(
            "Month",
            month_values if month_values else ["No months available"],
            key=f"{key_prefix}_month_dropdown",
            disabled=(selected_mode != "Month Dropdown"),
        )

    today = date.today()
    with c_start:
        custom_start = st.date_input(
            "From",
            value=today.replace(day=1),
            key=f"{key_prefix}_custom_start",
            disabled=(selected_mode != "Custom Date Range"),
        )

    with c_end:
        custom_end = st.date_input(
            "To",
            value=today,
            key=f"{key_prefix}_custom_end",
            disabled=(selected_mode != "Custom Date Range"),
        )

    if selected_mode == "All Records":
        return df.drop(columns=["__filter_date"])

    if selected_mode == "Today":
        mask = df["__filter_date"].dt.date == today
    elif selected_mode == "This Week":
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)
        mask = df["__filter_date"].dt.date.between(week_start, week_end)
    elif selected_mode == "This Month":
        month_start = today.replace(day=1)
        next_month = (month_start.replace(day=28) + timedelta(days=4)).replace(day=1)
        month_end = next_month - timedelta(days=1)
        mask = df["__filter_date"].dt.date.between(month_start, month_end)
    elif selected_mode == "Last Month":
        this_month_start = today.replace(day=1)
        last_month_end = this_month_start - timedelta(days=1)
        last_month_start = last_month_end.replace(day=1)
        mask = df["__filter_date"].dt.date.between(last_month_start, last_month_end)
    elif selected_mode == "Month Dropdown":
        mask = df[month_col].astype(str).eq(selected_month) if month_col in df.columns else pd.Series(False, index=df.index)
    else:
        if custom_start > custom_end:
            st.warning("Start Date cannot be after End Date. Please select a valid custom range.")
            return df.iloc[0:0].drop(columns=["__filter_date"])
        mask = df["__filter_date"].dt.date.between(custom_start, custom_end)

    return df.loc[mask].drop(columns=["__filter_date"])


def _historical_sheet_column_letter(column_number):
    """Convert a 1-based spreadsheet column number to an A1 column label."""
    result = ""
    number = int(column_number)
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def load_historical_sales_worksheet(spreadsheet):
    """Read only the historical sales fields required by the existing dashboard."""
    history_ws = spreadsheet.get_worksheet_by_id(HISTORICAL_SALES_WORKSHEET_GID)
    if history_ws is None:
        raise RuntimeError(
            f"Historical sales worksheet gid {HISTORICAL_SALES_WORKSHEET_GID} was not found. "
            "Check that the service account has access to the workbook."
        )

    headers = history_ws.row_values(1)
    if not headers:
        raise RuntimeError("The historical sales worksheet has no header row.")

    def normalize_header(value):
        return " ".join(
            str(value).replace(chr(0xFEFF), "").replace(chr(0x00A0), " ").split()
        ).casefold()

    header_positions = {}
    for position, header in enumerate(headers, start=1):
        key = normalize_header(header)
        if key and key not in header_positions:
            header_positions[key] = position

    # These are the fields needed for the existing sales processing and stage
    # breakdowns. One optional phone column is also read solely for repeat-sale
    # detection; customer, address, DOB, bank and card fields are not downloaded.
    requested_columns = [
        "Month",
        "Date",
        "Agent",
        "Quality status",
        "Quality remark",
        "Wlcm Quality status",
        "Wlcm quality Remarks",
        "WlcmStatus",
        "Reason of cancellation",
        "Payment Status",
        "Amount",
    ]
    required_columns = {"Month", "Date", "Agent", "Payment Status", "Amount"}

    selected_columns = []
    missing_required = []
    for column in requested_columns:
        position = header_positions.get(normalize_header(column))
        if position is None:
            if column in required_columns:
                missing_required.append(column)
        else:
            selected_columns.append((column, position))

    # Phone identifiers are required for accurate repeat-sale detection across
    # BOTH source datasets (2021–2025 historical sales and 2026 Sales). Historical
    # phone columns are deliberately kept separate from Clean_Phone, which stays
    # blank so old transactions cannot be matched into the 2026 Leads cohort.
    historical_phone_aliases = [
        "PhoneNo.", "PhoneNo", "Phone No.", "Phone No", "Phone Number",
        "Phone", "Mobile No.", "Mobile No", "Mobile Number", "Mobile",
        "Contact Number", "Contact No.", "Contact No", "Telephone", "Tel No",
    ]
    historical_phone_positions = []
    for candidate in historical_phone_aliases:
        position = header_positions.get(normalize_header(candidate))
        if position is not None and position not in historical_phone_positions:
            historical_phone_positions.append(position)

    # Also recognise sensible variations such as 'Customer Mobile Number' or
    # 'Primary Contact Number' without downloading unrelated customer fields.
    import re
    for position, header in enumerate(headers, start=1):
        normalized = normalize_header(header)
        looks_like_phone = (
            re.search(r"\b(phone|mobile|telephone)\b", normalized) is not None
            or re.search(r"\bcontact\s*(number|no)\b", normalized) is not None
            or re.search(r"\btel\s*(number|no)\b", normalized) is not None
        )
        if looks_like_phone and position not in historical_phone_positions:
            historical_phone_positions.append(position)

    repeat_raw_columns = []
    for phone_index, position in enumerate(historical_phone_positions, start=1):
        raw_column_name = f"Repeat_Check_Raw_{phone_index}"
        selected_columns.append((raw_column_name, position))
        repeat_raw_columns.append(raw_column_name)

    if missing_required:
        raise RuntimeError(
            "The historical sales worksheet is missing required columns: "
            + ", ".join(missing_required)
        )

    escaped_title = str(history_ws.title).replace("'", "''")
    ranges = [
        f"'{escaped_title}'!{_historical_sheet_column_letter(position)}2:"
        f"{_historical_sheet_column_letter(position)}"
        for _, position in selected_columns
    ]
    response = spreadsheet.values_batch_get(
        ranges,
        params={"majorDimension": "COLUMNS", "valueRenderOption": "FORMATTED_VALUE"},
    )
    value_ranges = response.get("valueRanges", [])
    if len(value_ranges) != len(selected_columns):
        raise RuntimeError(
            "The historical sales worksheet returned an incomplete response while "
            "reading its reporting columns. Please refresh the Google Sheets connection."
        )

    column_data = {}
    max_rows = 0
    for (column_name, _), value_range in zip(selected_columns, value_ranges):
        values = value_range.get("values") or []
        values = values[0] if values else []
        column_data[column_name] = list(values)
        max_rows = max(max_rows, len(values))

    if max_rows == 0:
        return pd.DataFrame(columns=requested_columns + repeat_raw_columns)

    for column_name in column_data:
        column_data[column_name].extend([""] * (max_rows - len(column_data[column_name])))
    for column_name in requested_columns:
        if column_name not in column_data:
            column_data[column_name] = [""] * max_rows
    for column_name in repeat_raw_columns:
        if column_name not in column_data:
            column_data[column_name] = [""] * max_rows

    return pd.DataFrame(column_data, columns=requested_columns + repeat_raw_columns)



def _renewal_header_key(value):
    """Normalize a worksheet header for tolerant source-column matching."""
    import re
    return re.sub(r'[^a-z0-9]+', '', str(value).casefold())


def _renewal_pick_column(frame, aliases):
    """Return the first matching source column from an ordered alias list."""
    lookup = {}
    for column in frame.columns:
        lookup.setdefault(_renewal_header_key(column), column)
    for alias in aliases:
        match = lookup.get(_renewal_header_key(alias))
        if match is not None:
            return match
    return None


def _renewal_parse_dates(values):
    """Parse mixed UK/ISO dates and spreadsheet serial numbers safely."""
    parsed = pd.to_datetime(values, errors='coerce', dayfirst=True, format='mixed')
    numeric = pd.to_numeric(values, errors='coerce')
    serial_mask = numeric.between(20000, 80000)
    if serial_mask.any():
        parsed.loc[serial_mask] = pd.to_datetime(
            numeric.loc[serial_mask], unit='D', origin='1899-12-30', errors='coerce'
        )
    return parsed


def load_renewal_sales_worksheet(spreadsheet):
    """Load the dedicated renewal worksheet without changing Sales Verification data."""
    renewal_ws = spreadsheet.get_worksheet_by_id(RENEWAL_SALES_WORKSHEET_GID)
    if renewal_ws is None:
        raise RuntimeError(
            f"Renewal data worksheet gid {RENEWAL_SALES_WORKSHEET_GID} was not found. "
            "Check that the worksheet exists and the dashboard service account can access it."
        )

    raw_records = renewal_ws.get_all_records()
    raw = pd.DataFrame(raw_records)
    raw.columns = [str(column).strip() for column in raw.columns]
    if raw.empty:
        return pd.DataFrame(columns=[
            'Date', 'Month', 'Agent', 'Payment Status', 'Amount', 'WlcmStatus',
            'Parsed_Amount', 'Raw_Payment_Status', 'Cleaned_Payment_Status',
            'Cancel_Reason', 'Disallowed_Subcategory', 'Live_Amount',
            'Parsed_Date', 'Parsed_Month', 'Day_Display', 'Month_Display',
            'Sales_Summary_Month', 'Clean_Phone', 'Repeat_Check_Phone',
            'Sale Source', 'Is_2026_Sales', 'Is_Renewal_Sheet',
            'Renewal_Source_Agent_Column', 'Renewal_Source_Date_Column',
        ])

    date_col = _renewal_pick_column(raw, [
        'Date', 'Sale Date', 'Sales Date', 'Date Sold', 'Transaction Date',
        'Date of Sale', 'Renewal Date', 'Created Date', 'Booking Date', 'Payment Date',
    ])
    if date_col is None:
        date_col = next((
            column for column in raw.columns
            if 'date' in _renewal_header_key(column)
            and any(token in _renewal_header_key(column) for token in ('sale', 'transaction', 'booking', 'created'))
        ), None)
    month_col = _renewal_pick_column(raw, [
        'Month', 'Sale Month', 'Sales Month', 'Renewal Month', 'Reporting Month', 'Month Year',
    ])
    agent_col = _renewal_pick_column(raw, [
        'Agent', 'Agent Name', 'Sales Agent', 'Sales Agent Name', 'Renewal Agent',
        'Advisor', 'Adviser', 'Consultant', 'Sales Person', 'Salesperson',
        'Sales Executive', 'Sales Consultant', 'Sold By', 'Conducted By',
        'Created By', 'Created Username', 'Allocated To', 'Handled By', 'Sale Owner', 'Executive',
        'Employee Name', 'Representative', 'Rep Name', 'Entered By', 'Processed By',
    ])
    if agent_col is None:
        agent_col = next((
            column for column in raw.columns
            if any(token in _renewal_header_key(column) for token in (
                'agent', 'advisor', 'adviser', 'consultant', 'salesperson', 'salesexecutive',
            ))
        ), None)
    payment_col = _renewal_pick_column(raw, [
        'Payment Status', 'PaymentStatus', 'Paid Status', 'Transaction Status',
        'Sales Payment Status',
    ])
    if payment_col is None:
        payment_col = next((
            column for column in raw.columns
            if 'payment' in _renewal_header_key(column) and 'status' in _renewal_header_key(column)
        ), None)
    amount_col = _renewal_pick_column(raw, [
        'Amount', 'Sale Amount', 'Sales Amount', 'Paid Amount', 'Total Amount',
        'Invoice Amount', 'Amount Paid', 'Price', 'Value',
    ])
    if amount_col is None:
        amount_col = next((
            column for column in raw.columns if 'amount' in _renewal_header_key(column)
        ), None)
    welcome_col = _renewal_pick_column(raw, [
        'WlcmStatus', 'Welcome Status', 'Welcome Call Status', 'Wlcm Status',
    ])
    phone_aliases = [
        'PhoneNo.', 'PhoneNo', 'Phone No.', 'Phone No', 'Phone Number',
        'Mobile No.', 'Mobile No', 'Mobile Number', 'Mobile', 'Phone',
        'Contact Number', 'Contact No.', 'Contact No', 'Telephone', 'Tel No',
        'Customer Phone', 'Customer Mobile', 'Phone1', 'Mobile1',
    ]
    phone_cols = []
    for alias in phone_aliases:
        col = _renewal_pick_column(raw, [alias])
        if col is not None and col not in phone_cols:
            phone_cols.append(col)
    # Detect uncommon but explicit phone/mobile/contact-number header variants.
    import re
    for column in raw.columns:
        key = _renewal_header_key(column)
        if (
            re.search(r'(phone|mobile|telephone)', key)
            or re.search(r'contact(number|no)', key)
        ) and column not in phone_cols:
            phone_cols.append(column)

    result = pd.DataFrame(index=raw.index)
    result['Date'] = raw[date_col] if date_col else (raw[month_col] if month_col else '')
    result['Month'] = raw[month_col] if month_col else ''
    result['Agent'] = raw[agent_col] if agent_col else ''
    result['Payment Status'] = raw[payment_col] if payment_col else ''
    result['Amount'] = raw[amount_col] if amount_col else 0
    result['WlcmStatus'] = raw[welcome_col] if welcome_col else ''

    parsed_date = _renewal_parse_dates(result['Date'])
    if month_col:
        raw_month = raw[month_col]
        parsed_month = _renewal_parse_dates(raw_month)
        # Accommodate reporting labels such as 'Nov -2021' that are common in
        # the historical workbook but may not parse as regular date strings.
        month_text = (
            raw_month.astype(str)
            .str.replace(chr(0x00A0), ' ', regex=False)
            .str.strip()
            .str.replace(r'\s*[-–—/]\s*', '-', regex=True)
        )
        month_parts = month_text.str.extract(r'^([A-Za-z]+)-?(\d{4})$')
        month_numbers = month_parts[0].str[:3].str.lower().map({
            'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
            'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12,
        })
        label_month = pd.to_datetime({
            'year': pd.to_numeric(month_parts[1], errors='coerce'),
            'month': month_numbers,
            'day': 1,
        }, errors='coerce')
        parsed_month = parsed_month.fillna(label_month)
    else:
        parsed_month = pd.Series(pd.NaT, index=raw.index, dtype='datetime64[ns]')

    parsed_date = parsed_date.fillna(parsed_month)
    parsed_month = parsed_month.fillna(
        parsed_date.dt.to_period('M').dt.to_timestamp()
    )
    result['Parsed_Date'] = parsed_date
    result['Parsed_Month'] = parsed_month.dt.to_period('M').dt.to_timestamp()
    result['Day_Display'] = result['Parsed_Date'].dt.strftime('%Y-%m-%d')
    result['Month_Display'] = result['Parsed_Month'].dt.strftime('%b %Y')
    result['Sales_Summary_Month'] = result['Parsed_Month']

    agent_text = result['Agent'].fillna('').astype(str).str.strip()
    result['Agent'] = agent_text.str.title().replace({
        '': 'Unassigned', 'Nan': 'Unassigned', 'None': 'Unassigned',
        'Na': 'Unassigned', 'N/A': 'Unassigned', 'Null': 'Unassigned',
    })

    raw_payment = result['Payment Status'].fillna('').astype(str).str.strip()
    result['Raw_Payment_Status'] = raw_payment
    result['Cleaned_Payment_Status'] = 'Cancelled'
    blank_payment = raw_payment.str.casefold().isin(['', 'nan', 'none', 'null', 'n/a'])
    live_payment = raw_payment.str.casefold().isin([
        'accepted', 'paid', 'live', 'success', 'successful', 'completed', 'complete',
    ])
    result.loc[blank_payment, 'Cleaned_Payment_Status'] = 'Pending'
    result.loc[live_payment, 'Cleaned_Payment_Status'] = 'Live'

    result['Cancel_Reason'] = 'None'
    result['Disallowed_Subcategory'] = 'None'
    cancelled_mask = result['Cleaned_Payment_Status'].eq('Cancelled')
    result.loc[cancelled_mask, 'Cancel_Reason'] = 'Payment Cancelled'
    result.loc[cancelled_mask, 'Disallowed_Subcategory'] = raw_payment.loc[cancelled_mask]
    welcome_cancel_mask = (
        result['Cleaned_Payment_Status'].eq('Pending')
        & result['WlcmStatus'].fillna('').astype(str).str.strip().str.casefold().eq('cancelled')
    )
    result.loc[welcome_cancel_mask, 'Cleaned_Payment_Status'] = 'Cancelled'
    result.loc[welcome_cancel_mask, 'Cancel_Reason'] = 'WC Cancelled'

    result['Parsed_Amount'] = pd.to_numeric(
        result['Amount'].astype(str).str.replace(r'[^\d.]', '', regex=True),
        errors='coerce'
    ).fillna(0.0)
    result['Live_Amount'] = 0.0
    live_mask = result['Cleaned_Payment_Status'].eq('Live')
    result.loc[live_mask, 'Live_Amount'] = result.loc[live_mask, 'Parsed_Amount']

    phone_values = pd.Series('', index=raw.index, dtype='object')
    for phone_col in phone_cols:
        candidate = normalize_phone_string(raw[phone_col])
        candidate = candidate.replace({'nan': '', 'None': '', 'NaN': ''})
        use_candidate = phone_values.eq('') & candidate.ne('')
        phone_values.loc[use_candidate] = candidate.loc[use_candidate]
    result['Clean_Phone'] = ''  # Never allow renewal-sheet rows into 2026 lead matching.
    result['Repeat_Check_Phone'] = phone_values
    result['Sale Source'] = 'Renewal Data Sheet'
    result['Is_2026_Sales'] = False
    result['Is_Renewal_Sheet'] = True
    result['Renewal_Source_Agent_Column'] = agent_col or 'NOT DETECTED'
    result['Renewal_Source_Date_Column'] = date_col or month_col or 'NOT DETECTED'
    return result.reset_index(drop=True)

def normalize_historical_sales_frame(source_frame):
    """Apply the existing 2026 Sales Verification cleaning rules to 2021–2025."""
    df_history = source_frame.copy()
    df_history.columns = df_history.columns.str.strip()

    if 'Amount' in df_history.columns:
        df_history['Parsed_Amount'] = pd.to_numeric(
            df_history['Amount'].astype(str).str.replace(r'[^\d.]', '', regex=True),
            errors='coerce'
        ).fillna(0.0)
    else:
        df_history['Parsed_Amount'] = 0.0

    df_history['Cancel_Reason'] = 'None'
    df_history['Disallowed_Subcategory'] = 'None'

    if 'Payment Status' in df_history.columns:
        df_history['Raw_Payment_Status'] = df_history['Payment Status'].astype(str).str.strip()
        df_history['Cleaned_Payment_Status'] = 'Cancelled'

        blank_mask = df_history['Raw_Payment_Status'].isin(['nan', 'None', '', 'NaN'])
        accepted_mask = df_history['Raw_Payment_Status'].str.lower() == 'accepted'

        df_history.loc[blank_mask, 'Cleaned_Payment_Status'] = 'Pending'
        df_history.loc[accepted_mask, 'Cleaned_Payment_Status'] = 'Live'

        is_cancelled_mask = df_history['Cleaned_Payment_Status'] == 'Cancelled'
        df_history.loc[is_cancelled_mask, 'Cancel_Reason'] = 'Payment Cancelled'
        df_history.loc[is_cancelled_mask, 'Disallowed_Subcategory'] = df_history.loc[is_cancelled_mask, 'Raw_Payment_Status']
    else:
        df_history['Raw_Payment_Status'] = 'Pending'
        df_history['Cleaned_Payment_Status'] = 'Pending'

    if 'WlcmStatus' in df_history.columns:
        wc_cancel_mask = (
            (df_history['Cleaned_Payment_Status'] == 'Pending')
            & (df_history['WlcmStatus'].astype(str).str.strip().str.title() == 'Cancelled')
        )
        df_history.loc[wc_cancel_mask, 'Cancel_Reason'] = 'WC Cancelled'
        df_history.loc[wc_cancel_mask, 'Cleaned_Payment_Status'] = 'Cancelled'

    df_history['Live_Amount'] = 0.0
    df_history.loc[df_history['Cleaned_Payment_Status'] == 'Live', 'Live_Amount'] = df_history['Parsed_Amount']

    # Historical Date cells contain mixed formats: Google Sheets may return
    # ISO-formatted dates for date cells while manually-entered values remain
    # UK dd/mm/yyyy text. format='mixed' prevents pandas from inferring one
    # format for the entire column and dropping/misreading the text-date rows.
    historical_date_values = df_history['Date']
    parsed_historical_dates = pd.to_datetime(
        historical_date_values, errors='coerce', dayfirst=True, format='mixed'
    )
    # Some spreadsheet exports expose date cells as raw Excel/Google Sheets
    # serial numbers rather than formatted date strings. Convert those serials
    # explicitly (1899-12-30 is the spreadsheet date origin).
    numeric_date_values = pd.to_numeric(historical_date_values, errors='coerce')
    numeric_date_mask = numeric_date_values.notna()
    if numeric_date_mask.any():
        parsed_historical_dates.loc[numeric_date_mask] = pd.to_datetime(
            numeric_date_values.loc[numeric_date_mask],
            unit='D', origin='1899-12-30', errors='coerce'
        )
    df_history['Parsed_Date'] = parsed_historical_dates

    # The historical Month field is the authoritative reporting month. Its
    # labels include variations such as 'Nov -2021', 'Nov-2022', 'Sept-2025'
    # and leading/non-breaking spaces, so normalize and parse the month token
    # directly rather than relying on date-format inference.
    month_text = (
        df_history['Month'].astype(str)
        .str.replace(chr(0xFEFF), '', regex=False)
        .str.replace(chr(0x00A0), ' ', regex=False)
        .str.strip()
        .str.replace(r'\s*[-–—]\s*', '-', regex=True)
    )
    month_parts = month_text.str.extract(r'^([A-Za-z]+)-(\d{4})$')
    month_number = month_parts[0].str[:3].str.lower().map({
        'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
        'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12,
    })
    df_history['Parsed_Month'] = pd.to_datetime({
        'year': pd.to_numeric(month_parts[1], errors='coerce'),
        'month': month_number,
        'day': 1,
    }, errors='coerce')

    # Fallback for any month cells already stored as actual date values or in
    # another recognizable date representation.
    missing_h_months = df_history['Parsed_Month'].isna()
    if missing_h_months.any():
        df_history.loc[missing_h_months, 'Parsed_Month'] = pd.to_datetime(
            month_text.loc[missing_h_months], errors='coerce', format='mixed'
        )

    # Keep only 2021–2025 based on the reporting Month field. The two 2026
    # overlap rows in the historical worksheet are therefore excluded, while
    # every valid historical month is retained regardless of Date formatting.
    df_history = df_history[
        df_history['Parsed_Month'].dt.year.between(2021, 2025)
    ].copy()
    df_history = df_history.dropna(subset=['Parsed_Date']).copy()

    df_history['Day_Display'] = df_history['Parsed_Date'].dt.strftime('%Y-%m-%d')
    df_history['Month_Display'] = df_history['Parsed_Month'].dt.strftime('%b %Y')
    # Historical monthly reporting follows the source Month column; the Date
    # field can contain legacy entry dates that do not match the reporting month.
    df_history['Sales_Summary_Month'] = (
        df_history['Parsed_Month'].dt.to_period('M').dt.to_timestamp()
    )
    df_history['Agent'] = (
        df_history['Agent'].astype(str).str.strip().str.title()
        .replace(['Nan', 'None', ''], 'Unassigned')
    )

    # There is no 2021–2025 Leads cohort in this workbook. Keep historical
    # transactions out of the existing 2026 lead-matching logic, but retain a
    # separate normalized phone solely for identifying repeat sales. Some
    # historical exports have more than one phone/mobile/contact column, so use
    # the first nonblank normalized value in each row rather than relying on a
    # single hard-coded header.
    df_history['Clean_Phone'] = ""
    repeat_raw_columns = [
        column for column in df_history.columns
        if column == 'Repeat_Check_Raw' or column.startswith('Repeat_Check_Raw_')
    ]
    repeat_phone = pd.Series('', index=df_history.index, dtype='object')
    for raw_column in repeat_raw_columns:
        candidate_phone = normalize_phone_string(df_history[raw_column])
        candidate_phone = candidate_phone.replace({'nan': '', 'None': ''})
        use_candidate = repeat_phone.eq('') & candidate_phone.ne('')
        repeat_phone.loc[use_candidate] = candidate_phone.loc[use_candidate]
    df_history['Repeat_Check_Phone'] = repeat_phone

    return df_history.reset_index(drop=True)


@st.cache_data(ttl=60)
def fetch_dashboard_data():
    creds_dict = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    client = gspread.authorize(creds)
    ss = client.open_by_key(SHEET_ID)
    
    # === A. INGEST LEADS WORKSHEET ===
    raw_leads = ss.worksheet('leads').get_all_records()
    df_l = pd.DataFrame(raw_leads)
    df_l.columns = df_l.columns.str.strip()
    
    if 'Source' in df_l.columns:
        df_l['Mapped_Source'] = df_l['Source'].astype(str).str.strip()
        df_l['Mapped_Source'] = df_l['Mapped_Source'].replace(['nan', 'None', '', 'NaN'], None)
        df_l['Mapped_Source'] = df_l['Mapped_Source'].fillna('Delhi')
        df_l.loc[df_l['Mapped_Source'] != 'Delhi', 'Mapped_Source'] = 'Ranchi'
    else:
        df_l['Mapped_Source'] = 'Delhi'
        
    df_l['Parsed_Date'] = pd.to_datetime(df_l['Date'], errors='coerce')
    missing_l_dates = df_l['Parsed_Date'].isna()
    if missing_l_dates.any():
        df_l.loc[missing_l_dates, 'Parsed_Date'] = pd.to_datetime(df_l.loc[missing_l_dates, 'Date'], dayfirst=True, errors='coerce')
        
    df_l['Parsed_Month'] = pd.to_datetime(df_l['Month'], errors='coerce')
    missing_l_months = df_l['Parsed_Month'].isna()
    if missing_l_months.any():
        df_l.loc[missing_l_months, 'Parsed_Month'] = pd.to_datetime(df_l.loc[missing_l_months, 'Month'], dayfirst=True, errors='coerce')
        
    df_l = df_l.dropna(subset=['Parsed_Date']).copy()
    df_l['Day_Display'] = df_l['Parsed_Date'].dt.strftime('%Y-%m-%d')
    df_l['Month_Display'] = df_l['Parsed_Month'].dt.strftime('%b %Y')
    
    if 'Agent' not in df_l.columns and 'Agent Name' in df_l.columns:
        df_l['Agent'] = df_l['Agent Name']
    df_l['Agent'] = df_l['Agent'].astype(str).str.strip().str.title().replace(['Nan', 'None', ''], 'Unassigned')
    
    if 'Phone No.' in df_l.columns:
        df_l['Clean_Phone'] = normalize_phone_string(df_l['Phone No.'])
    elif 'PhoneNo' in df_l.columns:
        df_l['Clean_Phone'] = normalize_phone_string(df_l['PhoneNo'])
    else:
        df_l['Clean_Phone'] = ""

    if 'Quality Status' in df_l.columns:
        df_l['Quality Status'] = df_l['Quality Status'].astype(str).str.strip()
        df_l['Cleaned_Quality_Status'] = df_l['Quality Status'].apply(
            lambda v: 'Approved' if v.lower() in ['approved', 'approve'] else ('Rejected' if v.lower() in ['rejected', 'reject'] else 'Pending')
        )
    else:
        df_l['Cleaned_Quality_Status'] = 'Pending'
        
    # === B. INGEST SALES WORKSHEET ===
    raw_sales = ss.worksheet('sales').get_all_records()
    df_s = pd.DataFrame(raw_sales)
    df_s.columns = df_s.columns.str.strip()
    
    if 'Amount' in df_s.columns:
        df_s['Parsed_Amount'] = pd.to_numeric(
            df_s['Amount'].astype(str).str.replace(r'[^\d.]', '', regex=True), 
            errors='coerce'
        ).fillna(0.0)
    else:
        df_s['Parsed_Amount'] = 0.0

    df_s['Cancel_Reason'] = 'None'
    df_s['Disallowed_Subcategory'] = 'None'

    if 'Payment Status' in df_s.columns:
        df_s['Raw_Payment_Status'] = df_s['Payment Status'].astype(str).str.strip()
        df_s['Cleaned_Payment_Status'] = 'Cancelled'
        
        blank_mask = df_s['Raw_Payment_Status'].isin(['nan', 'None', '', 'NaN'])
        accepted_mask = df_s['Raw_Payment_Status'].str.lower() == 'accepted'
        
        df_s.loc[blank_mask, 'Cleaned_Payment_Status'] = 'Pending'
        df_s.loc[accepted_mask, 'Cleaned_Payment_Status'] = 'Live'
        
        is_cancelled_mask = df_s['Cleaned_Payment_Status'] == 'Cancelled'
        df_s.loc[is_cancelled_mask, 'Cancel_Reason'] = 'Payment Cancelled'
        df_s.loc[is_cancelled_mask, 'Disallowed_Subcategory'] = df_s.loc[is_cancelled_mask, 'Raw_Payment_Status']
    else:
        df_s['Raw_Payment_Status'] = 'Pending'
        df_s['Cleaned_Payment_Status'] = 'Pending'

    if 'WlcmStatus' in df_s.columns:
        wc_cancel_mask = (df_s['Cleaned_Payment_Status'] == 'Pending') & (df_s['WlcmStatus'].astype(str).str.strip().str.title() == 'Cancelled')
        df_s.loc[wc_cancel_mask, 'Cancel_Reason'] = 'WC Cancelled'
        df_s.loc[wc_cancel_mask, 'Cleaned_Payment_Status'] = 'Cancelled'
        
    df_s['Live_Amount'] = 0.0
    df_s.loc[df_s['Cleaned_Payment_Status'] == 'Live', 'Live_Amount'] = df_s['Parsed_Amount']
        
    df_s['Parsed_Date'] = pd.to_datetime(df_s['Date'], errors='coerce')
    missing_s_dates = df_s['Parsed_Date'].isna()
    if missing_s_dates.any():
        df_s.loc[missing_s_dates, 'Parsed_Date'] = pd.to_datetime(df_s.loc[missing_s_dates, 'Date'], dayfirst=True, errors='coerce')
        
    df_s['Parsed_Month'] = pd.to_datetime(df_s['Month'], errors='coerce')
    missing_s_months = df_s['Parsed_Month'].isna()
    if missing_s_months.any():
        df_s.loc[missing_s_months, 'Parsed_Month'] = pd.to_datetime(df_s.loc[missing_s_months, 'Month'], dayfirst=True, errors='coerce')
        
    df_s = df_s.dropna(subset=['Parsed_Date']).copy()
    df_s['Day_Display'] = df_s['Parsed_Date'].dt.strftime('%Y-%m-%d')
    df_s['Month_Display'] = df_s['Parsed_Month'].dt.strftime('%b %Y')
    
    df_s['Agent'] = df_s['Agent'].astype(str).str.strip().str.title().replace(['Nan', 'None', ''], 'Unassigned')
    
    if 'PhoneNo.' in df_s.columns:
        df_s['Clean_Phone'] = normalize_phone_string(df_s['PhoneNo.'])
    elif 'PhoneNo' in df_s.columns:
        df_s['Clean_Phone'] = normalize_phone_string(df_s['PhoneNo'])
    elif 'Phone No.' in df_s.columns:
        df_s['Clean_Phone'] = normalize_phone_string(df_s['Phone No.'])
    else:
        df_s['Clean_Phone'] = ""

    # === C. ADD HISTORICAL 2021–2025 SALES ===
    # The 2026 Sales worksheet above is left unchanged. Historical data is
    # normalized separately with the same Payment / Welcome classification.
    df_s_2026 = df_s.copy().reset_index(drop=True)
    # Preserve the existing 2026 monthly grouping exactly as before: use the
    # parsed transaction Date for its monthly sales summary.
    df_s_2026['Sales_Summary_Month'] = (
        pd.to_datetime(df_s_2026['Parsed_Date'], errors='coerce')
        .dt.to_period('M').dt.to_timestamp()
    )
    df_s_2026['Repeat_Check_Phone'] = df_s_2026['Clean_Phone'].fillna("").astype(str)
    df_s_2026['Is_2026_Sales'] = True
    df_s_2026['Is_Renewal_Sheet'] = False

    df_s_history_raw = load_historical_sales_worksheet(ss)
    df_s_history = normalize_historical_sales_frame(df_s_history_raw)
    df_s_history['Is_2026_Sales'] = False
    df_s_history['Is_Renewal_Sheet'] = False

    # Read the separate Renewal worksheet identified by gid 948890707. Its rows
    # are kept out of the existing Sales Verification / lead-matching dataset;
    # they are added only to the Sales Classification workspace below.
    df_s_renewal = load_renewal_sales_worksheet(ss)

    # Build one chronological customer-sales history from BOTH datasets:
    # 2021–2025 historical rows plus every 2026 Sales-sheet row. Count only
    # earlier accepted/live transactions as proof of a previous completed sale.
    # Historical Repeat_Check_Phone values are used here, while Clean_Phone stays
    # blank on historical rows so existing lead matching remains 2026-only.
    history_repeat = df_s_history[
        ['Repeat_Check_Phone', 'Parsed_Date', 'Cleaned_Payment_Status']
    ].copy()
    history_repeat['_is_2026'] = False
    history_repeat['_source_row'] = range(len(history_repeat))

    current_repeat = df_s_2026[
        ['Repeat_Check_Phone', 'Parsed_Date', 'Cleaned_Payment_Status']
    ].copy().reset_index(drop=True)
    current_repeat['_is_2026'] = True
    current_repeat['_source_row'] = range(len(current_repeat))

    repeat_pool = pd.concat([history_repeat, current_repeat], ignore_index=True, sort=False)
    repeat_pool['Repeat_Check_Phone'] = repeat_pool['Repeat_Check_Phone'].fillna('').astype(str)
    repeat_pool = repeat_pool[
        repeat_pool['Repeat_Check_Phone'].ne('')
        & repeat_pool['Parsed_Date'].notna()
        & repeat_pool['Cleaned_Payment_Status'].eq('Live')
    ].copy()
    repeat_pool = repeat_pool.sort_values(
        ['Parsed_Date', '_is_2026', '_source_row'],
        ascending=[True, True, True],
        kind='stable',
    )
    repeat_pool['Prior_Sales_Count'] = (
        repeat_pool.groupby('Repeat_Check_Phone').cumcount()
    )
    current_prior_counts = repeat_pool.loc[repeat_pool['_is_2026']].sort_values('_source_row')
    df_s_2026['Prior_Sales_Count'] = 0
    if not current_prior_counts.empty:
        df_s_2026.loc[
            current_prior_counts['_source_row'].astype(int).to_numpy(),
            'Prior_Sales_Count'
        ] = current_prior_counts['Prior_Sales_Count'].to_numpy()
    # Rows without a usable phone cannot be matched to prior transactions.

    # Combine only after both sources have the existing dashboard fields.
    # Historical Clean_Phone values are intentionally blank because no matching
    # historical Leads cohort exists; Lead Conversion therefore remains 2026-only.
    df_s = pd.concat([df_s_history, df_s_2026], ignore_index=True, sort=False)
    df_s = df_s.sort_values('Parsed_Date').reset_index(drop=True)

    return df_l, df_s, df_s_renewal

try:
    df_leads, df_sales, df_renewal_sales = fetch_dashboard_data()
    is_ready = True
except Exception as e:
    st.error(f"Sync issue with active sheet data nodes: {e}")
    is_ready = False

if is_ready:
    # Premium application header
    hdr_left, hdr_right = st.columns([7.2, 2.8])
    with hdr_left:
        st.markdown(f"""
        <div class="vr-header">
            <div class="vr-brand">
                <img src="{DASHBOARD_LOGO_URL}">
                <div>
                    <div class="vr-eyebrow">Vee Repairs · Operations Intelligence</div>
                    <div class="vr-title">Leads & Sales Dashboard</div>
                    <div class="vr-subtitle">Lead quality, sales verification and lead-to-sale conversion performance</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    with hdr_right:
        st.markdown('<div style="height:4px"></div>', unsafe_allow_html=True)
        status_col, refresh_col = st.columns([1.35, 1])
        with status_col:
            st.markdown('<div style="text-align:right;padding-top:4px;"><span class="vr-status"><span class="vr-dot"></span> Data Connected</span></div>', unsafe_allow_html=True)
            st.caption(f"Signed in · {st.session_state['user_email']}")
        with refresh_col:
            if st.button("↻ Refresh", use_container_width=True):
                st.cache_data.clear()
                st.rerun()
        if st.button("Sign out", use_container_width=True):
            st.session_state["authenticated"] = False
            st.session_state["logged_login"] = False
            st.rerun()

    tab_leads, tab_sales, tab_conversion = st.tabs([
        "📊  Leads Quality", 
        "💰  Sales Verification", 
        "📊  Sales Classification"
    ])
    
    # ==========================================
    # WORKSPACE TAB 1: LEADS ANALYSIS ENGINE
    # ==========================================
    with tab_leads:
        left_lead_filt, right_lead_filt = st.columns([1, 1])
        with left_lead_filt:
            selected_source = st.selectbox("Lead Distribution Branch", ["All Sources", "Delhi", "Ranchi"], key="lead_src_filter")
        with right_lead_filt:
            # Kept as a separate branch filter; date logic is handled independently below.
            st.markdown('<div class="vr-filter-label">DATE CONTROL</div>', unsafe_allow_html=True)

        df_l_filtered = apply_tab_date_filter(df_leads, 'Parsed_Date', 'lead', month_col='Month_Display')
        if selected_source != "All Sources":
            df_l_filtered = df_l_filtered[df_l_filtered['Mapped_Source'] == selected_source]

        selected_lead_month = None

        if not df_l_filtered.empty:
            raw_l_lb = df_l_filtered.groupby('Agent').agg(
                Total_Leads=('Agent', 'count'),
                Approved=('Cleaned_Quality_Status', lambda x: (x == 'Approved').sum()),
                Rejected=('Cleaned_Quality_Status', lambda x: (x == 'Rejected').sum()),
                Pending=('Cleaned_Quality_Status', lambda x: (x == 'Pending').sum())
            ).reset_index().sort_values(by='Total_Leads', ascending=False)
            
            l_total = raw_l_lb['Total_Leads'].sum()
            l_app = raw_l_lb['Approved'].sum()
            l_rej = raw_l_lb['Rejected'].sum()
            l_pen = raw_l_lb['Pending'].sum()
        else:
            l_total, l_app, l_rej, l_pen = 0, 0, 0, 0

        p_app = (l_app / l_total * 100) if l_total > 0 else 0
        p_rej = (l_rej / l_total * 100) if l_total > 0 else 0
        p_pen = (l_pen / l_total * 100) if l_total > 0 else 0

        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(f'<div class="metric-box"><div class="metric-label">Total Allocated</div><div class="metric-number">{l_total:,}</div></div>', unsafe_allow_html=True)
        c2.markdown(f'<div class="metric-box"><div class="metric-label">🟢 Approved</div><div class="metric-number" style="color:#16a34a;">{l_app:,} <span style="font-size:14px; font-weight:500; color:#475569;">({p_app:.1f}%)</span></div></div>', unsafe_allow_html=True)
        c3.markdown(f'<div class="metric-box"><div class="metric-label">🔴 Rejected</div><div class="metric-number" style="color:#dc2626;">{l_rej:,} <span style="font-size:14px; font-weight:500; color:#475569;">({p_rej:.1f}%)</span></div></div>', unsafe_allow_html=True)
        c4.markdown(f'<div class="metric-box"><div class="metric-label">🟡 Pending Threshold</div><div class="metric-number" style="color:#ca8a04;">{l_pen:,} <span style="font-size:14px; font-weight:500; color:#475569;">({p_pen:.1f}%)</span></div></div>', unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)

        col_l_table, col_l_chart = st.columns([4, 5], gap="large")
        
        with col_l_table:
            st.markdown('<div class="section-header">Branch Distribution Matrix</div>', unsafe_allow_html=True)
            if not df_l_filtered.empty:
                l_leaderboard = pd.DataFrame()
                l_leaderboard['Agent'] = raw_l_lb['Agent']
                l_leaderboard['Total_Leads'] = raw_l_lb['Total_Leads']
                
                l_leaderboard['Approved'] = raw_l_lb.apply(lambda r: f"{r['Approved']} ({(r['Approved']/r['Total_Leads'])*100:.1f}%)" if r['Approved'] > 0 else "-", axis=1)
                l_leaderboard['Rejected'] = raw_l_lb.apply(lambda r: f"{r['Rejected']} ({(r['Rejected']/r['Total_Leads'])*100:.1f}%)" if r['Rejected'] > 0 else "-", axis=1)
                l_leaderboard['Pending'] = raw_l_lb.apply(lambda r: f"{r['Pending']} ({(r['Pending']/r['Total_Leads'])*100:.1f}%)" if r['Pending'] > 0 else "-", axis=1)
                
                l_total_row = pd.DataFrame([{
                    'Agent': 'TOTAL', 'Total_Leads': l_total,
                    'Approved': f"{l_app} ({p_app:.1f}%)" if l_app > 0 else "-",
                    'Rejected': f"{l_rej} ({p_rej:.1f}%)" if l_rej > 0 else "-",
                    'Pending': f"{l_pen} ({p_pen:.1f}%)" if l_pen > 0 else "-"
                }])
                l_leaderboard = pd.concat([l_leaderboard, l_total_row], ignore_index=True)
            else:
                l_leaderboard = pd.DataFrame(columns=["Agent", "Total_Leads", "Approved", "Rejected", "Pending"])

            # Percentage-based heat colouring:
            # - stronger green = higher approved %
            # - stronger red = higher rejected %
            # The TOTAL row is highlighted using its aggregate percentages.
            display_l = l_leaderboard.reset_index(drop=True).copy()
            approved_pct_map = {
                str(row['Agent']): (row['Approved'] / row['Total_Leads'] * 100 if row['Total_Leads'] else 0)
                for _, row in raw_l_lb.iterrows()
            }
            rejected_pct_map = {
                str(row['Agent']): (row['Rejected'] / row['Total_Leads'] * 100 if row['Total_Leads'] else 0)
                for _, row in raw_l_lb.iterrows()
            }
            approved_pct_map['TOTAL'] = p_app
            rejected_pct_map['TOTAL'] = p_rej

            def _heat_cell(pct, rgb):
                if pct <= 0:
                    return ''
                intensity = 0.08 + (min(float(pct), 100.0) / 100.0) * 0.42
                return f'background-color: rgba({rgb[0]}, {rgb[1]}, {rgb[2]}, {intensity:.3f}); color:#1f2937; font-weight:700;'

            def _style_approved(col):
                return [
                    _heat_cell(approved_pct_map.get(str(agent_name), 0), (22, 163, 74))
                    for agent_name in display_l['Agent']
                ]

            def _style_rejected(col):
                return [
                    _heat_cell(rejected_pct_map.get(str(agent_name), 0), (220, 38, 38))
                    for agent_name in display_l['Agent']
                ]

            def _style_total(row):
                styles = [''] * len(row)
                if str(row['Agent']) == 'TOTAL':
                    styles = ['font-weight:800; border-top:2px solid #cbd5e1;'] * len(row)
                return styles

            styled_l = (
                display_l.style
                .apply(_style_total, axis=1)
                .apply(_style_approved, subset=['Approved'])
                .apply(_style_rejected, subset=['Rejected'])
            )

            st.caption("Approval / rejection intensity reflects the percentage of each consultant\'s total leads.")
            st.dataframe(styled_l, column_config={
                "Agent": st.column_config.TextColumn("Consultant Name"),
                "Total_Leads": st.column_config.NumberColumn("Total", format="%d"),
                "Approved": st.column_config.TextColumn("🟢 Approved (%)"),
                "Rejected": st.column_config.TextColumn("🔴 Rejected (%)"),
                "Pending": st.column_config.TextColumn("🟡 Pending (%)"),
            }, hide_index=True, use_container_width=True, height=400)

        with col_l_chart:
            st.markdown('<div class="section-header">Leads Quality Trend</div>', unsafe_allow_html=True)
            if not df_l_filtered.empty:
                if st.session_state.get('lead_date_mode') != "All Records":
                    trend_df = df_l_filtered.groupby(['Parsed_Date', 'Day_Display', 'Cleaned_Quality_Status']).size().reset_index(name='Volume').sort_values('Parsed_Date')
                    x_col, x_lbl = 'Day_Display', 'Date'
                else:
                    trend_df = df_l_filtered.groupby(['Parsed_Month', 'Month_Display', 'Cleaned_Quality_Status']).size().reset_index(name='Volume').sort_values('Parsed_Month')
                    x_col, x_lbl = 'Month_Display', 'Month Block'
                
                fig_l = px.line(trend_df, x=x_col, y='Volume', color='Cleaned_Quality_Status',
                                labels={x_col: x_lbl, 'Volume': 'Leads Volume', 'Cleaned_Quality_Status': 'Status'},
                                color_discrete_map={'Approved': '#16a34a', 'Rejected': '#dc2626', 'Pending': '#ca8a04'}, markers=True)
                fig_l.update_layout(paper_bgcolor='#ffffff', plot_bgcolor='#ffffff', font=dict(family="Inter, sans-serif", size=11),
                                    xaxis=dict(showgrid=False, linecolor='#cbd5e1'), yaxis=dict(showgrid=True, gridcolor='#f1f5f9', title=None),
                                    legend=dict(title=None, orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1), height=380, margin=dict(l=15, r=15, t=10, b=10))
                st.plotly_chart(fig_l, use_container_width=True, config={'displayModeBar': False})

        # --- MONTHLY LEADS QUALITY SUMMARY (TAB 1) ---
        section_header(
            "Monthly Leads Quality Summary",
            "Approved, rejected and pending percentages are measured against each month's allocated leads.",
        )

        if not df_l_filtered.empty:
            monthly_quality_source = df_l_filtered.copy()
            monthly_quality_source["Summary_Month"] = (
                pd.to_datetime(monthly_quality_source["Parsed_Date"], errors="coerce")
                .dt.to_period("M")
                .dt.to_timestamp()
            )
            monthly_quality_source = monthly_quality_source.dropna(subset=["Summary_Month"])

            monthly_quality_raw = (
                monthly_quality_source.groupby("Summary_Month")
                .agg(
                    Leads=("Agent", "count"),
                    Approved=("Cleaned_Quality_Status", lambda values: (values == "Approved").sum()),
                    Rejected=("Cleaned_Quality_Status", lambda values: (values == "Rejected").sum()),
                    Pending=("Cleaned_Quality_Status", lambda values: (values == "Pending").sum()),
                )
                .reset_index()
                .sort_values("Summary_Month", ascending=False)
            )

            quality_period_leads = int(monthly_quality_raw["Leads"].sum())
            quality_period_approved = int(monthly_quality_raw["Approved"].sum())
            quality_period_rejected = int(monthly_quality_raw["Rejected"].sum())
            quality_period_pending = int(monthly_quality_raw["Pending"].sum())

            monthly_quality_rows = []
            monthly_quality_agent_details = {}

            for _, quality_month_row in monthly_quality_raw.iterrows():
                month_key = pd.Timestamp(quality_month_row["Summary_Month"])
                month_leads = int(quality_month_row["Leads"])
                month_approved = int(quality_month_row["Approved"])
                month_rejected = int(quality_month_row["Rejected"])
                month_pending = int(quality_month_row["Pending"])

                monthly_quality_rows.append({
                    "Month": month_key,
                    "Leads": f"{month_leads:,} (100.0%)" if month_leads else "0 (0.0%)",
                    "Approved": f"{month_approved:,} ({(month_approved / month_leads * 100) if month_leads else 0:.1f}%)",
                    "Rejected": f"{month_rejected:,} ({(month_rejected / month_leads * 100) if month_leads else 0:.1f}%)",
                    "Pending": f"{month_pending:,} ({(month_pending / month_leads * 100) if month_leads else 0:.1f}%)",
                })

                quality_month_source = monthly_quality_source[
                    monthly_quality_source["Summary_Month"] == month_key
                ].copy()
                quality_agent_raw = (
                    quality_month_source.groupby("Agent", dropna=False)
                    .agg(
                        Leads=("Agent", "count"),
                        Approved=("Cleaned_Quality_Status", lambda values: (values == "Approved").sum()),
                        Rejected=("Cleaned_Quality_Status", lambda values: (values == "Rejected").sum()),
                        Pending=("Cleaned_Quality_Status", lambda values: (values == "Pending").sum()),
                    )
                    .reset_index()
                    .sort_values(["Leads", "Agent"], ascending=[False, True])
                )

                quality_agent_rows = []
                for _, quality_agent_row in quality_agent_raw.iterrows():
                    agent_name = (
                        str(quality_agent_row["Agent"])
                        if pd.notna(quality_agent_row["Agent"]) and str(quality_agent_row["Agent"]).strip()
                        else "Unassigned"
                    )
                    agent_leads = int(quality_agent_row["Leads"])
                    agent_approved = int(quality_agent_row["Approved"])
                    agent_rejected = int(quality_agent_row["Rejected"])
                    agent_pending = int(quality_agent_row["Pending"])
                    quality_agent_rows.append({
                        "Agent": agent_name,
                        "Leads": f"{agent_leads:,} (100.0%)" if agent_leads else "0 (0.0%)",
                        "Approved": f"{agent_approved:,} ({(agent_approved / agent_leads * 100) if agent_leads else 0:.1f}%)",
                        "Rejected": f"{agent_rejected:,} ({(agent_rejected / agent_leads * 100) if agent_leads else 0:.1f}%)",
                        "Pending": f"{agent_pending:,} ({(agent_pending / agent_leads * 100) if agent_leads else 0:.1f}%)",
                    })

                monthly_quality_agent_details[month_key.strftime("%Y-%m")] = pd.DataFrame(
                    quality_agent_rows,
                    columns=["Agent", "Leads", "Approved", "Rejected", "Pending"],
                )

            monthly_quality_display = pd.DataFrame(
                monthly_quality_rows,
                columns=["Month", "Leads", "Approved", "Rejected", "Pending"],
            )
            monthly_quality_total = pd.DataFrame([{
                "Month": "TOTAL",
                "Leads": f"{quality_period_leads:,} (100.0%)" if quality_period_leads else "0 (0.0%)",
                "Approved": f"{quality_period_approved:,} ({(quality_period_approved / quality_period_leads * 100) if quality_period_leads else 0:.1f}%)",
                "Rejected": f"{quality_period_rejected:,} ({(quality_period_rejected / quality_period_leads * 100) if quality_period_leads else 0:.1f}%)",
                "Pending": f"{quality_period_pending:,} ({(quality_period_pending / quality_period_leads * 100) if quality_period_leads else 0:.1f}%)",
            }])

            quality_gradient_mode = st.radio(
                "Gradient intensity",
                ["Based on values", "Based on %"],
                horizontal=True,
                index=1,
                key="leads_quality_monthly_gradient_mode",
                help="Choose whether each cell's colour intensity follows its lead count or displayed percentage.",
            )
            quality_status_colours = {
                "Approved": "#16a34a",
                "Rejected": "#dc2626",
                "Pending": "#eab308",
            }
            st.caption("Use the + button beside a month to reveal lead-agent quality performance inline.")
            render_expandable_monthly_summary(
                monthly_quality_display,
                monthly_quality_total,
                monthly_quality_agent_details,
                quality_status_colours,
                quality_gradient_mode,
                "vee-leads-quality-monthly-expandable",
                detail_first_column_label="Lead Agent",
            )
        else:
            st.info("No lead quality records are available for the selected date and branch filters.")

    # ==========================================
    # WORKSPACE TAB 2: SALES TRACKER ENGINE 
    # ==========================================
    with tab_sales:
        left_s_filt, right_s_space = st.columns([1, 1])
        with left_s_filt:
            st.markdown('<div class="vr-filter-label">SALES FILTER</div>', unsafe_allow_html=True)
        with right_s_space:
            st.markdown('<div class="vr-filter-label">DATE CONTROL</div>', unsafe_allow_html=True)

        df_s_filtered = apply_tab_date_filter(df_sales, 'Parsed_Date', 'sales', month_col='Month_Display')
        selected_sales_month = None

        if not df_s_filtered.empty:
            raw_s_lb = df_s_filtered.groupby('Agent').agg(
                Total_Sales=('Agent', 'count'),
                Live=('Cleaned_Payment_Status', lambda x: (x == 'Live').sum()),
                Cancelled=('Cleaned_Payment_Status', lambda x: (x == 'Cancelled').sum()),
                Pending=('Cleaned_Payment_Status', lambda x: (x == 'Pending').sum()),
                Revenue=('Live_Amount', 'sum')
            ).reset_index().sort_values(by='Total_Sales', ascending=False)
            
            s_total = raw_s_lb['Total_Sales'].sum()
            s_live = raw_s_lb['Live'].sum()
            s_total_cancel = raw_s_lb['Cancelled'].sum()
            s_pend = raw_s_lb['Pending'].sum()
            s_revenue = raw_s_lb['Revenue'].sum()
        else:
            s_total, s_live, s_total_cancel, s_pend, s_revenue = 0, 0, 0, 0, 0.0

        s_reason_counts = df_s_filtered['Cancel_Reason'].value_counts().to_dict()
        s_wc_cancel = s_reason_counts.get('WC Cancelled', 0)
        s_pay_cancel = s_reason_counts.get('Payment Cancelled', 0)

        ps_live = (s_live / s_total * 100) if s_total > 0 else 0
        ps_canc = (s_total_cancel / s_total * 100) if s_total > 0 else 0
        ps_pend = (s_pend / s_total * 100) if s_total > 0 else 0

        sc1, sc2, sc3, sc4, sc5 = st.columns(5)
        sc1.markdown(f'<div class="metric-box"><div class="metric-label">Total Logged Sales</div><div class="metric-number">{s_total:,}</div></div>', unsafe_allow_html=True)
        sc2.markdown(f'<div class="metric-box"><div class="metric-label">🟢 Live (Accepted)</div><div class="metric-number" style="color:#16a34a;">{s_live:,} <span style="font-size:14px; font-weight:500; color:#475569;">({ps_live:.1f}%)</span></div></div>', unsafe_allow_html=True)
        sc3.markdown(f'<div class="metric-box"><div class="metric-label">🔴 Total Cancelled</div><div class="metric-number" style="color:#dc2626;">{s_total_cancel:,} <span style="font-size:14px; font-weight:500; color:#475569;">({ps_canc:.1f}%)</span></div></div>', unsafe_allow_html=True)
        sc4.markdown(f'<div class="metric-box"><div class="metric-label">🟡 Pending Review</div><div class="metric-number" style="color:#ca8a04;">{s_pend:,} <span style="font-size:14px; font-weight:500; color:#475569;">({ps_pend:.1f}%)</span></div></div>', unsafe_allow_html=True)
        sc5.markdown(f'<div class="metric-box"><div class="metric-label">💰 Live Invoiced Revenue</div><div class="metric-number">£{s_revenue:,.2f}</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # --- MONTHLY SALES SUMMARY (TAB 2) ---
        section_header(
            "Monthly Sales Summary",
            "Status percentages are based on each month's sales; invoiced percentage is the month's share of filtered-period invoiced revenue.",
        )

        if not df_s_filtered.empty:
            # Use the same eligible rows and status logic as the Sales Verification KPI cards.
            monthly_source = df_s_filtered[df_s_filtered["Agent"].notna()].copy()
            monthly_source["Summary_Month"] = (
                pd.to_datetime(monthly_source["Sales_Summary_Month"], errors="coerce")
                .dt.to_period("M")
                .dt.to_timestamp()
            )
            monthly_source = monthly_source.dropna(subset=["Summary_Month"])

            monthly_raw = (
                monthly_source.groupby("Summary_Month", dropna=True)
                .agg(
                    Sales=("Agent", "count"),
                    Accepted_Paid=("Cleaned_Payment_Status", lambda x: (x == "Live").sum()),
                    Cancelled=("Cleaned_Payment_Status", lambda x: (x == "Cancelled").sum()),
                    Pending=("Cleaned_Payment_Status", lambda x: (x == "Pending").sum()),
                    Invoiced=("Live_Amount", "sum"),
                )
                .reset_index()
                .sort_values("Summary_Month", ascending=False)
            )

            summary_sales_total = int(monthly_raw["Sales"].sum())
            summary_invoiced_total = float(monthly_raw["Invoiced"].sum())
            monthly_rows = []

            for _, month_row in monthly_raw.iterrows():
                month_sales = int(month_row["Sales"])
                month_invoiced = float(month_row["Invoiced"])
                accepted_count = int(month_row["Accepted_Paid"])
                cancelled_count = int(month_row["Cancelled"])
                pending_count = int(month_row["Pending"])

                monthly_rows.append({
                    # Keep Month as a real date so clicking the column sorts chronologically.
                    "Month": pd.Timestamp(month_row["Summary_Month"]),
                    "Sales": f"{month_sales:,}",
                    "Accepted (Paid)": f"{accepted_count:,} ({(accepted_count / month_sales * 100) if month_sales else 0:.1f}%)",
                    "Cancelled": f"{cancelled_count:,} ({(cancelled_count / month_sales * 100) if month_sales else 0:.1f}%)",
                    "Pending": f"{pending_count:,} ({(pending_count / month_sales * 100) if month_sales else 0:.1f}%)",
                    "Amount (Invoiced)": f"£{month_invoiced:,.2f} ({(month_invoiced / summary_invoiced_total * 100) if summary_invoiced_total else 0:.1f}%)",
                })

            # Keep the period total in a separate, non-sortable one-row table beneath the month rows.
            total_accepted = int(monthly_raw["Accepted_Paid"].sum())
            total_cancelled = int(monthly_raw["Cancelled"].sum())
            total_pending = int(monthly_raw["Pending"].sum())
            monthly_total_display = pd.DataFrame([{
                "Month": "TOTAL",
                "Sales": f"{summary_sales_total:,}",
                "Accepted (Paid)": f"{total_accepted:,} ({(total_accepted / summary_sales_total * 100) if summary_sales_total else 0:.1f}%)",
                "Cancelled": f"{total_cancelled:,} ({(total_cancelled / summary_sales_total * 100) if summary_sales_total else 0:.1f}%)",
                "Pending": f"{total_pending:,} ({(total_pending / summary_sales_total * 100) if summary_sales_total else 0:.1f}%)",
                "Amount (Invoiced)": f"£{summary_invoiced_total:,.2f} ({100.0 if summary_invoiced_total else 0.0:.1f}%)",
            }])

            monthly_summary_display = pd.DataFrame(
                monthly_rows,
                columns=["Month", "Sales", "Accepted (Paid)", "Cancelled", "Pending", "Amount (Invoiced)"],
            )
            sales_month_columns = {
                "Month": st.column_config.DateColumn("Month", format="MMM YYYY"),
                "Sales": st.column_config.TextColumn("Sales", help="Total eligible sales recorded in the month."),
                "Accepted (Paid)": st.column_config.TextColumn("Accepted (Paid)", help="Count and percentage of that month's sales."),
                "Cancelled": st.column_config.TextColumn("Cancelled", help="Count and percentage of that month's sales."),
                "Pending": st.column_config.TextColumn("Pending", help="Count and percentage of that month's sales."),
                "Amount (Invoiced)": st.column_config.TextColumn("Amount (Invoiced)", help="Live invoiced amount and its share of total invoiced revenue in the selected date range."),
            }

            sales_status_colours = {
                "Accepted (Paid)": "#16a34a",
                "Cancelled": "#dc2626",
                "Pending": "#eab308",
            }
            sales_gradient_mode = st.radio(
                "Gradient intensity",
                ["Based on values", "Based on %"],
                horizontal=True,
                index=1,
                key="sales_monthly_gradient_mode",
                help="Choose whether each cell's colour intensity follows its count / amount or its displayed percentage.",
            )
            # Build the agent breakdowns once, then place them as hidden child rows
            # directly beneath each month in the same summary table.
            monthly_sales_agent_details = {}
            for _, summary_month_row in monthly_summary_display.iterrows():
                month_key = pd.Timestamp(summary_month_row["Month"])
                month_rows_source = monthly_source[
                    monthly_source["Summary_Month"] == month_key
                ].copy()
                agent_month_raw = (
                    month_rows_source.groupby("Agent", dropna=False)
                    .agg(
                        Sales=("Agent", "count"),
                        Accepted_Paid=("Cleaned_Payment_Status", lambda x: (x == "Live").sum()),
                        Cancelled=("Cleaned_Payment_Status", lambda x: (x == "Cancelled").sum()),
                        Pending=("Cleaned_Payment_Status", lambda x: (x == "Pending").sum()),
                        Invoiced=("Live_Amount", "sum"),
                    )
                    .reset_index()
                    .sort_values(["Sales", "Agent"], ascending=[False, True])
                )
                agent_month_rows = []
                for _, agent_row in agent_month_raw.iterrows():
                    agent_name = str(agent_row["Agent"]) if pd.notna(agent_row["Agent"]) else "Unassigned"
                    agent_sales = int(agent_row["Sales"])
                    agent_accepted = int(agent_row["Accepted_Paid"])
                    agent_cancelled = int(agent_row["Cancelled"])
                    agent_pending = int(agent_row["Pending"])
                    agent_invoiced = float(agent_row["Invoiced"])
                    agent_month_rows.append({
                        "Agent": agent_name,
                        "Sales": f"{agent_sales:,}",
                        "Accepted (Paid)": f"{agent_accepted:,} ({(agent_accepted / agent_sales * 100) if agent_sales else 0:.1f}%)",
                        "Cancelled": f"{agent_cancelled:,} ({(agent_cancelled / agent_sales * 100) if agent_sales else 0:.1f}%)",
                        "Pending": f"{agent_pending:,} ({(agent_pending / agent_sales * 100) if agent_sales else 0:.1f}%)",
                        "Amount (Invoiced)": f"£{agent_invoiced:,.2f} ({(agent_invoiced / summary_invoiced_total * 100) if summary_invoiced_total else 0:.1f}%)",
                    })
                monthly_sales_agent_details[month_key.strftime("%Y-%m")] = pd.DataFrame(
                    agent_month_rows,
                    columns=["Agent", "Sales", "Accepted (Paid)", "Cancelled", "Pending", "Amount (Invoiced)"],
                )

            st.caption("Use the + button beside a month to reveal agent-wise performance inline.")
            render_expandable_monthly_summary(
                monthly_summary_display,
                monthly_total_display,
                monthly_sales_agent_details,
                sales_status_colours,
                sales_gradient_mode,
                "vee-sales-monthly-expandable",
            )
        else:
            st.info("No sales records are available for the selected date range.")

        # --- ADJUSTED DYNAMIC QUALITY STATUS BREAKDOWN (TAB 2) ---
        if 'Quality status' in df_s_filtered.columns and not df_s_filtered.empty:
            df_s_filtered['Normalized_Quality'] = df_s_filtered['Quality status'].astype(str).str.strip()
            
            s_q_approved = df_s_filtered['Normalized_Quality'].str.lower().isin(['approved', 'approve']).sum()
            s_q_rejected = df_s_filtered['Normalized_Quality'].str.lower().isin(['rejected', 'reject']).sum()
            
            non_explicit = ['nan', 'none', '', 'approved', 'approve', 'rejected', 'reject']
            other_series = df_s_filtered[~df_s_filtered['Normalized_Quality'].str.lower().isin(non_explicit)]
            other_categories = other_series['Normalized_Quality'].value_counts().to_dict()
            
            explicit_sum = s_q_approved + s_q_rejected + sum(other_categories.values())
            
            s_q_pending = max(0, s_total - explicit_sum)
            
            ordered_q_counts = {}
            if s_q_approved > 0: ordered_q_counts['Approved'] = s_q_approved
            if s_q_rejected > 0: ordered_q_counts['Rejected'] = s_q_rejected
            for cat_k, cat_v in other_categories.items():
                ordered_q_counts[cat_k] = cat_v
            if s_q_pending > 0: ordered_q_counts['Quality Pending'] = s_q_pending

            s_q_html = []
            for q_name, q_cnt in ordered_q_counts.items():
                q_pct = (q_cnt / s_total * 100) if s_total > 0 else 0
                s_q_html.append(f'<span class="breakdown-item">✨ <b>{q_name}:</b> {q_cnt:,} ({q_pct:.1f}%)</span>')
            s_q_string = " ".join(s_q_html) if s_q_html else '<span style="font-size:12px; color:#64748b;">No quality status variables found</span>'
        else:
            s_q_pending = s_total
            s_pct_pending = 100.0 if s_total > 0 else 0
            s_q_string = f'<span class="breakdown-item">✨ <b>Quality Pending:</b> {s_q_pending:,} ({s_pct_pending:.1f}%)</span>'

        st.markdown(
            f'<div class="breakdown-strip">'
            f'  <div class="breakdown-title">🛡️ Quality Status Breakdown</div>'
            f'  <div class="breakdown-sub-box">{s_q_string}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        # --- WLCM STATUS BREAKDOWN (TAB 2) ---
        if 'WlcmStatus' in df_s_filtered.columns and not df_s_filtered.empty:
            s_w_counts = df_s_filtered['WlcmStatus'].astype(str).str.strip().value_counts().to_dict()
            s_w_html = []
            for w_name, w_cnt in s_w_counts.items():
                if w_name not in ['nan', 'None', '']:
                    w_pct = (w_cnt / s_total * 100) if s_total > 0 else 0
                    s_w_html.append(f'<span class="breakdown-item">📞 <b>{w_name}:</b> {w_cnt:,} ({w_pct:.1f}%)</span>')
            s_w_string = " ".join(s_w_html) if s_w_html else '<span style="font-size:12px; color:#64748b;">No welcome call status metrics found</span>'
        else:
            s_w_string = '<span style="font-size:12px; color:#64748b;">WlcmStatus column missing or empty in data context</span>'

        st.markdown(
            f'<div class="breakdown-strip">'
            f'  <div class="breakdown-title">👋 Wlcm Status Breakdown</div>'
            f'  <div class="breakdown-sub-box">{s_w_string}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        # --- CANCELLATION BREAKDOWN (TAB 2) ---
        df_s_disallowed_only = df_s_filtered[df_s_filtered['Cancel_Reason'] == 'Payment Cancelled']
        s_sub_cat_counts = df_s_disallowed_only['Disallowed_Subcategory'].value_counts().to_dict()
        
        s_sub_html_items = []
        for cat_name, count in s_sub_cat_counts.items():
            if cat_name not in ['None', 'nan', '']:
                pct = (count / s_pay_cancel * 100) if s_pay_cancel > 0 else 0
                s_sub_html_items.append(f'<span class="breakdown-item">⚠️ <b>{cat_name}:</b> {count:,} ({pct:.1f}%)</span>')
        
        s_sub_cat_string = " ".join(s_sub_html_items) if s_sub_html_items else '<span style="font-size:12px; color:#64748b;">No category text discovered in column metrics</span>'

        st.markdown(
            f'<div class="breakdown-strip">'
            f'  <div class="breakdown-title">🔍 Cancellation Reason Breakdown</div>'
            f'  <div class="breakdown-sub-box" style="margin-bottom: 8px;">'
            f'      <span style="font-size:13px; color:#334155;">📋 <b>Welcome Call Cancelled:</b> {s_wc_cancel:,} records ({(s_wc_cancel/s_total_cancel*100 if s_total_cancel > 0 else 0):.1f}%)</span>'
            f'  </div>'
            f'  <div style="border-top: 1px dashed #cbd5e1; margin: 8px 0;"></div>'
            f'  <div class="breakdown-title" style="font-size:11px; color:#64748b;">🚫 Payment Status Disallowed Subcategories ({s_pay_cancel:,} Total):</div>'
            f'  <div class="breakdown-sub-box">'
            f'      {s_sub_cat_string}'
            f'  </div>'
            f'</div>', 
            unsafe_allow_html=True
        )

        st.markdown("<br>", unsafe_allow_html=True)

        col_s_table, col_s_chart = st.columns([4, 5], gap="large")
        
        with col_s_table:
            st.markdown('<div class="section-header">Agent Sales Performance Matrix</div>', unsafe_allow_html=True)
            if not df_s_filtered.empty:
                s_leaderboard = pd.DataFrame()
                s_leaderboard['Agent'] = raw_s_lb['Agent']
                s_leaderboard['Total_Sales'] = raw_s_lb['Total_Sales']
                
                s_leaderboard['Live'] = raw_s_lb.apply(lambda r: f"{r['Live']} ({(r['Live']/r['Total_Sales'])*100:.1f}%)" if r['Live'] > 0 else "-", axis=1)
                s_leaderboard['Cancelled'] = raw_s_lb.apply(lambda r: f"{r['Cancelled']} ({(r['Cancelled']/r['Total_Sales'])*100:.1f}%)" if r['Cancelled'] > 0 else "-", axis=1)
                s_leaderboard['Pending'] = raw_s_lb.apply(lambda r: f"{r['Pending']} ({(r['Pending']/r['Total_Sales'])*100:.1f}%)" if r['Pending'] > 0 else "-", axis=1)
                s_leaderboard['Revenue'] = raw_s_lb['Revenue']
                
                s_total_row = pd.DataFrame([{
                    'Agent': 'TOTAL', 'Total_Sales': s_total,
                    'Live': f"{s_live} ({ps_live:.1f}%)" if s_live > 0 else "-",
                    'Cancelled': f"{s_total_cancel} ({ps_canc:.1f}%)" if s_total_cancel > 0 else "-",
                    'Pending': f"{s_pend} ({ps_pend:.1f}%)" if s_pend > 0 else "-",
                    'Revenue': s_revenue
                }])
                s_leaderboard = pd.concat([s_leaderboard, s_total_row], ignore_index=True)
            else:
                s_leaderboard = pd.DataFrame(columns=["Agent", "Total_Sales", "Live", "Cancelled", "Pending", "Revenue"])

            st.dataframe(s_leaderboard.reset_index(drop=True), column_config={
                "Agent": st.column_config.TextColumn("Consultant Name"),
                "Total_Sales": st.column_config.NumberColumn("Total Sales", format="%d"),
                "Live": st.column_config.TextColumn("🟢 Live (%)"),
                "Cancelled": st.column_config.TextColumn("🔴 Cancelled (%)"),
                "Pending": st.column_config.TextColumn("🟡 Pending (%)"),
                "Revenue": st.column_config.NumberColumn("💰 Live Revenue", format="£%.2f"),
            }, hide_index=True, use_container_width=True, height=400)
            
        with col_s_chart:
            st.markdown('<div class="section-header">Sales Performance Trends</div>', unsafe_allow_html=True)
            if not df_s_filtered.empty:
                if st.session_state.get('sales_date_mode') != "All Records":
                    s_trend_df = df_s_filtered.groupby(['Parsed_Date', 'Day_Display', 'Cleaned_Payment_Status']).size().reset_index(name='Volume').sort_values('Parsed_Date')
                    sx_col, sx_lbl = 'Day_Display', 'Date'
                else:
                    s_trend_df = df_s_filtered.groupby(['Parsed_Month', 'Month_Display', 'Cleaned_Payment_Status']).size().reset_index(name='Volume').sort_values('Parsed_Month')
                    sx_col, sx_lbl = 'Month_Display', 'Month Block'
                
                fig_s = px.line(s_trend_df, x=sx_col, y='Volume', color='Cleaned_Payment_Status',
                                labels={sx_col: sx_lbl, 'Volume': 'Sales Volume', 'Cleaned_Payment_Status': 'Status'},
                                color_discrete_map={'Live': '#16a34a', 'Cancelled': '#dc2626', 'Pending': '#ca8a04'}, markers=True)
                fig_s.update_layout(paper_bgcolor='#ffffff', plot_bgcolor='#ffffff', font=dict(family="Inter, sans-serif", size=11),
                                    xaxis=dict(showgrid=False, linecolor='#cbd5e1'), yaxis=dict(showgrid=True, gridcolor='#f1f5f9', title=None),
                                    legend=dict(title=None, orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1), height=380, margin=dict(l=15, r=15, t=10, b=10))
                st.plotly_chart(fig_s, use_container_width=True, config={'displayModeBar': False})

    # ==========================================
    # WORKSPACE TAB 3: LEADS CONVERSION STATUS
    # ==========================================
    with tab_conversion:
        classification_category_options = ['Leads', 'New Sale', 'Renewal', 'Manual Paid']
        left_c_filt, middle_class_filt, right_c_space = st.columns([1, 1.6, 1])
        with left_c_filt:
            selected_conv_source = st.selectbox("Lead Distribution Branch", ["All Sources", "Delhi", "Ranchi"], key="conv_src_filter")
        with middle_class_filt:
            selected_class_categories = st.multiselect(
                "Sales categories to include",
                options=classification_category_options,
                default=classification_category_options,
                key="sales_classification_category_filter",
                help="Choose which sale categories to include in the Monthly Sales Classification table and its transaction details.",
                placeholder="Select categories...",
            )
        with right_c_space:
            st.markdown('<div class="vr-filter-label">SALES CLASSIFICATION PERIOD · 2021–2026</div>', unsafe_allow_html=True)

        # ==============================================================================
        # SALES CLASSIFICATION: COMPLETE 2021–2026 SALES HISTORY
        # ==============================================================================
        section_header(
            "Sales Classification",
            "The 2021–2025 history, 2026 Sales worksheet and dedicated Renewal data worksheet are classified together; records without an agent name are excluded.",
        )

        # df_sales is the combined sales dataset. Historical rows keep Clean_Phone
        # blank so the existing 2026 Leads Conversion logic remains unchanged;
        # Classification_Phone brings the separate historical identifier into
        # this classification-only view.
        df_class_sales_all = df_sales.copy()
        if not df_renewal_sales.empty:
            df_class_sales_all = pd.concat(
                [df_class_sales_all, df_renewal_sales], ignore_index=True, sort=False
            )
        renewal_sheet_rows_loaded = int(len(df_renewal_sales))
        classification_rows_without_agent = 0

        if not df_class_sales_all.empty:
            # A transaction is counted only when a usable agent name is present.
            # Apply this before repeat-sale sequencing so agent-less rows cannot
            # inflate totals or falsely establish an earlier completed sale.
            raw_agent_names = (
                df_class_sales_all.get('Agent', pd.Series('', index=df_class_sales_all.index))
                .fillna('').astype(str).str.strip()
            )
            invalid_agent_names = {
                '', 'nan', 'none', 'null', 'unassigned', 'not assigned', 'n/a', 'na', 'unknown', '-', '--', '0'
            }
            has_valid_agent = ~raw_agent_names.str.casefold().isin(invalid_agent_names)
            classification_rows_without_agent = int((~has_valid_agent).sum())
            df_class_sales_all = df_class_sales_all.loc[has_valid_agent].copy().reset_index(drop=True)

            class_is_2026 = df_class_sales_all.get(
                'Is_2026_Sales', pd.Series(False, index=df_class_sales_all.index)
            ).fillna(False).astype(bool)
            class_is_renewal_sheet = df_class_sales_all.get(
                'Is_Renewal_Sheet', pd.Series(False, index=df_class_sales_all.index)
            ).fillna(False).astype(bool)
            df_class_sales_all['Classification_Data_Source'] = np.select(
                [class_is_renewal_sheet, class_is_2026],
                ['Renewal Data Sheet', '2026 Sales'],
                default='Historical Sales (2021–2025)',
            )

            current_phones = (
                df_class_sales_all.get('Clean_Phone', pd.Series('', index=df_class_sales_all.index))
                .fillna('').astype(str).str.strip()
            )
            historical_phones = (
                df_class_sales_all.get('Repeat_Check_Phone', pd.Series('', index=df_class_sales_all.index))
                .fillna('').astype(str).str.strip()
            )
            df_class_sales_all['Classification_Phone'] = np.where(
                class_is_2026, current_phones, historical_phones
            )
            df_class_sales_all['Classification_Phone'] = (
                pd.Series(df_class_sales_all['Classification_Phone'], index=df_class_sales_all.index)
                .replace({'nan': '', 'None': '', 'NaN': ''})
                .astype(str).str.strip()
            )

            # Count earlier accepted/live transactions for every record across
            # the entire 2021–2026 timeline, not just for 2026 transactions.
            # The stable row order breaks same-date ties consistently. A live
            # transaction is not counted as its own previous sale.
            df_class_sales_all['_classification_order'] = np.arange(len(df_class_sales_all))
            df_class_sales_all['Prior_Sales_Count'] = 0
            known_phone_mask = df_class_sales_all['Classification_Phone'].ne('')
            for phone_value, phone_rows in df_class_sales_all.loc[known_phone_mask].groupby(
                'Classification_Phone', sort=False
            ):
                ordered_rows = phone_rows.sort_values(
                    ['Parsed_Date', '_classification_order'], kind='stable'
                )
                live_flags = ordered_rows['Cleaned_Payment_Status'].eq('Live').astype('int64').to_numpy()
                previous_live_sales = np.cumsum(live_flags) - live_flags
                df_class_sales_all.loc[ordered_rows.index, 'Prior_Sales_Count'] = previous_live_sales

            # Historical reporting Month is authoritative for 2021–2025. The
            # 2026 sales summary month follows its transaction date. Parsed_Date
            # remains the date used by the date-range controls and detail view.
            if 'Sales_Summary_Month' in df_class_sales_all.columns:
                class_month = pd.to_datetime(
                    df_class_sales_all['Sales_Summary_Month'], errors='coerce'
                )
            else:
                class_month = pd.Series(pd.NaT, index=df_class_sales_all.index, dtype='datetime64[ns]')
            if 'Parsed_Month' in df_class_sales_all.columns:
                class_month = class_month.fillna(
                    pd.to_datetime(df_class_sales_all['Parsed_Month'], errors='coerce')
                )
            parsed_sale_date = pd.to_datetime(df_class_sales_all['Parsed_Date'], errors='coerce')
            class_month = class_month.fillna(
                parsed_sale_date.dt.to_period('M').dt.to_timestamp()
            )
            df_class_sales_all['Sale_Month'] = class_month.dt.to_period('M').dt.to_timestamp()
            df_class_sales_all['Sale_Month_Display'] = class_month.dt.strftime('%b %Y')

            sale_source_col = next(
                (c for c in df_class_sales_all.columns if str(c).strip().casefold() == 'sale source'),
                None,
            )
            if sale_source_col:
                sale_source_text = (
                    df_class_sales_all[sale_source_col]
                    .fillna('')
                    .astype(str)
                    .str.replace(chr(0x00A0), ' ', regex=False)
                    .str.strip()
                )
            else:
                sale_source_text = pd.Series('', index=df_class_sales_all.index, dtype='object')

            # Every valid-agent row from the dedicated Renewal worksheet is
            # Renewal. In addition, 2026 Sales rows remain Renewal when their
            # Sale Source text contains the word 'Renewal'.
            class_is_renewal_sheet = df_class_sales_all.get(
                'Is_Renewal_Sheet', pd.Series(False, index=df_class_sales_all.index)
            ).fillna(False).astype(bool)
            is_renewal = class_is_renewal_sheet | (
                class_is_2026 & sale_source_text.str.contains(
                    'renewal', case=False, regex=False, na=False
                )
            )
            has_prior_sale = pd.to_numeric(
                df_class_sales_all['Prior_Sales_Count'], errors='coerce'
            ).fillna(0).gt(0)

            # The Leads worksheet is the 2026 lead cohort. Therefore only 2026
            # transactions can be labelled Leads; older history is used to
            # determine whether a later transaction is a repeat sale.
            class_leads = df_leads.copy()
            if selected_conv_source != 'All Sources':
                class_leads = class_leads[class_leads['Mapped_Source'] == selected_conv_source]
            lead_phone_set = set(
                class_leads['Clean_Phone'].fillna('').astype(str).str.strip().unique()
            ) - {'', 'nan', 'None', 'NaN'}
            is_lead = class_is_2026 & df_class_sales_all['Classification_Phone'].isin(lead_phone_set)

            # Mutually exclusive priority: explicit Renewal marker -> earlier
            # accepted sale anywhere in 2021–2026 -> matching 2026 lead -> first
            # recorded sale. This assigns categories to historical rows too.
            df_class_sales_all['Sale_Category'] = np.select(
                [is_renewal, has_prior_sale, is_lead],
                ['Renewal', 'Manual Paid', 'Leads'],
                default='New Sale',
            )
            df_class_sales_all['Sale_Source_Display'] = sale_source_text.replace('', '—')

            # Independent date filtering applies to the entire 2021–2026 sales
            # set, while the existing Lead Conversion filters below are kept
            # separate and continue to operate on the 2026 lead cohort.
            df_class_sales_filtered = apply_tab_date_filter(
                df_class_sales_all,
                'Parsed_Date',
                'conv_sales_class',
                month_col='Sale_Month_Display',
            )
            class_total = len(df_class_sales_filtered)
            category_order = classification_category_options
            category_counts = df_class_sales_filtered['Sale_Category'].value_counts().to_dict()

            # The category selector controls the monthly summary and its drilldown.
            # Status counts, total sales, and revenue are recalculated from this
            # filtered transaction set so they remain consistent with the selected
            # categories rather than showing totals from excluded categories.
            df_class_sales_table = df_class_sales_filtered[
                df_class_sales_filtered['Sale_Category'].isin(selected_class_categories)
            ].copy()
            visible_category_order = [
                category for category in category_order
                if category in selected_class_categories
            ]

            historical_class_mask = ~class_is_2026 & ~class_is_renewal_sheet
            historical_rows_scanned = int(historical_class_mask.sum())
            historical_phone_rows = int(
                df_class_sales_all.loc[historical_class_mask, 'Classification_Phone'].ne('').sum()
            )
            historical_live_phone_rows = int((
                historical_class_mask
                & df_class_sales_all['Cleaned_Payment_Status'].eq('Live')
                & df_class_sales_all['Classification_Phone'].ne('')
            ).sum())
            historical_unique_phones = int(
                df_class_sales_all.loc[historical_class_mask, 'Classification_Phone']
                .replace('', np.nan).nunique()
            )
            current_sales_rows = int(class_is_2026.sum())
            unmatchable_phone_rows = int(df_class_sales_all['Classification_Phone'].eq('').sum())
            included_renewal_sheet_rows = int(class_is_renewal_sheet.sum())
            classification_rows_without_date = int(
                pd.to_datetime(df_class_sales_all['Parsed_Date'], errors='coerce').isna().sum()
            )
            renewal_agent_source = '—'
            renewal_date_source = '—'
            if renewal_sheet_rows_loaded:
                renewal_agent_source = (
                    str(df_renewal_sales['Renewal_Source_Agent_Column'].iloc[0])
                    if 'Renewal_Source_Agent_Column' in df_renewal_sales.columns else 'NOT DETECTED'
                )
                renewal_date_source = (
                    str(df_renewal_sales['Renewal_Source_Date_Column'].iloc[0])
                    if 'Renewal_Source_Date_Column' in df_renewal_sales.columns else 'NOT DETECTED'
                )
                if renewal_agent_source == 'NOT DETECTED':
                    st.error(
                        'The Renewal worksheet was loaded, but no recognised agent-name column was found. '
                        'Its rows are therefore excluded by the rule requiring a named agent. '
                        'Please check the renewal sheet header or add its agent column name to the script aliases.'
                    )
                if renewal_date_source == 'NOT DETECTED':
                    st.warning(
                        'No sale-date or month column was detected in the Renewal worksheet. '
                        'Those rows cannot be placed accurately in the monthly classification table.'
                    )
            st.caption(
                f"Classification coverage: {historical_rows_scanned:,} historical (2021–2025) "
                f"transactions + {current_sales_rows:,} 2026 Sales transactions + "
                f"{included_renewal_sheet_rows:,} Renewal-sheet transactions = "
                f"{len(df_class_sales_all):,} transactions included. {classification_rows_without_agent:,} "
                f"rows excluded because no agent name was present (Renewal sheet rows loaded: "
                f"{renewal_sheet_rows_loaded:,}). Historical phone coverage: {historical_phone_rows:,} "
                f"rows with usable phones, including {historical_live_phone_rows:,} accepted/live rows and "
                f"{historical_unique_phones:,} distinct phone numbers. "
                f"{unmatchable_phone_rows:,} included records have no usable phone number. "
                f"{classification_rows_without_date:,} included rows have no usable sale date. "
                f"Renewal worksheet field mapping: Agent = {renewal_agent_source}; Date/Month = {renewal_date_source}."
            )
            if classification_rows_without_date:
                st.warning(
                    f"{classification_rows_without_date:,} transactions have no usable date and cannot be placed in the date-filtered monthly classification table. Check the Date/Month fields, especially in the Renewal worksheet."
                )
            if historical_rows_scanned and historical_phone_rows == 0:
                st.warning(
                    "No usable phone numbers were detected in the historical 2021–2025 sales data. "
                    "Those historical records are included in the totals, but repeat-sale matching "
                    "against them cannot be reliable until the historical phone column is mapped."
                )
            elif unmatchable_phone_rows:
                st.info(
                    "Records without a usable phone number are included in the category totals. "
                    "They cannot be linked to another transaction, so they are treated as first-sale "
                    "records unless a 2026 Renewal marker is present."
                )

            class_cols = st.columns(6)
            class_metrics = [
                ('Total Sales Records', class_total, '#111827'),
                ('Leads', category_counts.get('Leads', 0), '#2563eb'),
                ('New Sale', category_counts.get('New Sale', 0), '#0f766e'),
                ('Renewal', category_counts.get('Renewal', 0), '#7c3aed'),
                ('Manual Paid', category_counts.get('Manual Paid', 0), '#b45309'),
                ('Live Revenue', float(df_class_sales_filtered['Live_Amount'].sum()), '#16a34a'),
            ]
            for metric_col, (metric_label, metric_value, metric_colour) in zip(class_cols, class_metrics):
                if metric_label == 'Live Revenue':
                    metric_number = f"£{metric_value:,.2f}"
                    metric_caption = 'Accepted / live transactions in filtered period'
                else:
                    pct = (metric_value / class_total * 100) if class_total else 0.0
                    metric_number = f"{int(metric_value):,}"
                    metric_caption = f"{pct:.1f}% of filtered 2021–2026 sales"
                metric_col.markdown(
                    f'<div class="metric-box">'
                    f'<div class="metric-label">{metric_label}</div>'
                    f'<div class="metric-number" style="color:{metric_colour};">{metric_number}</div>'
                    f'<div class="metric-caption">{metric_caption}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            section_header(
                "Monthly Sales Classification",
                "Category, payment-status and revenue figures are recalculated using only the selected categories.",
            )
            st.caption(
                "The KPI cards above retain all-category totals. The category selection filters the monthly table and the transaction detail below."
            )

            if not df_class_sales_table.empty:
                class_rows = []
                class_table_total = len(df_class_sales_table)
                class_period_live_revenue = float(df_class_sales_table['Live_Amount'].sum())
                monthly_class_groups = df_class_sales_table.dropna(subset=['Sale_Month']).groupby('Sale_Month')

                def classification_count_display(count, denominator):
                    # Keep empty outcomes visually quiet instead of showing 0 (0.0%).
                    if int(count) == 0:
                        return "-"
                    percentage = (int(count) / denominator * 100) if denominator else 0.0
                    return f"{int(count):,} ({percentage:.1f}%)"

                for sale_month, month_frame in sorted(monthly_class_groups, key=lambda item: item[0], reverse=True):
                    month_total = len(month_frame)
                    # Keep the backing value as a real date. A display string such
                    # as 'April 2022' is sorted alphabetically by Streamlit; a
                    # DateColumn sorts the same rows chronologically instead.
                    row = {'Month': pd.Timestamp(sale_month)}
                    for category in visible_category_order:
                        count = int((month_frame['Sale_Category'] == category).sum())
                        row[category] = classification_count_display(count, month_total)
                    for status in ['Live', 'Cancelled', 'Pending']:
                        count = int((month_frame['Cleaned_Payment_Status'] == status).sum())
                        row[status] = classification_count_display(count, month_total)
                    row['Total Sales'] = f"{month_total:,}"
                    month_live_revenue = float(month_frame['Live_Amount'].sum())
                    month_revenue_share = (month_live_revenue / class_period_live_revenue * 100) if class_period_live_revenue else 0.0
                    row['Live Revenue'] = (
                        f"£{month_live_revenue:,.2f} ({month_revenue_share:.1f}%)"
                        if month_live_revenue else "-"
                    )
                    class_rows.append(row)

                total_row = {'Month': 'TOTAL'}
                for category in visible_category_order:
                    count = int((df_class_sales_table['Sale_Category'] == category).sum())
                    total_row[category] = classification_count_display(count, class_table_total)
                for status in ['Live', 'Cancelled', 'Pending']:
                    count = int((df_class_sales_table['Cleaned_Payment_Status'] == status).sum())
                    total_row[status] = classification_count_display(count, class_table_total)
                total_row['Total Sales'] = f"{class_table_total:,}"
                total_row['Live Revenue'] = (
                    f"£{class_period_live_revenue:,.2f} (100.0%)"
                    if class_period_live_revenue else "-"
                )

                class_table_columns = (
                    ['Month', 'Total Sales'] + visible_category_order
                    + ['Live', 'Cancelled', 'Pending', 'Live Revenue']
                )
                # Keep the sortable monthly table date-typed. The period total
                # is rendered separately below so the Month column never mixes
                # dates with the text value 'TOTAL'.
                class_table = pd.DataFrame(class_rows, columns=class_table_columns)
                class_total_table = pd.DataFrame([total_row], columns=class_table_columns)

                # Colour each classification/status measure with its own semantic colour.
                # Revenue uses a separate blue shade. The intensity can be switched
                # between absolute values and the percentage shown in each cell.
                classification_gradient_mode = st.radio(
                    "Gradient intensity",
                    ["Based on values", "Based on %"],
                    horizontal=True,
                    index=1,
                    key="sales_classification_monthly_gradient_mode",
                    help="Choose whether colour intensity follows each month's counts / revenue or the displayed percentages.",
                )
                classification_status_colours = {
                    'Leads': '#3b82f6',
                    'New Sale': '#3b82f6',
                    'Renewal': '#3b82f6',
                    'Manual Paid': '#3b82f6',
                    'Live': '#16a34a',
                    'Cancelled': '#dc2626',
                    'Pending': '#eab308',
                    'Live Revenue': '#60a5fa',
                }

                styled_class_table = class_table.style
                for class_column, class_colour in classification_status_colours.items():
                    if class_column not in class_table.columns:
                        continue
                    month_values = [
                        _monthly_raw_number(value)
                        for row_index, value in class_table[class_column].items()
                        if str(class_table.at[row_index, 'Month']).upper() != 'TOTAL'
                    ]
                    month_values = [value for value in month_values if value is not None and np.isfinite(value)]
                    class_value_min = min(month_values) if month_values else None
                    class_value_max = max(month_values) if month_values else None

                    styled_class_table = styled_class_table.apply(
                        lambda values, colour=class_colour, mode=classification_gradient_mode,
                               value_min=class_value_min, value_max=class_value_max, column=class_column: [
                            "" if str(class_table.at[row_index, 'Month']).upper() == 'TOTAL'
                            else _monthly_cell_gradient(
                                value, colour, mode=mode,
                                value_min=value_min, value_max=value_max,
                            )
                            for row_index, value in values.items()
                        ],
                        axis=0,
                        subset=[class_column],
                    )

                styled_class_table = styled_class_table.set_properties(**{"font-weight": "600"})
                styled_class_table = styled_class_table.apply(
                    lambda row: [
                        "font-weight:800; border-top:2px solid #64748b; background-color:#ffffff; color:#172033;"
                        if str(row.get('Month', '')).upper() == 'TOTAL' else ""
                        for _ in row
                    ],
                    axis=1,
                )

                class_column_config = {
                    'Month': st.column_config.DateColumn('Month', format='MMM YYYY'),
                    'Total Sales': st.column_config.TextColumn('Total Sales', help='Number of transactions in the selected categories.'),
                    'Leads': st.column_config.TextColumn('Leads', help='First 2026 sales matched to a phone number in the selected branch of the Leads sheet, with no earlier accepted sale.'),
                    'New Sale': st.column_config.TextColumn('New Sale', help='First recorded transaction for the phone across the available 2021–2026 history, not matched to the 2026 Leads sheet and not marked as Renewal.'),
                    'Renewal': st.column_config.TextColumn('Renewal', help='All records with a valid agent name from the separate Renewal data worksheet, plus 2026 Sales rows whose Sale Source contains the term Renewal.'),
                    'Manual Paid': st.column_config.TextColumn('Manual Paid', help='An earlier accepted/live sale exists for the phone in the 2021–2026 sales history and the current row is not marked as Renewal.'),
                    'Live': st.column_config.TextColumn('Live', help='Live transactions within the selected categories.'),
                    'Cancelled': st.column_config.TextColumn('Cancelled', help='Cancelled transactions within the selected categories.'),
                    'Pending': st.column_config.TextColumn('Pending', help='Pending transactions within the selected categories.'),
                    'Live Revenue': st.column_config.TextColumn('Live Revenue', help='Live revenue and its share of total live revenue within the selected categories and period.'),
                }
                st.dataframe(
                    styled_class_table,
                    column_config={
                        column: config
                        for column, config in class_column_config.items()
                        if column in class_table.columns
                    },
                    hide_index=True,
                    use_container_width=True,
                )

                # Render TOTAL as a fixed, non-sortable footer directly beneath
                # the monthly rows. The month rows above retain true datetime
                # values, so sorting the Month header is always chronological.
                total_cells_html = ''.join(
                    '<td style="padding:10px 12px;border-top:2px solid #64748b;'
                    'font-weight:800;color:#172033;white-space:nowrap;">'
                    f'{html_escape(str(class_total_table.iloc[0][column]))}</td>'
                    for column in class_table_columns
                )
                st.markdown(
                    '<div style="width:100%;overflow-x:auto;">'
                    '<table style="width:100%;border-collapse:collapse;table-layout:auto;'
                    'background:#fff;font-size:12px;">'
                    f'<tbody><tr>{total_cells_html}</tr></tbody></table></div>',
                    unsafe_allow_html=True,
                )

                with st.expander('View classified 2021–2026 sales transactions, including the Renewal worksheet'):
                    detail_columns = [
                        'Classification_Data_Source',
                        'Parsed_Date',
                        'Sale_Month_Display',
                        'Agent',
                        'Sale_Source_Display',
                        'Sale_Category',
                        'Prior_Sales_Count',
                        'Cleaned_Payment_Status',
                        'Parsed_Amount',
                    ]
                    detail_rename = {
                        'Classification_Data_Source': 'Sales Dataset',
                        'Parsed_Date': 'Sale Date',
                        'Sale_Month_Display': 'Reporting Month',
                        'Agent': 'Sales Agent',
                        'Sale_Source_Display': 'Sale Source',
                        'Sale_Category': 'Classification',
                        'Prior_Sales_Count': 'Earlier Live Sales',
                        'Cleaned_Payment_Status': 'Payment Status',
                        'Parsed_Amount': 'Amount',
                    }
                    detail_columns = [c for c in detail_columns if c in df_class_sales_table.columns]
                    detail_frame = df_class_sales_table[detail_columns].copy().rename(columns=detail_rename)
                    st.dataframe(
                        detail_frame,
                        column_config={
                            'Sale Date': st.column_config.DateColumn('Sale Date', format='DD MMM YYYY'),
                            'Amount': st.column_config.NumberColumn('Amount', format='£%.2f'),
                        },
                        hide_index=True,
                        use_container_width=True,
                        height=420,
                    )
            else:
                if not selected_class_categories:
                    st.info('Select at least one sales category to display the monthly classification table.')
                else:
                    st.info('No sales transactions match the selected categories and sale-date filter.')
        else:
            st.info('No historical or 2026 sales records are available for classification.')

        # Date filtering in the conversion workspace follows the lead cohort date,
        # matching the original Lead Month Filter behaviour.
        df_conv_leads = apply_tab_date_filter(df_leads, 'Parsed_Date', 'conv', month_col='Month_Display')
        selected_conv_month = None
        if selected_conv_source != "All Sources":
            df_conv_leads = df_conv_leads[df_conv_leads['Mapped_Source'] == selected_conv_source]

        phone_lead_meta = df_conv_leads.dropna(subset=['Clean_Phone']).drop_duplicates(subset=['Clean_Phone'])
        phone_to_month = dict(zip(phone_lead_meta['Clean_Phone'], phone_lead_meta['Month_Display']))
        phone_to_pmonth = dict(zip(phone_lead_meta['Clean_Phone'], phone_lead_meta['Parsed_Month']))
        phone_to_pdate = dict(zip(phone_lead_meta['Clean_Phone'], phone_lead_meta['Parsed_Date']))
        phone_to_ddisplay = dict(zip(phone_lead_meta['Clean_Phone'], phone_lead_meta['Day_Display']))
        phone_to_source = dict(zip(phone_lead_meta['Clean_Phone'], phone_lead_meta['Mapped_Source']))
        phone_to_agent = dict(zip(phone_lead_meta['Clean_Phone'], phone_lead_meta['Agent']))

        # Calculate Total Leads for this tab from the independently filtered lead cohort.
        conv_tab_total_leads = len(df_conv_leads)

        df_c_filtered = df_sales.copy()
        
        valid_lead_phones = set(phone_to_month.keys()) - {"", "nan"}
        df_c_filtered = df_c_filtered[df_c_filtered['Clean_Phone'].isin(valid_lead_phones)].copy()

        df_c_filtered['Lead_Month_Display'] = df_c_filtered['Clean_Phone'].map(phone_to_month)
        df_c_filtered['Lead_Parsed_Month'] = df_c_filtered['Clean_Phone'].map(phone_to_pmonth)
        df_c_filtered['Lead_Parsed_Date'] = df_c_filtered['Clean_Phone'].map(phone_to_pdate)
        df_c_filtered['Lead_Day_Display'] = df_c_filtered['Clean_Phone'].map(phone_to_ddisplay)
        df_c_filtered['Lead_Mapped_Source'] = df_c_filtered['Clean_Phone'].map(phone_to_source)
        # Agent attribution in the monthly cohort drilldown follows the original lead owner,
        # while the overall conversion and revenue calculations remain unchanged.
        df_c_filtered['Lead_Agent'] = df_c_filtered['Clean_Phone'].map(phone_to_agent).fillna('Unassigned')

        # The lead cohort filter has already been applied to phone_lead_meta above.
        # Keep only sales whose phone belongs to that selected cohort.

        # ==============================================================================
        # DUAL-METRIC COMPILATION ENGINE (Unique Conversions vs Total Multi-Conversions)
        # ==============================================================================
        if not df_c_filtered.empty:
            # 1. Total Multi-Conversions (Count every transaction row)
            raw_c_lb = df_c_filtered.groupby('Agent').agg(
                Total_Sales_Multi=('Agent', 'count'),
                Live_Multi=('Cleaned_Payment_Status', lambda x: (x == 'Live').sum()),
                Cancelled_Multi=('Cleaned_Payment_Status', lambda x: (x == 'Cancelled').sum()),
                Pending_Multi=('Cleaned_Payment_Status', lambda x: (x == 'Pending').sum()),
                Revenue_Multi=('Live_Amount', 'sum')
            ).reset_index()

            # 2. Unique Conversions (Drop duplicate phone logs per agent hierarchy)
            df_c_unique = df_c_filtered.drop_duplicates(subset=['Agent', 'Clean_Phone']).copy()
            raw_c_lb_unique = df_c_unique.groupby('Agent').agg(
                Total_Sales_Unique=('Agent', 'count'),
                Live_Unique=('Cleaned_Payment_Status', lambda x: (x == 'Live').sum()),
                Cancelled_Unique=('Cleaned_Payment_Status', lambda x: (x == 'Cancelled').sum()),
                Pending_Unique=('Cleaned_Payment_Status', lambda x: (x == 'Pending').sum())
            ).reset_index()

            # Combine summaries 
            raw_c_lb = pd.merge(raw_c_lb, raw_c_lb_unique, on='Agent', how='outer').fillna(0)
            raw_c_lb = raw_c_lb.sort_values(by='Total_Sales_Multi', ascending=False)
            
            # Global Totals
            c_total_multi = int(raw_c_lb['Total_Sales_Multi'].sum())
            c_live_multi = int(raw_c_lb['Live_Multi'].sum())
            c_total_cancel_multi = int(raw_c_lb['Cancelled_Multi'].sum())
            c_pend_multi = int(raw_c_lb['Pending_Multi'].sum())
            c_revenue = raw_c_lb['Revenue_Multi'].sum()

            c_total_unique = int(df_c_filtered.drop_duplicates(subset=['Clean_Phone'])['Clean_Phone'].count())
            c_live_unique = int(df_c_filtered[df_c_filtered['Cleaned_Payment_Status'] == 'Live'].drop_duplicates(subset=['Clean_Phone'])['Clean_Phone'].count())
            c_total_cancel_unique = int(df_c_filtered[df_c_filtered['Cleaned_Payment_Status'] == 'Cancelled'].drop_duplicates(subset=['Clean_Phone'])['Clean_Phone'].count())
            c_pend_unique = int(df_c_filtered[df_c_filtered['Cleaned_Payment_Status'] == 'Pending'].drop_duplicates(subset=['Clean_Phone'])['Clean_Phone'].count())
        else:
            c_total_multi, c_live_multi, c_total_cancel_multi, c_pend_multi, c_revenue = 0, 0, 0, 0, 0.0
            c_total_unique, c_live_unique, c_total_cancel_unique, c_pend_unique = 0, 0, 0, 0
            raw_c_lb = pd.DataFrame()

        c_reason_counts = df_c_filtered['Cancel_Reason'].value_counts().to_dict()
        c_wc_cancel = c_reason_counts.get('WC Cancelled', 0) if 'WC Cancelled' in c_reason_counts else c_reason_counts.get('Welcome Call Cancelled', 0)
        c_pay_cancel = c_reason_counts.get('Payment Cancelled', 0)

        # Rates Calculations
        rate_total_unique = (c_total_unique / conv_tab_total_leads * 100) if conv_tab_total_leads > 0 else 0
        rate_total_multi = (c_total_multi / conv_tab_total_leads * 100) if conv_tab_total_leads > 0 else 0
        
        rate_live_unique = (c_live_unique / conv_tab_total_leads * 100) if conv_tab_total_leads > 0 else 0
        rate_live_multi = (c_live_multi / conv_tab_total_leads * 100) if conv_tab_total_leads > 0 else 0

        rate_cancel_unique = (c_total_cancel_unique / conv_tab_total_leads * 100) if conv_tab_total_leads > 0 else 0
        rate_cancel_multi = (c_total_cancel_multi / conv_tab_total_leads * 100) if conv_tab_total_leads > 0 else 0

        rate_pend_unique = (c_pend_unique / conv_tab_total_leads * 100) if conv_tab_total_leads > 0 else 0
        rate_pend_multi = (c_pend_multi / conv_tab_total_leads * 100) if conv_tab_total_leads > 0 else 0

        section_header("Conversion Overview", "Unique conversion metrics shown first; transaction totals shown in brackets")
        # UI Executive KPI Block Output
        cc0, cc1, cc2, cc3, cc4, cc5 = st.columns(6)
        cc0.markdown(f'<div class="metric-box"><div class="metric-label">Total Leads Pool</div><div class="metric-number">{conv_tab_total_leads:,}</div></div>', unsafe_allow_html=True)
        cc1.markdown(f'<div class="metric-box"><div class="metric-label">Total Converted</div><div class="metric-number">{c_total_unique:,} <span style="font-size:13px; font-weight:500; color:#475569;">({c_total_multi:,})</span><br><span style="font-size:11px; font-weight:600; color:#64748b;">{rate_total_unique:.1f}% ({rate_total_multi:.1f}%)</span></div></div>', unsafe_allow_html=True)
        cc2.markdown(f'<div class="metric-box"><div class="metric-label">🟢 Live (Accepted)</div><div class="metric-number" style="color:#16a34a;">{c_live_unique:,} <span style="font-size:13px; font-weight:500; color:#475569;">({c_live_multi:,})</span><br><span style="font-size:11px; font-weight:600; color:#16a34a;">{rate_live_unique:.1f}% ({rate_live_multi:.1f}%)</span></div></div>', unsafe_allow_html=True)
        cc3.markdown(f'<div class="metric-box"><div class="metric-label">🔴 Total Cancelled</div><div class="metric-number" style="color:#dc2626;">{c_total_cancel_unique:,} <span style="font-size:13px; font-weight:500; color:#475569;">({c_total_cancel_multi:,})</span><br><span style="font-size:11px; font-weight:600; color:#dc2626;">{rate_cancel_unique:.1f}% ({rate_cancel_multi:.1f}%)</span></div></div>', unsafe_allow_html=True)
        cc4.markdown(f'<div class="metric-box"><div class="metric-label">🟡 Pending Conversion</div><div class="metric-number" style="color:#ca8a04;">{c_pend_unique:,} <span style="font-size:13px; font-weight:500; color:#475569;">({c_pend_multi:,})</span><br><span style="font-size:11px; font-weight:600; color:#ca8a04;">{rate_pend_unique:.1f}% ({rate_pend_multi:.1f}%)</span></div></div>', unsafe_allow_html=True)
        cc5.markdown(f'<div class="metric-box"><div class="metric-label">💰 Invoiced Revenue</div><div class="metric-number">£{c_revenue:,.2f}</div></div>', unsafe_allow_html=True)

        # --- MONTHLY LEAD CONVERSION SUMMARY (TAB 3) ---
        section_header(
            "Monthly Lead Conversion Summary",
            "Converted / status percentages are measured against each month's lead pool. Delhi and Ranchi revenue show their share of monthly invoiced revenue.",
        )

        if not df_conv_leads.empty:
            # Use the filtered lead cohort as the month and branch spine, ensuring months
            # with leads but no converted sales still appear in the summary.
            monthly_lead_source = df_conv_leads.copy()
            monthly_lead_source["Summary_Month"] = (
                pd.to_datetime(monthly_lead_source["Parsed_Date"], errors="coerce")
                .dt.to_period("M")
                .dt.to_timestamp()
            )
            monthly_lead_source = monthly_lead_source.dropna(subset=["Summary_Month"])
            monthly_lead_counts = (
                monthly_lead_source.groupby("Summary_Month")
                .size()
                .rename("Leads")
            )

            monthly_conv_source = df_c_filtered.copy()
            if not monthly_conv_source.empty:
                monthly_conv_source["Summary_Month"] = (
                    pd.to_datetime(monthly_conv_source["Lead_Parsed_Date"], errors="coerce")
                    .dt.to_period("M")
                    .dt.to_timestamp()
                )
                monthly_conv_source = monthly_conv_source.dropna(subset=["Summary_Month"])
            else:
                monthly_conv_source["Summary_Month"] = pd.Series(dtype="datetime64[ns]")

            # The KPI's unique conversion metric counts distinct lead phones. Status
            # counts below use the same distinct-phone basis, while revenue follows
            # the KPI's Agent-grouped transaction basis (including repeat transactions).
            monthly_revenue_source = monthly_conv_source[
                monthly_conv_source["Agent"].notna()
            ].copy() if not monthly_conv_source.empty else monthly_conv_source.copy()

            monthly_month_keys = sorted(monthly_lead_counts.index.tolist(), reverse=True)
            monthly_conv_rows = []
            monthly_conv_lead_agent_details = {}
            monthly_conv_sales_agent_details = {}
            period_leads_total = int(monthly_lead_counts.sum())
            period_converted_total = int(monthly_conv_source["Clean_Phone"].nunique()) if not monthly_conv_source.empty else 0
            period_live_total = int(monthly_conv_source.loc[monthly_conv_source["Cleaned_Payment_Status"] == "Live", "Clean_Phone"].nunique()) if not monthly_conv_source.empty else 0
            period_cancelled_total = int(monthly_conv_source.loc[monthly_conv_source["Cleaned_Payment_Status"] == "Cancelled", "Clean_Phone"].nunique()) if not monthly_conv_source.empty else 0
            period_pending_total = int(monthly_conv_source.loc[monthly_conv_source["Cleaned_Payment_Status"] == "Pending", "Clean_Phone"].nunique()) if not monthly_conv_source.empty else 0

            period_revenue_by_branch = (
                monthly_revenue_source.groupby("Lead_Mapped_Source")["Live_Amount"].sum().to_dict()
                if not monthly_revenue_source.empty else {}
            )
            period_delhi_revenue = float(period_revenue_by_branch.get("Delhi", 0.0))
            period_ranchi_revenue = float(period_revenue_by_branch.get("Ranchi", 0.0))
            period_total_revenue = float(monthly_revenue_source["Live_Amount"].sum()) if not monthly_revenue_source.empty else 0.0

            for month_key in monthly_month_keys:
                month_leads = int(monthly_lead_counts.get(month_key, 0))
                month_conversions = monthly_conv_source[
                    monthly_conv_source["Summary_Month"] == month_key
                ] if not monthly_conv_source.empty else monthly_conv_source

                month_converted = int(month_conversions["Clean_Phone"].nunique()) if not month_conversions.empty else 0
                month_live = int(month_conversions.loc[month_conversions["Cleaned_Payment_Status"] == "Live", "Clean_Phone"].nunique()) if not month_conversions.empty else 0
                month_cancelled = int(month_conversions.loc[month_conversions["Cleaned_Payment_Status"] == "Cancelled", "Clean_Phone"].nunique()) if not month_conversions.empty else 0
                month_pending = int(month_conversions.loc[month_conversions["Cleaned_Payment_Status"] == "Pending", "Clean_Phone"].nunique()) if not month_conversions.empty else 0

                month_revenue_records = monthly_revenue_source[
                    monthly_revenue_source["Summary_Month"] == month_key
                ] if not monthly_revenue_source.empty else monthly_revenue_source
                month_revenue_by_branch = (
                    month_revenue_records.groupby("Lead_Mapped_Source")["Live_Amount"].sum().to_dict()
                    if not month_revenue_records.empty else {}
                )
                month_delhi_revenue = float(month_revenue_by_branch.get("Delhi", 0.0))
                month_ranchi_revenue = float(month_revenue_by_branch.get("Ranchi", 0.0))
                month_total_revenue = month_delhi_revenue + month_ranchi_revenue

                monthly_conv_rows.append({
                    "Month": pd.Timestamp(month_key),
                    "Leads": f"{month_leads:,} (100.0%)" if month_leads else "0 (0.0%)",
                    "Sales (Converted)": f"{month_converted:,} ({(month_converted / month_leads * 100) if month_leads else 0:.1f}%)",
                    "Live": f"{month_live:,} ({(month_live / month_leads * 100) if month_leads else 0:.1f}%)",
                    "Cancelled": f"{month_cancelled:,} ({(month_cancelled / month_leads * 100) if month_leads else 0:.1f}%)",
                    "Pending": f"{month_pending:,} ({(month_pending / month_leads * 100) if month_leads else 0:.1f}%)",
                    "Delhi Revenue": f"£{month_delhi_revenue:,.2f} ({(month_delhi_revenue / month_total_revenue * 100) if month_total_revenue else 0:.1f}%)",
                    "Ranchi Revenue": f"£{month_ranchi_revenue:,.2f} ({(month_ranchi_revenue / month_total_revenue * 100) if month_total_revenue else 0:.1f}%)",
                    "Total Invoiced Revenue": f"£{month_total_revenue:,.2f} ({(month_total_revenue / period_total_revenue * 100) if period_total_revenue else 0:.1f}%)",
                })

                # Agent breakdown is attributed to the owner of the original lead.
                # The monthly summary's existing unique-phone and revenue totals are not changed.
                lead_month_agents = monthly_lead_source[
                    monthly_lead_source["Summary_Month"] == month_key
                ].copy()
                if "Agent" not in lead_month_agents.columns:
                    lead_month_agents["Agent"] = "Unassigned"
                lead_month_agents["Agent"] = lead_month_agents["Agent"].fillna("Unassigned").astype(str)
                agent_lead_counts = lead_month_agents.groupby("Agent").size().to_dict()
                agent_names = sorted(agent_lead_counts.keys(), key=lambda name: (-agent_lead_counts[name], str(name).casefold()))
                agent_detail_rows = []

                for agent_name in agent_names:
                    agent_conversions = month_conversions[
                        month_conversions["Lead_Agent"].astype(str) == str(agent_name)
                    ] if not month_conversions.empty else month_conversions
                    agent_leads = int(agent_lead_counts.get(agent_name, 0))
                    agent_converted = int(agent_conversions["Clean_Phone"].nunique()) if not agent_conversions.empty else 0
                    agent_live = int(agent_conversions.loc[agent_conversions["Cleaned_Payment_Status"] == "Live", "Clean_Phone"].nunique()) if not agent_conversions.empty else 0
                    agent_cancelled = int(agent_conversions.loc[agent_conversions["Cleaned_Payment_Status"] == "Cancelled", "Clean_Phone"].nunique()) if not agent_conversions.empty else 0
                    agent_pending = int(agent_conversions.loc[agent_conversions["Cleaned_Payment_Status"] == "Pending", "Clean_Phone"].nunique()) if not agent_conversions.empty else 0

                    agent_revenue_records = monthly_revenue_source[
                        (monthly_revenue_source["Summary_Month"] == month_key)
                        & (monthly_revenue_source["Lead_Agent"].astype(str) == str(agent_name))
                    ] if not monthly_revenue_source.empty else monthly_revenue_source
                    agent_revenue_by_branch = (
                        agent_revenue_records.groupby("Lead_Mapped_Source")["Live_Amount"].sum().to_dict()
                        if not agent_revenue_records.empty else {}
                    )
                    agent_delhi_revenue = float(agent_revenue_by_branch.get("Delhi", 0.0))
                    agent_ranchi_revenue = float(agent_revenue_by_branch.get("Ranchi", 0.0))
                    agent_total_revenue = agent_delhi_revenue + agent_ranchi_revenue

                    agent_detail_rows.append({
                        "Agent": agent_name,
                        "Leads": f"{agent_leads:,} (100.0%)" if agent_leads else "0 (0.0%)",
                        "Sales (Converted)": f"{agent_converted:,} ({(agent_converted / agent_leads * 100) if agent_leads else 0:.1f}%)",
                        "Live": f"{agent_live:,} ({(agent_live / agent_leads * 100) if agent_leads else 0:.1f}%)",
                        "Cancelled": f"{agent_cancelled:,} ({(agent_cancelled / agent_leads * 100) if agent_leads else 0:.1f}%)",
                        "Pending": f"{agent_pending:,} ({(agent_pending / agent_leads * 100) if agent_leads else 0:.1f}%)",
                        "Delhi Revenue": f"£{agent_delhi_revenue:,.2f} ({(agent_delhi_revenue / agent_total_revenue * 100) if agent_total_revenue else 0:.1f}%)",
                        "Ranchi Revenue": f"£{agent_ranchi_revenue:,.2f} ({(agent_ranchi_revenue / agent_total_revenue * 100) if agent_total_revenue else 0:.1f}%)",
                        "Total Invoiced Revenue": f"£{agent_total_revenue:,.2f} ({(agent_total_revenue / month_total_revenue * 100) if month_total_revenue else 0:.1f}%)",
                    })

                monthly_conv_lead_agent_details[month_key] = pd.DataFrame(
                    agent_detail_rows,
                    columns=[
                        "Agent", "Leads", "Sales (Converted)", "Live", "Cancelled", "Pending",
                        "Delhi Revenue", "Ranchi Revenue", "Total Invoiced Revenue",
                    ],
                )

                # Sales-agent view: attribute converted customers, all sales
                # transactions, status outcomes and invoiced revenue to the Agent
                # recorded on the Sales worksheet. This remains scoped to the same
                # filtered lead cohort and month as the main conversion summary.
                sales_agent_source = month_conversions.copy()
                if not sales_agent_source.empty:
                    sales_agent_source["Sales_Agent"] = (
                        sales_agent_source["Agent"].fillna("Unassigned").astype(str).str.strip()
                    )
                    sales_agent_source.loc[
                        sales_agent_source["Sales_Agent"].isin(["", "nan", "None"]),
                        "Sales_Agent",
                    ] = "Unassigned"
                    sales_agent_names = (
                        sales_agent_source.groupby("Sales_Agent").size()
                        .sort_values(ascending=False).index.tolist()
                    )
                else:
                    sales_agent_source["Sales_Agent"] = pd.Series(dtype="object")
                    sales_agent_names = []

                sales_agent_detail_rows = []
                for sales_agent_name in sales_agent_names:
                    agent_sales_rows = sales_agent_source[
                        sales_agent_source["Sales_Agent"] == sales_agent_name
                    ].copy()
                    agent_transactions = int(len(agent_sales_rows))
                    agent_unique_customers = int(agent_sales_rows["Clean_Phone"].nunique())

                    agent_live_rows = agent_sales_rows[
                        agent_sales_rows["Cleaned_Payment_Status"] == "Live"
                    ]
                    agent_cancelled_rows = agent_sales_rows[
                        agent_sales_rows["Cleaned_Payment_Status"] == "Cancelled"
                    ]
                    agent_pending_rows = agent_sales_rows[
                        agent_sales_rows["Cleaned_Payment_Status"] == "Pending"
                    ]
                    agent_live_unique = int(agent_live_rows["Clean_Phone"].nunique())
                    agent_cancelled_unique = int(agent_cancelled_rows["Clean_Phone"].nunique())
                    agent_pending_unique = int(agent_pending_rows["Clean_Phone"].nunique())
                    agent_live_transactions = int(len(agent_live_rows))
                    agent_cancelled_transactions = int(len(agent_cancelled_rows))
                    agent_pending_transactions = int(len(agent_pending_rows))

                    agent_sales_revenue = agent_sales_rows[
                        agent_sales_rows["Agent"].notna()
                    ].copy()
                    agent_revenue_by_branch = (
                        agent_sales_revenue.groupby("Lead_Mapped_Source")["Live_Amount"].sum().to_dict()
                        if not agent_sales_revenue.empty else {}
                    )
                    agent_delhi_revenue = float(agent_revenue_by_branch.get("Delhi", 0.0))
                    agent_ranchi_revenue = float(agent_revenue_by_branch.get("Ranchi", 0.0))
                    agent_total_revenue = agent_delhi_revenue + agent_ranchi_revenue

                    sales_agent_detail_rows.append({
                        "Agent": str(sales_agent_name),
                        "Unique Customers": f"{agent_unique_customers:,}",
                        "Sales (Transactions)": f"{agent_transactions:,}",
                        "Live": (
                            f"{agent_live_unique:,} ({agent_live_transactions:,}) — "
                            f"[{(agent_live_unique / agent_unique_customers * 100) if agent_unique_customers else 0:.1f}% | "
                            f"{(agent_live_transactions / agent_transactions * 100) if agent_transactions else 0:.1f}%]"
                        ),
                        "Cancelled": (
                            f"{agent_cancelled_unique:,} ({agent_cancelled_transactions:,}) — "
                            f"[{(agent_cancelled_unique / agent_unique_customers * 100) if agent_unique_customers else 0:.1f}% | "
                            f"{(agent_cancelled_transactions / agent_transactions * 100) if agent_transactions else 0:.1f}%]"
                        ),
                        "Pending": (
                            f"{agent_pending_unique:,} ({agent_pending_transactions:,}) — "
                            f"[{(agent_pending_unique / agent_unique_customers * 100) if agent_unique_customers else 0:.1f}% | "
                            f"{(agent_pending_transactions / agent_transactions * 100) if agent_transactions else 0:.1f}%]"
                        ),
                        "Delhi Revenue": f"£{agent_delhi_revenue:,.2f} ({(agent_delhi_revenue / agent_total_revenue * 100) if agent_total_revenue else 0:.1f}%)",
                        "Ranchi Revenue": f"£{agent_ranchi_revenue:,.2f} ({(agent_ranchi_revenue / agent_total_revenue * 100) if agent_total_revenue else 0:.1f}%)",
                        "Total Invoiced Revenue": f"£{agent_total_revenue:,.2f} ({(agent_total_revenue / month_total_revenue * 100) if month_total_revenue else 0:.1f}%)",
                    })

                monthly_conv_sales_agent_details[month_key] = pd.DataFrame(
                    sales_agent_detail_rows,
                    columns=[
                        "Agent", "Unique Customers", "Sales (Transactions)", "Live", "Cancelled", "Pending",
                        "Delhi Revenue", "Ranchi Revenue", "Total Invoiced Revenue",
                    ],
                )

            # Fixed total row: this is rendered separately so interactive sorting of
            # monthly rows can never move it away from the bottom.
            monthly_conv_total = pd.DataFrame([{
                "Month": "TOTAL",
                "Leads": f"{period_leads_total:,} (100.0%)" if period_leads_total else "0 (0.0%)",
                "Sales (Converted)": f"{period_converted_total:,} ({(period_converted_total / period_leads_total * 100) if period_leads_total else 0:.1f}%)",
                "Live": f"{period_live_total:,} ({(period_live_total / period_leads_total * 100) if period_leads_total else 0:.1f}%)",
                "Cancelled": f"{period_cancelled_total:,} ({(period_cancelled_total / period_leads_total * 100) if period_leads_total else 0:.1f}%)",
                "Pending": f"{period_pending_total:,} ({(period_pending_total / period_leads_total * 100) if period_leads_total else 0:.1f}%)",
                "Delhi Revenue": f"£{period_delhi_revenue:,.2f} ({(period_delhi_revenue / period_total_revenue * 100) if period_total_revenue else 0:.1f}%)",
                "Ranchi Revenue": f"£{period_ranchi_revenue:,.2f} ({(period_ranchi_revenue / period_total_revenue * 100) if period_total_revenue else 0:.1f}%)",
                "Total Invoiced Revenue": f"£{period_total_revenue:,.2f} ({100.0 if period_total_revenue else 0.0:.1f}%)",
            }])

            monthly_conv_display = pd.DataFrame(
                monthly_conv_rows,
                columns=[
                    "Month", "Leads", "Sales (Converted)", "Live", "Cancelled", "Pending",
                    "Delhi Revenue", "Ranchi Revenue", "Total Invoiced Revenue",
                ],
            )
            conv_month_columns = {
                "Month": st.column_config.DateColumn("Month", format="MMM YYYY"),
                "Leads": st.column_config.TextColumn("Leads", help="Lead records in the selected cohort month."),
                "Sales (Converted)": st.column_config.TextColumn("Sales (Converted)", help="Distinct converted phone numbers; percentage of that month's leads."),
                "Live": st.column_config.TextColumn("Live", help="Distinct phones with at least one Live transaction; percentage of that month's leads."),
                "Cancelled": st.column_config.TextColumn("Cancelled", help="Distinct phones with at least one Cancelled transaction; percentage of that month's leads."),
                "Pending": st.column_config.TextColumn("Pending", help="Distinct phones with at least one Pending transaction; percentage of that month's leads."),
                "Delhi Revenue": st.column_config.TextColumn("Delhi Revenue", help="Invoiced revenue from Delhi-origin leads; percentage of that month's total invoiced revenue."),
                "Ranchi Revenue": st.column_config.TextColumn("Ranchi Revenue", help="Invoiced revenue from Ranchi-origin leads; percentage of that month's total invoiced revenue."),
                "Total Invoiced Revenue": st.column_config.TextColumn("Total Invoiced Revenue", help="Combined Delhi and Ranchi invoiced revenue; percentage of the selected-period total."),
            }

            conversion_status_colours = {
                "Live": "#16a34a",
                "Cancelled": "#dc2626",
                "Pending": "#eab308",
            }
            control_gradient, control_agent_view = st.columns([1.0, 1.25])
            with control_gradient:
                conversion_gradient_mode = st.radio(
                    "Gradient intensity",
                    ["Based on values", "Based on %"],
                    horizontal=True,
                    index=1,
                    key="conversion_monthly_gradient_mode",
                    help="Choose whether each cell's colour intensity follows its count / revenue or its displayed percentage.",
                )
            with control_agent_view:
                conversion_agent_view = st.radio(
                    "Agent-wise breakdown",
                    ["Lead Agents", "Sales Agents"],
                    horizontal=True,
                    index=0,
                    key="conversion_monthly_agent_view",
                    help="Lead Agents are the original owners in the Leads sheet. Sales Agents are the agents recorded against sales transactions.",
                )

            if conversion_agent_view == "Sales Agents":
                selected_conversion_details = monthly_conv_sales_agent_details
                selected_detail_label = "Sales Agent"
                st.caption(
                    "Sales-agent view attributes the selected lead cohort's converted customers, all sales transactions, "
                    "status outcomes and invoiced revenue to the Agent recorded on the Sales worksheet."
                )
            else:
                selected_conversion_details = monthly_conv_lead_agent_details
                selected_detail_label = "Lead Agent"
                st.caption(
                    "Lead-agent view attributes the monthly lead pool and its conversion outcomes to the original "
                    "Agent recorded on the Leads worksheet."
                )

            st.caption("Use the + button beside a month to reveal agent-wise conversion and revenue performance inline.")
            render_expandable_monthly_summary(
                monthly_conv_display,
                monthly_conv_total,
                selected_conversion_details,
                conversion_status_colours,
                conversion_gradient_mode,
                "vee-conversion-monthly-expandable",
                detail_first_column_label=selected_detail_label,
            )
            st.caption(
                "Monthly summary counts remain based on the lead cohort and distinct phone numbers. In Sales Agents view, "
                "unique-customer counts are deduplicated within each sales agent; repeat sales are shown in transaction counts. "
                "Revenue is transaction-based and Delhi / Ranchi values follow the originating lead branch."
            )
        else:
            st.info("No leads are available for the selected conversion cohort date range.")

        st.markdown("<br>", unsafe_allow_html=True)

        # --- ADJUSTED DYNAMIC QUALITY STATUS BREAKDOWN (TAB 3) ---
        if 'Quality status' in df_c_filtered.columns and not df_c_filtered.empty:
            df_c_filtered['Normalized_Quality'] = df_c_filtered['Quality status'].astype(str).str.strip()
            
            c_q_approved = df_c_filtered['Normalized_Quality'].str.lower().isin(['approved', 'approve']).sum()
            c_q_rejected = df_c_filtered['Normalized_Quality'].str.lower().isin(['rejected', 'reject']).sum()
            
            non_explicit_c = ['nan', 'none', '', 'approved', 'approve', 'rejected', 'reject']
            other_series_c = df_c_filtered[~df_c_filtered['Normalized_Quality'].str.lower().isin(non_explicit_c)]
            other_categories_c = other_series_c['Normalized_Quality'].value_counts().to_dict()
            
            explicit_sum_c = c_q_approved + c_q_rejected + sum(other_categories_c.values())
            
            c_q_pending = max(0, c_total_multi - explicit_sum_c)
            
            ordered_c_counts = {}
            if c_q_approved > 0: ordered_c_counts['Approved'] = c_q_approved
            if c_q_rejected > 0: ordered_c_counts['Rejected'] = c_q_rejected
            for cat_ck, cat_cv in other_categories_c.items():
                ordered_c_counts[cat_ck] = cat_cv
            if c_q_pending > 0: ordered_c_counts['Quality Pending'] = c_q_pending

            c_q_html = []
            for q_name, q_cnt in ordered_c_counts.items():
                q_pct = (q_cnt / c_total_multi * 100) if c_total_multi > 0 else 0
                c_q_html.append(f'<span class="breakdown-item">✨ <b>{q_name}:</b> {q_cnt:,} ({q_pct:.1f}%)</span>')
            c_q_string = " ".join(c_q_html) if c_q_html else '<span style="font-size:12px; color:#64748b;">No quality status variables found</span>'
        else:
            c_q_pending = c_total_multi
            c_pct_pending = 100.0 if c_total_multi > 0 else 0
            c_q_string = f'<span class="breakdown-item">✨ <b>Quality Pending:</b> {c_q_pending:,} ({c_pct_pending:.1f}%)</span>'

        st.markdown(
            f'<div class="breakdown-strip">'
            f'  <div class="breakdown-title">🛡️ Quality Status Breakdown</div>'
            f'  <div class="breakdown-sub-box">{c_q_string}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        # --- WLCM STATUS BREAKDOWN (TAB 3) ---
        if 'WlcmStatus' in df_c_filtered.columns and not df_c_filtered.empty:
            c_w_counts = df_c_filtered['WlcmStatus'].astype(str).str.strip().value_counts().to_dict()
            c_w_html = []
            for w_name, w_cnt in c_w_counts.items():
                if w_name not in ['nan', 'None', '']:
                    w_pct = (w_cnt / c_total_multi * 100) if c_total_multi > 0 else 0
                    c_w_html.append(f'<span class="breakdown-item">📞 <b>{w_name}:</b> {w_cnt:,} ({w_pct:.1f}%)</span>')
            c_w_string = " ".join(c_w_html) if c_w_html else '<span style="font-size:12px; color:#64748b;">No welcome call status metrics found</span>'
        else:
            c_w_string = '<span style="font-size:12px; color:#64748b;">WlcmStatus column missing or empty in context</span>'

        st.markdown(
            f'<div class="breakdown-strip">'
            f'  <div class="breakdown-title">👋 Wlcm Status Breakdown</div>'
            f'  <div class="breakdown-sub-box">{c_w_string}</div>'
            f'</div>',
            unsafe_allow_html=True
        )

        # --- CANCELLATION BREAKDOWN (TAB 3) ---
        df_c_disallowed_only = df_c_filtered[df_c_filtered['Cancel_Reason'] == 'Payment Cancelled']
        c_sub_cat_counts = df_c_disallowed_only['Disallowed_Subcategory'].value_counts().to_dict()
        
        c_sub_html_items = []
        for cat_name, count in c_sub_cat_counts.items():
            if cat_name not in ['None', 'nan', '']:
                pct = (count / c_pay_cancel * 100) if c_pay_cancel > 0 else 0
                c_sub_html_items.append(f'<span class="breakdown-item">⚠️ <b>{cat_name}:</b> {count:,} ({pct:.1f}%)</span>')
        
        c_sub_cat_string = " ".join(c_sub_html_items) if c_sub_html_items else '<span style="font-size:12px; color:#64748b;">No category text discovered in column metrics</span>'

        st.markdown(
            f'<div class="breakdown-strip">'
            f'  <div class="breakdown-title">🔍 Cancellation Reason Breakdown</div>'
            f'  <div class="breakdown-sub-box" style="margin-bottom: 8px;">'
            f'      <span style="font-size:13px; color:#334155;">📋 <b>Welcome Call Cancelled:</b> {c_wc_cancel:,} records ({(c_wc_cancel/c_total_cancel_multi*100 if c_total_cancel_multi > 0 else 0):.1f}%)</span>'
            f'  </div>'
            f'  <div style="border-top: 1px dashed #cbd5e1; margin: 8px 0;"></div>'
            f'  <div class="breakdown-title" style="font-size:11px; color:#64748b;">🚫 Payment Status Cancelled Subcategories ({c_pay_cancel:,} Total):</div>'
            f'  <div class="breakdown-sub-box">'
            f'      {c_sub_cat_string}'
            f'  </div>'
            f'</div>', 
            unsafe_allow_html=True
        )

        st.markdown("<br>", unsafe_allow_html=True)

        section_header("Conversion Performance", "Consultant conversion volume and lead-origin trend")
        col_c_table, col_c_chart = st.columns([4, 5], gap="large")
        
        with col_c_table:
            st.markdown('<div class="section-header">Agent Conversion & Revenue Summary</div>', unsafe_allow_html=True)
            if not df_c_filtered.empty:
                c_leaderboard = pd.DataFrame()
                c_leaderboard['Agent'] = raw_c_lb['Agent']
                
                # Format Leaderboard Rows to show: Unique (Total Volume) with Bracketed Percentages
                c_leaderboard['Total_Converted'] = raw_c_lb.apply(
                    lambda r: f"{int(r['Total_Sales_Unique'])} ({int(r['Total_Sales_Multi'])})", axis=1
                )
                
                c_leaderboard['Live'] = raw_c_lb.apply(
                    lambda r: f"{int(r['Live_Unique'])} ({int(r['Live_Multi'])}) — [{(r['Live_Unique']/r['Total_Sales_Unique']*100 if r['Total_Sales_Unique'] > 0 else 0):.1f}% | {(r['Live_Multi']/r['Total_Sales_Multi']*100 if r['Total_Sales_Multi'] > 0 else 0):.1f}%]", axis=1
                )
                
                c_leaderboard['Cancelled'] = raw_c_lb.apply(
                    lambda r: f"{int(r['Cancelled_Unique'])} ({int(r['Cancelled_Multi'])}) — [{(r['Cancelled_Unique']/r['Total_Sales_Unique']*100 if r['Total_Sales_Unique'] > 0 else 0):.1f}% | {(r['Cancelled_Multi']/r['Total_Sales_Multi']*100 if r['Total_Sales_Multi'] > 0 else 0):.1f}%]", axis=1
                )
                
                c_leaderboard['Pending'] = raw_c_lb.apply(
                    lambda r: f"{int(r['Pending_Unique'])} ({int(r['Pending_Multi'])}) — [{(r['Pending_Unique']/r['Total_Sales_Unique']*100 if r['Total_Sales_Unique'] > 0 else 0):.1f}% | {(r['Pending_Multi']/r['Total_Sales_Multi']*100 if r['Total_Sales_Multi'] > 0 else 0):.1f}%]", axis=1
                )
                
                c_leaderboard['Revenue'] = raw_c_lb['Revenue_Multi']
                
                # Append Summary Total Row
                c_total_row = pd.DataFrame([{
                    'Agent': 'TOTAL',
                    'Total_Converted': f"{c_total_unique} ({c_total_multi})",
                    'Live': f"{c_live_unique} ({c_live_multi}) — [{c_live_unique/c_total_unique*100 if c_total_unique > 0 else 0:.1f}% | {c_live_multi/c_total_multi*100 if c_total_multi > 0 else 0:.1f}%]",
                    'Cancelled': f"{c_total_cancel_unique} ({c_total_cancel_multi}) — [{c_total_cancel_unique/c_total_unique*100 if c_total_unique > 0 else 0:.1f}% | {c_total_cancel_multi/c_total_multi*100 if c_total_multi > 0 else 0:.1f}%]",
                    'Pending': f"{c_pend_unique} ({c_pend_multi}) — [{c_pend_unique/c_total_unique*100 if c_total_unique > 0 else 0:.1f}% | {c_pend_multi/c_total_multi*100 if c_total_multi > 0 else 0:.1f}%]",
                    'Revenue': c_revenue
                }])
                c_leaderboard = pd.concat([c_leaderboard, c_total_row], ignore_index=True)
            else:
                c_leaderboard = pd.DataFrame(columns=["Agent", "Total_Converted", "Live", "Cancelled", "Pending", "Revenue"])

            st.dataframe(c_leaderboard.reset_index(drop=True), column_config={
                "Agent": st.column_config.TextColumn("Consultant Name"),
                "Total_Converted": st.column_config.TextColumn("Unique (Total) Volume"),
                "Live": st.column_config.TextColumn("🟢 Live Metrics [Uniq% | Multi%]"),
                "Cancelled": st.column_config.TextColumn("🔴 Cancelled Metrics [Uniq% | Multi%]"),
                "Pending": st.column_config.TextColumn("🟡 Pending Metrics [Uniq% | Multi%]"),
                "Revenue": st.column_config.NumberColumn("💰 Live Revenue", format="£%.2f"),
            }, hide_index=True, use_container_width=True, height=400)
            
        with col_c_chart:
            st.markdown('<div class="section-header">Lead Conversion Over Time (Total Volumes)</div>', unsafe_allow_html=True)
            if not df_c_filtered.empty:
                if st.session_state.get('conv_date_mode') != "All Records":
                    c_trend_df = df_c_filtered.groupby(['Lead_Parsed_Date', 'Lead_Day_Display', 'Cleaned_Payment_Status']).size().reset_index(name='Volume').sort_values('Lead_Parsed_Date')
                    cx_col, sx_lbl = 'Lead_Day_Display', 'Date'
                else:
                    c_trend_df = df_c_filtered.groupby(['Lead_Parsed_Month', 'Lead_Month_Display', 'Cleaned_Payment_Status']).size().reset_index(name='Volume').sort_values('Lead_Parsed_Month')
                    cx_col, sx_lbl = 'Lead_Month_Display', 'Month'
                
                fig_c = px.line(c_trend_df, x=cx_col, y='Volume', color='Cleaned_Payment_Status',
                                labels={cx_col: sx_lbl, 'Volume': 'Sales Volume', 'Cleaned_Payment_Status': 'Status'},
                                color_discrete_map={'Live': '#16a34a', 'Cancelled': '#dc2626', 'Pending': '#ca8a04'}, markers=True)
                fig_c.update_layout(paper_bgcolor='#ffffff', plot_bgcolor='#ffffff', font=dict(family="Inter, sans-serif", size=11),
                                    xaxis=dict(showgrid=False, linecolor='#cbd5e1'), yaxis=dict(showgrid=True, gridcolor='#f1f5f9', title=None),
                                    legend=dict(title=None, orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1), height=380, margin=dict(l=15, r=15, t=10, b=10))
                st.plotly_chart(fig_c, use_container_width=True, config={'displayModeBar': False})
            else:
                st.info("No converted leads found for this month filter.")
