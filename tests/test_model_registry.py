"""Automated tests for academic model registry validation."""

import hashlib
from types import SimpleNamespace
from unittest.mock import Mock

import joblib
import numpy as np
import pytest

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.model_registry import (
    FEATURES,
    read_json,
    sha256_file,
    synthetic_example,
    validate_model,
    validate_source_run,
    register_academic_model,
)

from src.audit_registry import audit_registry


@pytest.fixture
def model_artifact(tmp_path):

    example = synthetic_example()

    numeric = [
        name for name in FEATURES
        if name != "contract_type"
    ]

    preprocess = ColumnTransformer(
        [
            ("numeric", "passthrough", numeric),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                ["contract_type"],
            ),
        ]
    )

    model = Pipeline(
        [
            ("preprocess", preprocess),
            (
                "model",
                RandomForestClassifier(
                    n_estimators=5,
                    max_depth=2,
                    random_state=42,
                ),
            ),
        ]
    )

    model.fit(example, [0, 1])

    path = tmp_path / "synthetic_model.joblib"

    joblib.dump(model, path)

    report = {
        "parameters": {
            "model__n_estimators": 5,
            "model__max_depth": 2,
        }
    }

    return path, report, sha256_file(path)


@pytest.fixture
def source_run():

    metrics = {
        "average_precision": 0.30,
        "roc_auc": 0.75,
        "f1": 0.40,
        "brier_score": 0.10,
    }

    report = {"test": metrics}

    run = SimpleNamespace(
        info=SimpleNamespace(
            status="FINISHED"
        ),
        data=SimpleNamespace(
            tags={
                "stage": "final_evaluation",
                "registration": "retrospective",
                "deployment_status": "not_approved",
            },
            metrics={
                f"test_{key}": value
                for key, value in metrics.items()
            },
        ),
    )

    client = Mock()

    client.get_run.return_value = run

    return client, run, report


def test_sha256_file(tmp_path):

    path = tmp_path / "artifact.txt"

    path.write_bytes(b"smartrecruit")

    expected = hashlib.sha256(
        b"smartrecruit"
    ).hexdigest()

    assert sha256_file(path) == expected


def test_sha256_detects_modified_artifact(tmp_path):

    path = tmp_path / "artifact.txt"

    path.write_bytes(b"original")

    original = sha256_file(path)

    path.write_bytes(b"modified")

    assert sha256_file(path) != original


def test_read_json(tmp_path):

    path = tmp_path / "report.json"

    path.write_text(
        '{"deployment_approved": false}',
        encoding="utf-8-sig",
    )

    assert read_json(path) == {
        "deployment_approved": False
    }


def test_synthetic_example_schema():

    example = synthetic_example()

    assert example.shape == (2, 8)
    assert list(example.columns) == FEATURES
    assert not example.isna().any().any()

    assert example["contract_type"].tolist() == [
        "synthetic",
        "synthetic",
    ]


def test_valid_model_artifact(model_artifact):

    path, report, digest = model_artifact

    model, actual = validate_model(
        path, report, digest
    )

    assert actual == digest

    probabilities = model.predict_proba(
        synthetic_example()
    )

    assert probabilities.shape == (2, 2)

    np.testing.assert_allclose(
        probabilities.sum(axis=1),
        np.ones(2),
    )


def test_invalid_hash_rejected_before_loading(
    model_artifact,
    monkeypatch,
):

    path, report, _ = model_artifact

    loader = Mock()

    monkeypatch.setattr(joblib, "load", loader)

    with pytest.raises(ValueError, match="SHA256"):
        validate_model(path, report, "0" * 64)

    loader.assert_not_called()


def test_non_pipeline_rejected(tmp_path):

    path = tmp_path / "invalid.joblib"

    joblib.dump({"invalid": True}, path)

    with pytest.raises(TypeError, match="Pipeline"):
        validate_model(
            path,
            {"parameters": {}},
            sha256_file(path),
        )


def test_wrong_estimator_rejected(tmp_path):

    path = tmp_path / "invalid.joblib"

    model = Pipeline(
        [("model", "passthrough")]
    )

    joblib.dump(model, path)

    with pytest.raises(
        TypeError,
        match="RandomForestClassifier",
    ):
        validate_model(
            path,
            {"parameters": {}},
            sha256_file(path),
        )


def test_wrong_features_rejected(tmp_path):

    example = synthetic_example()[
        ["required_skills_count"]
    ].rename(
        columns={
            "required_skills_count": "unexpected_feature"
        }
    )

    model = Pipeline(
        [
            (
                "model",
                RandomForestClassifier(
                    n_estimators=5,
                    random_state=42,
                ),
            ),
        ]
    )

    model.fit(example, [0, 1])

    path = tmp_path / "wrong_features.joblib"

    joblib.dump(model, path)

    with pytest.raises(
        ValueError,
        match="Unexpected model features",
    ):
        validate_model(
            path,
            {"parameters": {}},
            sha256_file(path),
        )


def test_wrong_parameters_rejected(model_artifact):

    path, report, digest = model_artifact

    report["parameters"]["model__n_estimators"] = 99

    with pytest.raises(
        ValueError,
        match="parameter mismatch",
    ):
        validate_model(path, report, digest)


def test_valid_source_run(source_run):

    client, run, report = source_run

    assert validate_source_run(
        client,
        "synthetic-run",
        report,
    ) is run

    client.get_run.assert_called_once_with(
        "synthetic-run"
    )


def test_unfinished_source_run_rejected(source_run):

    client, run, report = source_run

    run.info.status = "RUNNING"

    with pytest.raises(
        ValueError,
        match="not finished",
    ):
        validate_source_run(
            client,
            "synthetic-run",
            report,
        )


@pytest.mark.parametrize(
    "tag",
    [
        "stage",
        "registration",
        "deployment_status",
    ],
)
def test_invalid_source_tags_rejected(source_run, tag):

    client, run, report = source_run

    run.data.tags[tag] = "unexpected"

    with pytest.raises(
        ValueError,
        match="Unexpected source run tag",
    ):
        validate_source_run(
            client,
            "synthetic-run",
            report,
        )


@pytest.mark.parametrize(
    "metric",
    [
        "average_precision",
        "roc_auc",
        "f1",
        "brier_score",
    ],
)
def test_source_metric_mismatch_rejected(
    source_run,
    metric,
):

    client, run, report = source_run

    run.data.metrics[f"test_{metric}"] = 0.99

    with pytest.raises(
        ValueError,
        match="Source run metric mismatch",
    ):
        validate_source_run(
            client,
            "synthetic-run",
            report,
        )


def test_registration_requires_database(tmp_path):

    with pytest.raises(
        FileNotFoundError,
        match="MLflow database",
    ):
        register_academic_model(tmp_path)


def test_audit_requires_database(tmp_path):

    with pytest.raises(
        FileNotFoundError,
        match="MLflow database",
    ):
        audit_registry(tmp_path)
