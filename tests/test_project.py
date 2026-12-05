import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import pytest


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src"))

from split_data import (
    load_data,
    temporal_split,
    FEATURE_COLUMNS,
    TARGET,
)

from model_pipeline import (
    build_pipeline,
    RANDOM_STATE,
)

from train_models import calculate_metrics


METRICS = ROOT / "reports" / "metrics"


def read_report(filename):

    return json.loads(
        (METRICS / filename).read_text(
            encoding="utf-8"
        )
    )


@pytest.fixture(scope="session")
def gold():

    return load_data()


@pytest.fixture(scope="session")
def partitions(gold):

    return temporal_split(
        gold,
        "2024-07-01",
    )


def test_gold_exists():

    assert (
        ROOT
        / "data"
        / "gold"
        / "development_processes.parquet"
    ).is_file()


def test_gold_size(gold):

    assert len(gold) == 5150


def test_unique_application_id(gold):

    assert gold["application_id"].is_unique

    assert gold["application_id"].notna().all()


def test_binary_target(gold):

    assert set(gold[TARGET].unique()) == {0, 1}

    assert gold[TARGET].notna().all()


def test_target_distribution(gold):

    assert int(gold[TARGET].sum()) == 809

    assert int((gold[TARGET] == 0).sum()) == 4341


def test_feature_count():

    assert len(FEATURE_COLUMNS) == 8

    assert len(set(FEATURE_COLUMNS)) == 8


def test_no_forbidden_features():

    forbidden = {
        "application_id",
        "candidate_id",
        "job_id",
        "target",
        "last_stage_reached",
        "label_available_date",
        "end_of_process_date",
        "llm_sex",
        "llm_nationality",
        "llm_age_bucket",
    }

    assert not (
        set(FEATURE_COLUMNS) & forbidden
    )


def test_valid_event_order(gold):

    assert (
        gold["label_available_date"]
        >= gold["first_observed_date"]
    ).all()


@pytest.mark.parametrize(
    "cutoff",
    ["2024-01-01", "2024-07-01"],
)
def test_temporal_partitions(gold, cutoff):

    train, validation, test = temporal_split(
        gold,
        cutoff,
    )

    assert train["first_observed_date"].max() < (
        pd.Timestamp(cutoff)
    )

    assert validation["first_observed_date"].min() >= (
        pd.Timestamp(cutoff)
    )

    assert validation["first_observed_date"].max() < (
        pd.Timestamp("2025-01-01")
    )

    assert test["first_observed_date"].min() >= (
        pd.Timestamp("2025-01-01")
    )


def test_label_availability(partitions):

    train, validation, _ = partitions

    assert train["label_available_date"].max() < (
        pd.Timestamp("2024-07-01")
    )

    assert validation["label_available_date"].max() < (
        pd.Timestamp("2025-01-01")
    )


def test_no_partition_overlap(partitions):

    train, validation, test = partitions

    train_ids = set(train["application_id"])

    validation_ids = set(validation["application_id"])

    test_ids = set(test["application_id"])

    assert not train_ids & validation_ids

    assert not train_ids & test_ids

    assert not validation_ids & test_ids


def test_test_partition_size(partitions):

    _, _, test = partitions

    assert len(test) == 860

    assert int(test[TARGET].sum()) == 72


def test_unseen_jobs(partitions):

    train, validation, test = partitions

    known_jobs = (
        set(train["job_id"])
        | set(validation["job_id"])
    )

    unseen = test.loc[
        ~test["job_id"].isin(known_jobs)
    ]

    assert len(unseen) == 642

    assert unseen["job_id"].nunique() == 47

    assert not (
        set(unseen["job_id"]) & known_jobs
    )


@pytest.mark.parametrize(
    "model_name",
    [
        "dummy",
        "logistic_regression",
        "random_forest",
        "xgboost",
    ],
)
def test_model_pipeline(model_name, partitions):

    train, validation, _ = partitions

    pipeline = build_pipeline(model_name)

    pipeline.fit(
        train[FEATURE_COLUMNS],
        train[TARGET],
    )

    probabilities = pipeline.predict_proba(
        validation[FEATURE_COLUMNS]
    )

    assert probabilities.shape == (
        len(validation), 2
    )

    assert np.isfinite(probabilities).all()

    assert (probabilities >= 0).all()

    assert (probabilities <= 1).all()

    assert np.allclose(
        probabilities.sum(axis=1),
        1.0,
    )


def test_unknown_category(partitions):

    train, validation, _ = partitions

    pipeline = build_pipeline(
        "logistic_regression"
    )

    pipeline.fit(
        train[FEATURE_COLUMNS],
        train[TARGET],
    )

    sample = validation[FEATURE_COLUMNS].head(1).copy()

    sample["contract_type"] = "unknown_contract"

    probabilities = pipeline.predict_proba(sample)

    assert np.isfinite(probabilities).all()


def test_missing_numeric_values(partitions):

    train, validation, _ = partitions

    pipeline = build_pipeline(
        "logistic_regression"
    )

    pipeline.fit(
        train[FEATURE_COLUMNS],
        train[TARGET],
    )

    sample = validation[FEATURE_COLUMNS].head(1).copy()

    sample["required_tools_count"] = np.nan

    probabilities = pipeline.predict_proba(sample)

    assert np.isfinite(probabilities).all()


def test_metric_calculation():

    y = np.array([0, 0, 1, 1])

    probabilities = np.array(
        [0.1, 0.2, 0.8, 0.9]
    )

    metrics = calculate_metrics(
        y,
        probabilities,
    )

    assert metrics["accuracy"] == 1.0

    assert metrics["roc_auc"] == 1.0

    assert metrics["average_precision"] == 1.0

    assert metrics["f1"] == 1.0


def test_random_state():

    assert RANDOM_STATE == 42


def test_initial_experiments():

    report = read_report(
        "initial_model_results.json"
    )

    assert report["total_experiments"] == 8

    assert len(report["results"]) == 8

    assert report["test_evaluated"] is False


def test_hyperparameter_trials():

    report = read_report(
        "tuning_results.json"
    )

    assert report["total_trials"] == 50

    assert len(report["all_trials"]) == 50

    assert report["test_evaluated"] is False


def test_selected_model():

    tuning = read_report(
        "tuning_results.json"
    )

    final = read_report(
        "final_evaluation.json"
    )

    assert final["selected_model"] == (
        tuning["ranking"][0]["model"]
    )

    assert final["test_evaluated"] is True


def test_final_confusion_matrix():

    report = read_report(
        "final_evaluation.json"
    )

    matrix = report["test"]["confusion_matrix"]

    assert sum(matrix.values()) == 860

    assert matrix["tp"] + matrix["fn"] == 72

    assert matrix["tn"] + matrix["fp"] == 788


def test_saved_model(partitions):

    report = read_report(
        "final_evaluation.json"
    )

    pipeline = joblib.load(
        ROOT / "models" / report["model_file"]
    )

    _, _, test = partitions

    probabilities = pipeline.predict_proba(
        test[FEATURE_COLUMNS]
    )[:, 1]

    metrics = calculate_metrics(
        test[TARGET],
        probabilities,
    )

    assert np.isclose(
        metrics["average_precision"],
        report["test"]["average_precision"],
    )

    assert np.isclose(
        metrics["roc_auc"],
        report["test"]["roc_auc"],
    )


def test_bootstrap_report():

    report = read_report(
        "model_analysis.json"
    )

    bootstrap = report["bootstrap"]

    assert bootstrap["valid_iterations"] == 1000

    assert bootstrap["unique_jobs"] == 67

    for metric in [
        "average_precision",
        "roc_auc",
        "ap_improvement_vs_baseline",
    ]:

        interval = bootstrap[metric]

        assert (
            interval["lower_95"]
            <= interval["upper_95"]
        )


def test_mlflow_registration():

    report = read_report(
        "mlflow_summary.json"
    )

    assert report["total_runs"] == 59

    assert report["finished_runs"] == 59

    assert report["deployment_approved"] is False

    assert report["raw_data_logged"] is False

    assert report["individual_predictions_logged"] is False


def test_generated_figures():

    figures = list(
        (ROOT / "reports" / "figures").glob("*.png")
    )

    assert len(figures) >= 15

    assert all(
        figure.stat().st_size > 0
        for figure in figures
    )
