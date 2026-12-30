"""
Upload Rainfall Data Page – Rainfall Intelligence – Lahore
Handles single-file Excel/CSV upload, automatic format & column detection,
manual column mapping override, non-destructive validation, and session loading.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import streamlit as st

from utils.data_processing import (
    FORMAT_ANNUAL,
    FORMAT_LONG,
    FORMAT_WIDE,
    FORMAT_WIDE_MONTHS,
    detect_format_and_columns,
    get_excel_sheet_names,
    load_boundary_file,
    read_uploaded_file,
    standardize_rainfall_dataframe,
)
from utils.validation import validate_rainfall_data

UPLOAD_DIR = Path(__file__).resolve().parent.parent / "data" / "uploads"


def _col_select_index(options: List[str], detected: Optional[str]) -> int:
    """Return index of detected column in options list (which starts with '<None>')."""
    if detected and detected in options:
        return options.index(detected)
    return 0


def render() -> None:
    """Render the Upload Rainfall Data page."""
    st.markdown(
        """
        <div class="page-header">
            <h1>Upload Rainfall Data</h1>
            <p>Upload a single Excel (.xlsx, .xls) or CSV (.csv) rainfall file — no other dataset is required.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Select Rainfall Dataset (.xlsx, .xls, .csv)",
        type=["xlsx", "xls", "csv"],
        help="Upload a single rainfall file in Long, Annual, or Wide format. Coordinates are optional.",
    )

    if uploaded_file is None:
        if st.session_state.get("rainfall_df") is not None:
            st.success(
                f"Active dataset in session: **{st.session_state.get('uploaded_filename')}** "
                f"({len(st.session_state['rainfall_df']):,} rows). Upload a new file above to replace it."
            )
        else:
            st.info("Choose a rainfall Excel or CSV file above to begin.")
        return

    file_bytes = uploaded_file.getvalue()
    filename = uploaded_file.name
    ext = filename.lower().rsplit(".", 1)[-1]

    # Sheet selection for Excel files
    selected_sheet: Optional[str] = None
    if ext in ("xlsx", "xls"):
        try:
            sheets = get_excel_sheet_names(file_bytes, filename)
            if len(sheets) > 1:
                selected_sheet = st.selectbox("Select Excel Worksheet", options=sheets)
            else:
                selected_sheet = sheets[0] if sheets else None
        except Exception as exc:
            st.error(f"Could not inspect Excel worksheets: {exc}")
            return

    # Read raw file
    try:
        with st.spinner("Reading uploaded file..."):
            raw_df = read_uploaded_file(file_bytes, filename, sheet_name=selected_sheet)
    except Exception as exc:
        st.error(f"Failed to read '{filename}': {exc}")
        return

    if raw_df.empty:
        st.error("The uploaded file contains no rows.")
        return

    st.subheader("1. Raw Data Preview")
    st.caption(f"Showing up to 100 rows of `{filename}` ({len(raw_df):,} total rows, {len(raw_df.columns)} columns).")
    st.dataframe(raw_df.head(100), use_container_width=True, height=240)

    # ------------------------------------------------------------------
    # 2. Automatic Format & Column Detection + Manual Override
    # ------------------------------------------------------------------
    st.subheader("2. Format & Column Mapping")
    detection = detect_format_and_columns(raw_df)
    detected_format = detection["format_type"]
    detected_map = detection["mapping"]

    conf_color = {"high": "green", "medium": "orange", "low": "red"}.get(
        detection["confidence"], "blue"
    )
    st.markdown(
        f"**Auto-Detection Confidence:** :{conf_color}[{detection['confidence'].upper()}] "
        f"— Detected **{detected_format}**"
    )
    for note in detection["notes"]:
        st.caption(f"• {note}")

    format_options = [FORMAT_LONG, FORMAT_ANNUAL, FORMAT_WIDE, FORMAT_WIDE_MONTHS]
    chosen_format = st.selectbox(
        "Dataset Format",
        options=format_options,
        index=format_options.index(detected_format),
    )

    col_options = ["<None>"] + list(raw_df.columns)

    c1, c2, c3 = st.columns(3)
    with c1:
        station_choice = st.selectbox(
            "Station Name Column",
            options=col_options,
            index=_col_select_index(col_options, detected_map.get("station")),
        )
    with c2:
        lon_choice = st.selectbox(
            "Longitude Column (Optional)",
            options=col_options,
            index=_col_select_index(col_options, detected_map.get("longitude")),
        )
    with c3:
        lat_choice = st.selectbox(
            "Latitude Column (Optional)",
            options=col_options,
            index=_col_select_index(col_options, detected_map.get("latitude")),
        )

    mapping: Dict[str, Any] = {
        "station": None if station_choice == "<None>" else station_choice,
        "longitude": None if lon_choice == "<None>" else lon_choice,
        "latitude": None if lat_choice == "<None>" else lat_choice,
        "date": None,
        "year": None,
        "rainfall": None,
        "year_columns": [],
    }

    if chosen_format == FORMAT_LONG:
        d1, d2 = st.columns(2)
        with d1:
            date_choice = st.selectbox(
                "Date Column *",
                options=col_options,
                index=_col_select_index(col_options, detected_map.get("date")),
            )
            mapping["date"] = None if date_choice == "<None>" else date_choice
        with d2:
            rain_choice = st.selectbox(
                "Rainfall (mm) Column *",
                options=col_options,
                index=_col_select_index(col_options, detected_map.get("rainfall")),
            )
            mapping["rainfall"] = None if rain_choice == "<None>" else rain_choice

    elif chosen_format == FORMAT_ANNUAL:
        a1, a2 = st.columns(2)
        with a1:
            year_choice = st.selectbox(
                "Year Column *",
                options=col_options,
                index=_col_select_index(col_options, detected_map.get("year")),
            )
            mapping["year"] = None if year_choice == "<None>" else year_choice
        with a2:
            rain_choice = st.selectbox(
                "Rainfall (mm) Column *",
                options=col_options,
                index=_col_select_index(col_options, detected_map.get("rainfall")),
            )
            mapping["rainfall"] = None if rain_choice == "<None>" else rain_choice

    elif chosen_format == FORMAT_WIDE:
        default_ycols = detected_map.get("year_columns") or []
        selected_ycols = st.multiselect(
            "Select Year Columns (e.g. 2015, 2016, ..., 2025) *",
            options=list(raw_df.columns),
            default=[c for c in default_ycols if c in raw_df.columns],
        )
        mapping["year_columns"] = selected_ycols

    elif chosen_format == FORMAT_WIDE_MONTHS:
        default_mcols = detected_map.get("month_columns") or []
        m1, m2, m3 = st.columns([2, 1, 1])
        with m1:
            selected_mcols = st.multiselect(
                "Select Monthly Columns (e.g. Jan..Dec or 2020-01..2020-12) *",
                options=list(raw_df.columns),
                default=[c for c in default_mcols if c in raw_df.columns],
            )
            mapping["month_columns"] = selected_mcols
        with m2:
            year_choice = st.selectbox(
                "Year Column (Optional)",
                options=col_options,
                index=_col_select_index(col_options, detected_map.get("year")),
            )
            mapping["year"] = None if year_choice == "<None>" else year_choice
        with m3:
            if year_choice == "<None>":
                use_default_yr = st.checkbox("Assign Default Year", value=True)
                if use_default_yr:
                    inferred_yr = 2015
                    for token in filename.replace(".", " ").split():
                        if token.isdigit() and 1900 <= int(token) <= 2100:
                            inferred_yr = int(token)
                            break
                    mapping["default_year"] = int(
                        st.number_input("Year", min_value=1900, max_value=2100, value=inferred_yr, step=1)
                    )

    # Optional Lahore Study-Area Boundary Upload
    with st.expander("Optional: Upload Lahore Study-Area Boundary (GeoJSON, Shapefile ZIP, GeoPackage)", expanded=False):
        st.caption(
            "If provided, station coordinates will be validated against this boundary. "
            "No district boundary is invented if omitted."
        )
        boundary_file = st.file_uploader(
            "Select Boundary File (.geojson, .json, .zip, .gpkg)",
            type=["geojson", "json", "zip", "gpkg"],
            key="upload_boundary_file",
        )
        if boundary_file is not None:
            try:
                gdf_boundary = load_boundary_file(boundary_file.getvalue(), boundary_file.name)
                st.session_state["lahore_boundary"] = gdf_boundary
                st.session_state["boundary_filename"] = boundary_file.name
                st.success(f"Loaded boundary: **{boundary_file.name}** ({len(gdf_boundary)} feature(s)).")
            except Exception as exc:
                st.error(f"Failed to load boundary file: {exc}")
        elif st.session_state.get("lahore_boundary") is not None:
            st.info(f"Using active boundary: **{st.session_state.get('boundary_filename', 'Uploaded Boundary')}**")

    # Standardize & validate
    try:
        std_df, parse_info = standardize_rainfall_dataframe(raw_df, chosen_format, mapping)
    except ValueError as exc:
        st.warning(f"Complete the required column mapping above: {exc}")
        return

    boundary_gdf = st.session_state.get("lahore_boundary")
    report = validate_rainfall_data(std_df, parse_info, boundary_gdf=boundary_gdf)

    # ------------------------------------------------------------------
    # 3. Data-Quality Summary (Non-Destructive)
    # ------------------------------------------------------------------
    st.subheader("3. Data-Quality Summary")
    st.caption(
        "Validation is non-destructive: no rows have been deleted or modified. "
        "Review any flagged issues below before loading the dataset."
    )

    status = report["status"]
    if status == "Passed":
        st.success("All data-quality checks passed with zero issues.")
    elif status == "Warnings":
        st.warning("Data loaded with warnings. Please review the flagged items below.")
    else:
        st.error("Data-quality issues were detected. Please review the details below.")

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Total Records", f"{report['total_rows']:,}")
    m2.metric("Missing Values", f"{report['total_missing']:,}")
    m3.metric("Duplicates", f"{report['duplicate_count']:,}")
    m4.metric("Invalid Coords", f"{report['invalid_coord_count']:,}")
    m5.metric("Negative Rain", f"{report['negative_count']:,}")
    m6.metric("Date / Parse Errors", f"{report['date_error_count'] + report['rainfall_error_count']:,}")

    with st.expander("Review Detailed Data-Quality Issues", expanded=(status != "Passed")):
        if report["total_missing"] > 0:
            st.markdown("**Missing Values by Column:**")
            st.json(report["missing_summary"])
            st.dataframe(report["missing_rows"].head(50), use_container_width=True)

        if report["duplicate_count"] > 0:
            st.markdown(f"**Duplicate Records ({report['duplicate_count']} extra row(s)):**")
            st.dataframe(report["duplicate_rows"].head(50), use_container_width=True)

        if not report["date_parse_failures"].empty:
            st.markdown("**Incorrect / Unparseable Date Formats:**")
            st.dataframe(report["date_parse_failures"].head(50), use_container_width=True)

        if not report["rainfall_parse_failures"].empty:
            st.markdown("**Non-Numeric Rainfall Entries:**")
            st.dataframe(report["rainfall_parse_failures"].head(50), use_container_width=True)

        if report["invalid_coord_count"] > 0:
            st.markdown("**Invalid Coordinates:**")
            if not report["coord_parse_failures"].empty:
                st.dataframe(report["coord_parse_failures"].head(50), use_container_width=True)
            if not report["invalid_coord_rows"].empty:
                st.dataframe(report["invalid_coord_rows"].head(50), use_container_width=True)

        if not report.get("boundary_checked") and parse_info.get("has_coordinates"):
            st.caption(
                "Study-area boundary check: skipped (no Lahore boundary file uploaded)."
            )
        elif report["outside_lahore_count"] > 0:
            st.info(
                f"{report['outside_lahore_count']} record(s) have coordinates outside the "
                "uploaded Lahore study-area boundary. Verify if these stations are regional "
                "or if Latitude/Longitude were swapped."
            )
            st.dataframe(report["outside_lahore_rows"].head(50), use_container_width=True)

        if report["negative_count"] > 0:
            st.markdown("**Negative Rainfall Values:**")
            st.dataframe(report["negative_rows"].head(50), use_container_width=True)

        if report["unusual_count"] > 0:
            thresh = report.get("unusual_threshold_mm")
            st.markdown(
                f"**Unusual / Extreme Rainfall Values** (above {thresh} mm; flagged for review only):"
            )
            st.dataframe(report["unusual_rows"].head(50), use_container_width=True)

        if (
            report["total_missing"] == 0
            and report["duplicate_count"] == 0
            and report["invalid_coord_count"] == 0
            and report["negative_count"] == 0
            and report["date_error_count"] == 0
            and report["rainfall_error_count"] == 0
            and report["unusual_count"] == 0
        ):
            st.write("No data-quality anomalies detected.")

    # ------------------------------------------------------------------
    # 4. Standardized Preview & Save to Session
    # ------------------------------------------------------------------
    st.subheader("4. Standardized Dataset Preview & Load")
    st.dataframe(std_df.head(100), use_container_width=True, height=240)

    if st.button("Confirm & Load Dataset into Session", type="primary"):
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        save_path = UPLOAD_DIR / filename
        save_path.write_bytes(file_bytes)

        st.session_state["raw_df"] = raw_df
        st.session_state["rainfall_df"] = std_df
        st.session_state["uploaded_filename"] = filename
        st.session_state["dataset_meta"] = {
            "source_format": chosen_format,
            "has_coordinates": parse_info["has_coordinates"],
            "has_monthly_data": parse_info["has_monthly_data"],
            "sheet_name": selected_sheet,
            "saved_path": str(save_path),
        }
        st.session_state["validation_report"] = report
        st.success(
            f"Loaded **{filename}** ({len(std_df):,} records) into the active session! "
            "You can now explore the **Dashboard** and analysis pages."
        )
