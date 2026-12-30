"""Data Management Page – Rainfall Intelligence – Lahore."""

import io
import pandas as pd
import streamlit as st


def render() -> None:
    """Render the Data Management page."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Data Management</h1>
            <p>Inspect, filter, and export the active session rainfall dataset.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df: pd.DataFrame | None = st.session_state.get("rainfall_df")
    if df is None or df.empty:
        st.info("No dataset loaded yet. Please upload a file on **Upload Rainfall Data**.")
        return

    st.subheader("Active Session Dataset")
    st.caption(f"File: `{st.session_state.get('uploaded_filename')}` — {len(df):,} rows")
    st.dataframe(df, use_container_width=True, height=400)

    col1, col2 = st.columns(2)
    with col1:
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Standardized CSV",
            data=csv_bytes,
            file_name="lahore_rainfall_standardized.csv",
            mime="text/csv",
        )
    with col2:
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Rainfall_Data")
        st.download_button(
            "Download Processed Excel (.xlsx)",
            data=buf.getvalue(),
            file_name="lahore_rainfall_processed.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
