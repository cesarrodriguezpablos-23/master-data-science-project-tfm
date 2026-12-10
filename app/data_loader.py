"""Load aggregate research reports for SmartRecruit AI."""

import json
from pathlib import Path

import streamlit as st


from src.paths import resolve_workspace, resolve_assets


ROOT = resolve_workspace()
METRICS_DIR = ROOT / "reports" / "metrics"
FIGURES_DIR = ROOT / "reports" / "figures"
ASSETS_DIR = resolve_assets()

REQUIRED_REPORTS = (
    "eda_summary.json",
    "silver_quality.json",
    "gold_quality.json",
    "split_summary.json",
    "initial_model_results.json",
    "tuning_results.json",
    "final_evaluation.json",
    "model_analysis.json",
    "mlflow_summary.json",
)


@st.cache_data(show_spinner=False)
def load_report(filename: str) -> dict:
    """Load an approved aggregate JSON report."""
    if filename not in REQUIRED_REPORTS:
        raise ValueError(f"Unsupported report: {filename}")

    path = METRICS_DIR / filename

    if not path.is_file():
        raise FileNotFoundError(f"Missing report: {path}")

    with path.open(encoding="utf-8-sig") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"Invalid report format: {filename}")

    return data


def load_all_reports() -> dict:
    """Load every required aggregate report."""
    return {
        Path(filename).stem: load_report(filename)
        for filename in REQUIRED_REPORTS
    }


def figure_path(filename: str) -> Path:
    """Return a validated path to a published figure."""
    if Path(filename).name != filename:
        raise ValueError("Invalid figure filename")

    path = FIGURES_DIR / filename

    if path.suffix.lower() != ".png" or not path.is_file():
        raise FileNotFoundError(f"Missing figure: {filename}")

    return path
