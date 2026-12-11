"""Isolated training smoke tests using synthetic data."""

import os
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]

TRAINING_CODE = """
from pathlib import Path
import json
import sys

import joblib
import numpy as np
import pandas as pd

from src.model_pipeline import build_pipeline
from src.train_models import evaluate_model
from src.split_data import FEATURE_COLUMNS, TARGET


workspace = Path.cwd()

model_name = sys.argv[1]

rng = np.random.default_rng(42)

rows = 240

data = pd.DataFrame({
    "required_skills_count": rng.integers(1, 12, rows),
    "required_hard_skills_count": rng.integers(1, 15, rows),
    "required_programming_count": rng.integers(0, 8, rows),
    "required_tools_count": rng.integers(0, 10, rows),
    "required_experience_years": rng.integers(0, 12, rows),
    "contract_type": rng.choice(
        ["permanent", "freelance"], rows
    ),
    "expertise_count": rng.integers(0, 6, rows),
    "job_age_days": rng.integers(1, 180, rows),
})

signal = (
    data["required_skills_count"]
    + data["expertise_count"]
    - data["required_experience_years"]
    + rng.normal(0, 2, rows)
)

data[TARGET] = (
    signal > np.median(signal)
).astype(int)

assert set(FEATURE_COLUMNS) == (
    set(data.columns) - {TARGET}
)

assert len(FEATURE_COLUMNS) == 8

# Exercise missing-value handling.
data.loc[::17, "required_skills_count"] = np.nan

# Independent synthetic training and validation rows.
train = data.iloc[:180].copy()

validation = data.iloc[180:].copy()

assert len(train) == 180
assert len(validation) == 60

assert not set(train.index).intersection(
    validation.index
)

assert set(train[TARGET].unique()) == {0, 1}
assert set(validation[TARGET].unique()) == {0, 1}

# Exercise unseen-category handling.
validation.loc[
    validation.index[0], "contract_type"
] = "synthetic_unseen_contract"

pipeline = build_pipeline(model_name)

assert "preprocessor" in pipeline.named_steps
assert "model" in pipeline.named_steps

# Limit CPU parallelism for predictable CI execution.
if "model__n_jobs" in pipeline.get_params():
    pipeline.set_params(model__n_jobs=1)

pipeline.fit(
    train[FEATURE_COLUMNS],
    train[TARGET],
)

assert list(pipeline.classes_) == [0, 1]

train_metrics = evaluate_model(pipeline, train)

validation_metrics = evaluate_model(
    pipeline, validation
)

bounded_metrics = (
    "accuracy",
    "balanced_accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc",
    "average_precision",
    "brier_score",
)

for metrics, expected_rows in (
    (train_metrics, 180),
    (validation_metrics, 60),
):

    assert metrics["rows"] == expected_rows

    for metric in bounded_metrics:
        value = metrics[metric]

        assert np.isfinite(value)

        # Allow negligible floating-point rounding errors.
        tolerance = 1e-12

        assert -tolerance <= value <= 1 + tolerance, (
            f"Metric {metric} outside valid bounds: {value}"
        )

    assert np.isfinite(metrics["log_loss"])
    assert metrics["log_loss"] >= 0

    assert sum(
        metrics["confusion_matrix"].values()
    ) == expected_rows

X_validation = validation[FEATURE_COLUMNS]

probabilities = pipeline.predict_proba(
    X_validation
)

predictions = pipeline.predict(X_validation)

assert probabilities.shape == (60, 2)
assert predictions.shape == (60,)

assert np.isfinite(probabilities).all()

assert (
    (probabilities >= 0)
    & (probabilities <= 1)
).all()

np.testing.assert_allclose(
    probabilities.sum(axis=1),
    np.ones(60),
    rtol=0,
    atol=1e-6,
)

assert set(predictions).issubset({0, 1})

model_path = workspace / "synthetic_model.joblib"

joblib.dump(pipeline, model_path)

assert model_path.is_file()
assert model_path.stat().st_size > 0

restored = joblib.load(model_path)

np.testing.assert_allclose(
    restored.predict_proba(X_validation),
    probabilities,
    rtol=0,
    atol=1e-12,
)

np.testing.assert_array_equal(
    restored.predict(X_validation),
    predictions,
)

# Refit independently to verify reproducibility.
repeated = build_pipeline(model_name)

if "model__n_jobs" in repeated.get_params():
    repeated.set_params(model__n_jobs=1)

repeated.fit(
    train[FEATURE_COLUMNS],
    train[TARGET],
)

np.testing.assert_allclose(
    repeated.predict_proba(X_validation),
    probabilities,
    rtol=0,
    atol=1e-8,
)

report = {
    "model": model_name,
    "synthetic_data": True,
    "random_state": 42,
    "training_rows": len(train),
    "validation_rows": len(validation),
    "features": len(FEATURE_COLUMNS),
    "missing_values_tested": True,
    "unseen_category_tested": True,
    "serialization_parity": True,
    "reproducibility": True,
    "train_metrics": train_metrics,
    "validation_metrics": validation_metrics,
    "production_approved": False,
}

report_path = workspace / "smoke_report.json"

report_path.write_text(
    json.dumps(
        report,
        indent=2,
        allow_nan=False,
    ),
    encoding="utf-8",
)

assert report_path.is_file()

# Isolated MLflow tracking for synthetic training.
import mlflow
from mlflow.tracking import MlflowClient

database = workspace / "smoke_tracking.db"

tracking_uri = "sqlite:///" + database.as_posix()

assert not database.exists()

assert mlflow.active_run() is None

mlflow.set_tracking_uri(tracking_uri)
mlflow.set_registry_uri(tracking_uri)

client = MlflowClient(
    tracking_uri=tracking_uri,
    registry_uri=tracking_uri,
)

experiment_name = "SmartRecruit_Synthetic_Training"

experiment_id = client.create_experiment(
    experiment_name,
    artifact_location=(
        workspace / "mlflow_artifacts"
    ).as_uri(),
)

expected_params = {
    "model": model_name,
    "random_state": "42",
    "training_rows": "180",
    "validation_rows": "60",
    "features": "8",
}

expected_metrics = {}

for split_name, metrics in (
    ("train", train_metrics),
    ("validation", validation_metrics),
):

    for metric in (*bounded_metrics, "log_loss"):

        expected_metrics[
            f"{split_name}_{metric}"
        ] = float(metrics[metric])

with mlflow.start_run(
    experiment_id=experiment_id,
    run_name=f"synthetic_{model_name}",
) as run:

    run_id = run.info.run_id

    mlflow.log_params(expected_params)

    mlflow.log_metrics(expected_metrics)

    mlflow.set_tags({
        "synthetic_data": "true",
        "production_approved": "false",
        "purpose": "training_smoke_test",
        "governance": "NO-GO",
    })

    mlflow.log_artifact(
        str(model_path),
        artifact_path="model",
    )

    mlflow.log_artifact(
        str(report_path),
        artifact_path="reports",
    )

assert mlflow.active_run() is None

assert database.is_file()

record = client.get_run(run_id)

assert record.info.status == "FINISHED"

assert record.info.experiment_id == experiment_id

assert record.data.params == expected_params

assert set(record.data.metrics) == set(
    expected_metrics
)

for name, value in expected_metrics.items():

    np.testing.assert_allclose(
        record.data.metrics[name],
        value,
        rtol=0,
        atol=1e-12,
    )

assert record.data.tags["synthetic_data"] == "true"

assert record.data.tags["production_approved"] == "false"

assert record.data.tags["governance"] == "NO-GO"

model_artifacts = client.list_artifacts(
    run_id, "model"
)

assert any(
    item.path == "model/synthetic_model.joblib"
    for item in model_artifacts
)

download_directory = workspace / "downloaded"

download_directory.mkdir()

downloaded_model = client.download_artifacts(
    run_id,
    "model/synthetic_model.joblib",
    str(download_directory),
)

downloaded_report = client.download_artifacts(
    run_id,
    "reports/smoke_report.json",
    str(download_directory),
)

assert Path(downloaded_model).read_bytes() == (
    model_path.read_bytes()
)

assert Path(downloaded_report).read_bytes() == (
    report_path.read_bytes()
)

mlflow_restored = joblib.load(downloaded_model)

np.testing.assert_allclose(
    mlflow_restored.predict_proba(X_validation),
    probabilities,
    rtol=0,
    atol=1e-12,
)

np.testing.assert_array_equal(
    mlflow_restored.predict(X_validation),
    predictions,
)

runs = client.search_runs([experiment_id])

assert len(runs) == 1

assert len(
    client.search_registered_models()
) == 0

report["mlflow"] = {
    "isolated_tracking": True,
    "run_status": record.info.status,
    "parameters_verified": len(expected_params),
    "metrics_verified": len(expected_metrics),
    "model_artifact_verified": True,
    "report_artifact_verified": True,
    "prediction_parity": True,
    "production_approved": False,
    "registered_model_versions": 0,
}

report_path.write_text(
    json.dumps(
        report,
        indent=2,
        allow_nan=False,
    ),
    encoding="utf-8",
)

print("MLFLOW ISOLATED TRACKING: PASS")
print("MLFLOW PARAMETERS:", len(expected_params))
print("MLFLOW METRICS:", len(expected_metrics))
print("MLFLOW RUN STATUS:", record.info.status)
print("MLFLOW ARTIFACT RECOVERY: PASS")
print("MLFLOW PREDICTION PARITY: PASS")
print("MLFLOW PRODUCTION PROMOTION: NO")


print("MODEL:", model_name)
print("TRAINING ROWS:", len(train))
print("VALIDATION ROWS:", len(validation))
print("FEATURES:", len(FEATURE_COLUMNS))
print("METRICS: PASS")
print("SERIALIZATION: PASS")
print("REPRODUCIBILITY: PASS")
print("TRAINING SMOKE TEST: PASS")
"""


@pytest.mark.parametrize(
    "model_name",
    [
        "dummy",
        "logistic_regression",
        "random_forest",
        "xgboost",
    ],
)
def test_synthetic_training_smoke(
    model_name, tmp_path
):
    """Train and restore a real pipeline in isolation."""

    workspace = tmp_path / "workspace"

    workspace.mkdir()

    env = os.environ.copy()

    env["SMARTRECRUIT_HOME"] = str(workspace)
    env["PYTHONPATH"] = str(ROOT)
    env["PYTHONSAFEPATH"] = "1"

    env["GEMINI_API_KEY"] = ""
    env["GOOGLE_API_KEY"] = ""

    env["MLFLOW_TRACKING_URI"] = (
        workspace / "mlruns"
    ).as_uri()

    env["OMP_NUM_THREADS"] = "1"
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["MKL_NUM_THREADS"] = "1"

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            TRAINING_CODE,
            model_name,
        ],
        cwd=workspace,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )

    assert result.returncode == 0, (
        result.stdout + "\\n" + result.stderr
    )

    assert "TRAINING SMOKE TEST: PASS" in result.stdout

    assert (
        workspace / "synthetic_model.joblib"
    ).is_file()

    assert (
        workspace / "smoke_report.json"
    ).is_file()

    print(result.stdout)
