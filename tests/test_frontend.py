"""Automated frontend tests for SmartRecruit AI."""

import sys
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.data_loader import (
    REQUIRED_REPORTS,
    load_report,
    load_all_reports,
    figure_path,
)


APP_PATH = ROOT / "app" / "dashboard.py"

PAGES = [
    "Vision general",
    "Analisis de datos",
    "Machine Learning",
    "Interpretabilidad",
    "IA responsable",
    "Asistente de seleccion",
    "Talent Pool",
]


@pytest.fixture(scope="module")
def reports():
    return load_all_reports()


def open_page(page):
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()

    assert not app.exception

    app.sidebar.radio[0].set_value(page).run()

    assert not app.exception

    return app


def test_dashboard_exists():
    assert APP_PATH.is_file()


def test_stylesheet_exists():
    assert (ROOT / "app/assets/styles.css").is_file()


def test_streamlit_configuration_exists():
    assert (ROOT / ".streamlit/config.toml").is_file()


def test_required_reports_count():
    assert len(REQUIRED_REPORTS) == 9


@pytest.mark.parametrize("filename", REQUIRED_REPORTS)
def test_report_loading(filename):
    report = load_report(filename)

    assert isinstance(report, dict)
    assert report


def test_all_reports_loaded(reports):
    assert len(reports) == 9


@pytest.mark.parametrize(
    "filename",
    [
        "candidates.csv",
        "history.csv",
        "jobs.csv",
        "../private.json",
        "unknown.json",
    ],
)
def test_unapproved_reports_rejected(filename):
    with pytest.raises(ValueError):
        load_report(filename)


def test_invalid_figure_path_rejected():
    with pytest.raises(ValueError):
        figure_path("../private.png")


def test_missing_figure_rejected():
    with pytest.raises(FileNotFoundError):
        figure_path("missing_figure.png")


def test_published_figures():
    figures = sorted(
        (ROOT / "reports/figures").glob("*.png")
    )

    assert len(figures) >= 15

    for figure in figures:
        assert figure_path(figure.name).is_file()
        assert figure.stat().st_size > 0


def test_navigation_options():
    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60,
    ).run()

    assert not app.exception
    assert list(app.sidebar.radio[0].options) == PAGES


@pytest.mark.parametrize("page", PAGES)
def test_page_rendering(page):
    app = open_page(page)

    assert not app.exception
    assert app.sidebar.radio[0].value == page


def test_overview_contains_metrics():
    app = open_page("Vision general")

    assert len(app.metric) >= 4


def test_data_analysis_tabs():
    app = open_page("Analisis de datos")

    assert len(app.tabs) >= 4


def test_machine_learning_tabs():
    app = open_page("Machine Learning")

    assert len(app.tabs) >= 4


def test_machine_learning_interaction():
    app = open_page("Machine Learning")

    assert len(app.selectbox) >= 1

    selector = app.selectbox[0]

    assert len(selector.options) >= 2

    selector.select(selector.options[1]).run()

    assert not app.exception


def test_interpretability_tabs():
    app = open_page("Interpretabilidad")

    assert len(app.tabs) >= 4


def test_responsible_ai_tabs():
    app = open_page("IA responsable")

    assert len(app.tabs) >= 4


def test_risk_filter_interaction():
    app = open_page("IA responsable")

    selectors = [
        element
        for element in app.selectbox
        if "riesgo" in element.label.lower()
    ]

    assert selectors

    selector = selectors[0]

    assert "Alto" in selector.options

    selector.select("Alto").run()

    assert not app.exception


def test_model_not_approved_for_deployment(reports):
    assert reports["mlflow_summary"]["deployment_approved"] is False


def test_no_raw_data_logged(reports):
    assert reports["mlflow_summary"]["raw_data_logged"] is False


def test_no_individual_predictions_logged(reports):
    assert reports["mlflow_summary"]["individual_predictions_logged"] is False


def test_final_evaluation_consistency(reports):
    final = reports["final_evaluation"]

    assert final["test"]["rows"] == 860
    assert final["unseen_jobs_test"]["rows"] == 642
    assert final["unseen_unique_jobs"] == 47


def test_statistical_uncertainty_disclosed(reports):
    interval = reports["model_analysis"]["bootstrap"][
        "ap_improvement_vs_baseline"
    ]

    assert interval["lower_95"] < 0
    assert interval["upper_95"] > 0


def test_mlflow_experiment_count(reports):
    assert reports["mlflow_summary"]["total_runs"] == 59
