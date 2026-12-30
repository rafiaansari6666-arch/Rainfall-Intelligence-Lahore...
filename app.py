"""
Rainfall Intelligence – Lahore
Main Streamlit entry point, theme styling, session initialization, and sidebar navigation.
"""

from pathlib import Path
import streamlit as st

from pages import (
    ai_assistant,
    ai_prediction,
    dashboard,
    data_management,
    data_upload,
    gis_mapping,
    historical_analysis,
    interpolation,
    reports,
    trend_analysis,
)

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "assets" / "logo.png"

# Exact 10-page navigation menu required by project specification
NAV_PAGES = {
    "Dashboard": ("📊", dashboard.render),
    "Upload Rainfall Data": ("📤", data_upload.render),
    "Data Management": ("🗂️", data_management.render),
    "Historical Rainfall Analysis": ("📈", historical_analysis.render),
    "Rainfall Trend Analysis": ("📉", trend_analysis.render),
    "GIS Rainfall Mapping": ("🗺️", gis_mapping.render),
    "Spatial Interpolation": ("🌐", interpolation.render),
    "AI Rainfall Prediction": ("🤖", ai_prediction.render),
    "AI Rainfall Assistant": ("💬", ai_assistant.render),
    "Research Reports": ("📄", reports.render),
}


def init_session_state() -> None:
    """Initialize application-wide session state keys."""
    defaults = {
        "current_page": "Dashboard",
        "rainfall_df": None,
        "raw_df": None,
        "uploaded_filename": None,
        "dataset_meta": {},
        "validation_report": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def inject_custom_css() -> None:
    """Apply a clean, modern blue-and-white scientific dashboard theme."""
    st.markdown(
        """
        <style>
        /* Main background & typography */
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
        }
        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 1px solid #E2E8F0;
        }
        /* Scientific KPI card */
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 3px solid #1D4ED8;
            border-radius: 10px;
            padding: 16px 18px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
            margin-bottom: 10px;
        }
        .kpi-label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #64748B;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.55rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.2;
        }
        .kpi-sub {
            font-size: 0.78rem;
            color: #475569;
            margin-top: 4px;
        }
        /* Section banner */
        .page-header {
            background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 60%, #0284C7 100%);
            color: #FFFFFF;
            padding: 20px 26px;
            border-radius: 12px;
            margin-bottom: 20px;
            box-shadow: 0 4px 12px rgba(29, 78, 216, 0.15);
        }
        .page-header h1 {
            color: #FFFFFF !important;
            font-size: 1.65rem;
            margin: 0 0 4px 0;
            font-weight: 700;
        }
        .page-header p {
            color: #E0F2FE;
            margin: 0;
            font-size: 0.92rem;
        }
        /* Sidebar status box */
        .status-box {
            background: #F1F5F9;
            border: 1px solid #CBD5E1;
            border-radius: 8px;
            padding: 12px;
            font-size: 0.82rem;
            color: #334155;
        }
        .status-box.loaded {
            background: #EFF6FF;
            border-color: #93C5FD;
            color: #1E3A8A;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> str:
    """Render the sidebar brand header, navigation menu, and active dataset status."""
    with st.sidebar:
        col_logo, col_title = st.columns([1, 3])
        with col_logo:
            if LOGO_PATH.exists():
                st.image(str(LOGO_PATH), width=52)
        with col_title:
            st.markdown(
                "<div style='font-weight:700; font-size:1.05rem; color:#1E3A8A; line-height:1.2;'>"
                "Rainfall Intelligence</div>"
                "<div style='font-size:0.8rem; color:#64748B;'>Lahore Climate Platform</div>",
                unsafe_allow_html=True,
            )

        st.divider()
        st.caption("NAVIGATION")

        page_names = list(NAV_PAGES.keys())
        current_idx = (
            page_names.index(st.session_state["current_page"])
            if st.session_state["current_page"] in page_names
            else 0
        )

        selected_page = st.radio(
            label="Navigation",
            options=page_names,
            index=current_idx,
            format_func=lambda name: f"{NAV_PAGES[name][0]}  {name}",
            label_visibility="collapsed",
        )
        st.session_state["current_page"] = selected_page

        st.divider()
        st.caption("DATASET STATUS")
        df = st.session_state.get("rainfall_df")
        if df is not None and not df.empty:
            filename = st.session_state.get("uploaded_filename", "Uploaded File")
            meta = st.session_state.get("dataset_meta", {})
            n_stations = df["Station_Name"].dropna().nunique()
            years = df["Year"].dropna()
            yr_range = f"{int(years.min())}–{int(years.max())}" if not years.empty else "N/A"
            coords_badge = "Yes" if meta.get("has_coordinates") else "No (Stats only)"
            st.markdown(
                f"""
                <div class="status-box loaded">
                    <strong>Active Dataset</strong><br/>
                    <span>📄 {filename}</span><br/>
                    <span>📊 {len(df):,} observations</span><br/>
                    <span>📍 {n_stations} station(s) | Coords: {coords_badge}</span><br/>
                    <span>📅 Years: {yr_range}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="status-box">
                    <strong>No Dataset Loaded</strong><br/>
                    Go to <b>Upload Rainfall Data</b> to load a single Excel or CSV file.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            "<div style='margin-top:18px; font-size:0.75rem; color:#94A3B8;'>"
            "Study Area: Lahore, Pakistan<br/>"
            "CRS: WGS 84 / UTM Zone 43N (EPSG:32643)"
            "</div>",
            unsafe_allow_html=True,
        )

    return selected_page


def main() -> None:
    """Application main loop."""
    st.set_page_config(
        page_title="Rainfall Intelligence – Lahore",
        page_icon="🌧️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    init_session_state()
    inject_custom_css()
    selected_page = render_sidebar()

    _, render_fn = NAV_PAGES[selected_page]
    render_fn()


if __name__ == "__main__":
    main()
