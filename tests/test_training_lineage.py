"""Regression tests for training dataset lineage."""

import hashlib

import mlflow
import pandas as pd
import pytest

from src.training_lineage import (
    sha256_file,
    build_data_manifest,
    load_versioned_data,
    log_training_lineage,
    record_training_run,
)


@pytest.fixture
def dataset(tmp_path):
    path = tmp_path / "synthetic.parquet"

    data = pd.DataFrame({
        "feature": [1, 2, 3, 4],
        "target": [0, 1, 0, 1],
    })

    data.to_parquet(path, index=False)

    return path, data


def test_sha256_matches_standard_library(dataset):
    path, _ = dataset

    assert sha256_file(path) == hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def test_manifest_metadata(dataset):
    path, data = dataset

    manifest = build_data_manifest(path, data)

    assert manifest["rows"] == 4
    assert manifest["columns"] == ["feature", "target"]
    assert manifest["dataset_name"] == path.name
    assert manifest["size_bytes"] == path.stat().st_size
    assert manifest["raw_records_included"] is False
    assert manifest["dataset_sha256"] == sha256_file(path)


def test_fingerprint_changes_after_modification(dataset):
    path, data = dataset

    original = sha256_file(path)

    data.loc[0, "feature"] = 999
    data.to_parquet(path, index=False)

    assert sha256_file(path) != original


def test_versioned_data_loading(dataset):
    path, data = dataset

    loaded, manifest = load_versioned_data(
        path,
        lambda: pd.read_parquet(path),
    )

    pd.testing.assert_frame_equal(loaded, data)

    assert manifest["dataset_sha256"] == sha256_file(path)


def test_modified_dataset_is_rejected(dataset):
    path, data = dataset

    def modified_loader():
        loaded = pd.read_parquet(path)

        data.loc[0, "feature"] = 999
        data.to_parquet(path, index=False)

        return loaded

    with pytest.raises(
        RuntimeError,
        match="Dataset changed during loading",
    ):
        load_versioned_data(path, modified_loader)


def test_missing_dataset_is_rejected(tmp_path):
    with pytest.raises(FileNotFoundError):
        sha256_file(tmp_path / "missing.parquet")


def test_implicit_mlflow_run_is_blocked(
    dataset, monkeypatch
):
    path, data = dataset

    monkeypatch.setattr(
        mlflow, "active_run", lambda: None
    )

    with pytest.raises(
        RuntimeError,
        match="An explicit MLflow run is required",
    ):
        log_training_lineage(
            build_data_manifest(path, data),
            {},
            {},
            path,
            {},
        )


def test_unexpected_tracking_destination_is_blocked(
    dataset, monkeypatch
):
    path, data = dataset

    monkeypatch.setattr(
        mlflow, "active_run", lambda: None
    )

    monkeypatch.setattr(
        mlflow,
        "get_tracking_uri",
        lambda: "sqlite:///mlflow.db",
    )

    with pytest.raises(
        RuntimeError,
        match="Unexpected MLflow tracking destination",
    ):
        record_training_run(
            "sqlite:///training_lineage.db",
            "1",
            "synthetic",
            build_data_manifest(path, data),
            {},
            {},
            path,
            {},
        )


def test_complete_mlflow_registration(
    dataset, tmp_path, monkeypatch
):
    import json
    import joblib

    from mlflow.tracking import MlflowClient
    from sklearn.dummy import DummyClassifier

    path, data = dataset

    database = tmp_path / "training_lineage.db"
    uri = "sqlite:///" + database.as_posix()

    monkeypatch.setenv("MLFLOW_TRACKING_URI", uri)

    previous_uri = mlflow.get_tracking_uri()

    try:
        mlflow.set_tracking_uri(uri)

        client = MlflowClient(
            tracking_uri=uri,
            registry_uri=uri,
        )

        experiment_id = client.create_experiment(
            "synthetic_lineage",
            artifact_location=(
                tmp_path / "artifacts"
            ).as_uri(),
        )

        model = DummyClassifier(
            strategy="prior"
        )

        model.fit(
            data[["feature"]],
            data["target"],
        )

        model_path = tmp_path / "model.joblib"

        joblib.dump(model, model_path)

        manifest = build_data_manifest(path, data)

        report = {
            "model": "dummy",
            "accuracy": 0.5,
        }

        run_id = record_training_run(
            uri,
            experiment_id,
            "synthetic_training",
            manifest,
            {"model": "dummy"},
            {"accuracy": 0.5},
            model_path,
            report,
        )

        run = client.get_run(run_id)

        assert run.info.status == "FINISHED"
        assert run.data.params["model"] == "dummy"
        assert run.data.metrics["accuracy"] == 0.5
        assert run.data.tags["governance"] == "NO-GO"
        assert run.data.tags["production_approved"] == "false"
        assert run.data.tags["raw_data_logged"] == "false"

        assert run.data.params["dataset_sha256"] == (
            manifest["dataset_sha256"]
        )

        destination = tmp_path / "downloaded"
        destination.mkdir()

        for artifact, expected in [
            ("lineage/dataset_manifest.json", manifest),
            ("reports/training_report.json", report),
        ]:
            downloaded = client.download_artifacts(
                run_id,
                artifact,
                str(destination),
            )

            with open(downloaded, encoding="utf-8") as stream:
                assert json.load(stream) == expected

        downloaded_model = client.download_artifacts(
            run_id,
            "model/model.joblib",
            str(destination),
        )

        assert sha256_file(downloaded_model) == (
            sha256_file(model_path)
        )

        assert not client.search_registered_models()
        assert mlflow.active_run() is None

    finally:
        mlflow.set_tracking_uri(previous_uri)


def test_existing_active_run_is_blocked(monkeypatch):

    monkeypatch.setattr(
        mlflow, "active_run", lambda: object()
    )

    with pytest.raises(
        RuntimeError,
        match="An unexpected MLflow run",
    ):
        record_training_run(
            "", "", "", {}, {}, {}, "", {}
        )


@pytest.mark.parametrize(
    "uri,exception,message",
    [
        (
            "https://example.invalid",
            ValueError,
            "isolated SQLite",
        ),
        (
            "sqlite:///mlflow.db",
            RuntimeError,
            "Historical MLflow database",
        ),
        (
            "sqlite:///missing/training_lineage.db",
            FileNotFoundError,
            None,
        ),
    ],
)
def test_invalid_tracking_destinations(
    uri, exception, message, monkeypatch, tmp_path
):
    monkeypatch.chdir(tmp_path)

    monkeypatch.setattr(
        mlflow, "active_run", lambda: None
    )

    monkeypatch.setattr(
        mlflow, "get_tracking_uri", lambda: uri
    )

    with pytest.raises(exception, match=message):
        record_training_run(
            uri, "", "", {}, {}, {}, "", {}
        )


def test_missing_model_artifact(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(
        mlflow, "active_run", lambda: object()
    )

    with pytest.raises(FileNotFoundError):
        log_training_lineage(
            {},
            {},
            {},
            tmp_path / "missing.joblib",
            {},
        )
