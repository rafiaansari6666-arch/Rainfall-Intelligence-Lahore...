# Rainfall Intelligence – Lahore

A modern, AI-powered climate analytics, GIS spatial interpolation, and machine learning forecasting web application built for **Lahore, Pakistan**.

Designed for academic research, GIS analysis, climate studies, and rainfall-based decision-making, the platform requires **only a single uploaded Excel (`.xlsx`, `.xls`) or CSV (`.csv`) rainfall dataset**—no external shapefiles, DEMs, or auxiliary GIS layers are mandatory.

## Key Capabilities

- **Single-File Data Upload & Validation**: Supports Long (`Date`), Annual (`Year`), and Wide (`2015..2025`) formats with automatic column detection, manual override, and non-destructive data-quality reporting.
- **Interactive Dashboard**: Real-time KPIs, annual/monthly/station/distribution/trend charts, and dynamic filters computed strictly from your uploaded dataset.
- **Historical & Trend Analysis**: Seasonal/monthly/annual statistics, anomalies, linear regression, Mann-Kendall trend test, and Sen's slope estimator.
- **GIS Mapping & Spatial Interpolation**: Station-based Folium mapping (WGS 84 / UTM Zone 43N, `EPSG:32643`), IDW, Thin-Plate Spline (RBF), and Ordinary Kriging with cross-validation and GeoTIFF export.
- **AI Rainfall Prediction & Assistant**: Chronological ML forecasting (Random Forest, Gradient Boosting, Baseline) and a data-grounded Rainfall Assistant.
- **Research Reports**: Downloadable PDF research reports with embedded charts, maps, metrics, and limitations.

## Windows Installation & Running Instructions

1. **Install Python 3.10–3.12** (if not already installed) from [python.org](https://www.python.org/downloads/) and check **"Add Python to PATH"** during installation.
2. **Open PowerShell** and navigate to the project directory:
   ```powershell
   cd "c:\Users\rafia\OneDrive\Desktop\raiiin\Rainfall_Intelligence_Lahore"
   ```
3. **Create and activate a virtual environment**:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
4. **Install dependencies**:
   ```powershell
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. **Run the application**:
   ```powershell
   streamlit run app.py
   ```
6. Open the local URL shown in the terminal (typically `http://localhost:8501`) in your browser.
