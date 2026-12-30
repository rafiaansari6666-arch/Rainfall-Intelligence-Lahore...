"""Spatial Interpolation Page – Scheduled for Stage 4."""

import streamlit as st


def render() -> None:
    """Render the Spatial Interpolation page."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Spatial Interpolation</h1>
            <p>IDW, Thin-Plate Spline (RBF), and Ordinary Kriging with cross-validation &amp; GeoTIFF export.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.info("This module is scheduled for **Stage 4** (Spatial Interpolation & GeoTIFF Export).")
