"""Real MLflow integration for synthetic model lifecycle."""

import sqlite3

import mlflow
import mlflow.sklearn
import numpy as np
import pytest

from mlflow.tracking import MlflowClient
from sklearn.dummy import DummyClassifier

from src import registry_lifecycle as lifecycle


def test_real_synthetic_promotion_and_rollback(
    tmp_path,
    monkeypatch,
):

    previous_tracking = mlflow.get_tracking_uri()
    previous_registry = mlflow.get_registry_uri()

    monkeypatch.chdir(tmp_path)

    root = tmp_path / "workspace"
    root.mkdir()

    original = root / "mlflow.db"

    with sqlite3.connect(original) as connection:
        connection.execute(
            "CREATE TABLE protection_marker (value TEXT)"
        )
        connection.execute(
            "INSERT INTO protection_marker VALUES ('protected')"
        )

    original_digest = lifecycle.sha256_file(original)

    directory = (
        root / "mlartifacts/registry_maturity/integration"
    )
    directory.mkdir(parents=True)

    database = directory / "registry.db"
    uri = "sqlite:///" + database.as_posix()

    monkeypatch.setenv("MLFLOW_TRACKING_URI", uri)
    monkeypatch.setenv("MLFLOW_REGISTRY_URI", uri)

    try:

        mlflow.set_tracking_uri(uri)
        mlflow.set_registry_uri(uri)

        client = MlflowClient(
            tracking_uri=uri,
            registry_uri=uri,
        )

        experiment = client.create_experiment(
            "SyntheticLifecycleIntegration",
            artifact_location=(
                directory / "artifacts"
            ).as_uri(),
        )

        client.create_registered_model(
            lifecycle.MODEL_NAME
        )

        features = np.array([
            [0.0, 1.0],
            [1.0, 0.0],
        ])

        labels = np.array([0, 1])

        for constant in (0, 1):

            model = DummyClassifier(
                strategy="constant",
                constant=constant,
            )

            model.fit(features, labels)

            model_path = directory / f"model_{constant}"

            mlflow.sklearn.save_model(
                model,
                str(model_path),
                pip_requirements=[],
            )

            run = client.create_run(
                experiment,
                tags={
                    "purpose": "synthetic_lifecycle_test",
                    "synthetic_only": "true",
                },
            )

            client.set_terminated(run.info.run_id)

            version = client.create_model_version(
                name=lifecycle.MODEL_NAME,
                source=model_path.as_uri(),
                run_id=run.info.run_id,
                tags=dict(lifecycle.REQUIRED_TAGS),
            )

            assert str(version.version) == str(constant + 1)
            assert version.status == "READY"

        client.set_registered_model_alias(
            lifecycle.MODEL_NAME,
            lifecycle.LIFECYCLE_ALIAS,
            "1",
        )

        def predictions():

            version = client.get_model_version_by_alias(
                lifecycle.MODEL_NAME,
                lifecycle.LIFECYCLE_ALIAS,
            )

            model_uri = client.get_model_version_download_uri(
                lifecycle.MODEL_NAME,
                version.version,
            )

            model = mlflow.sklearn.load_model(model_uri)

            return model.predict(features).tolist()

        assert predictions() == [0, 0]

        with pytest.raises(
            PermissionError,
            match="Explicit manual approval",
        ):
            lifecycle.transition_version(
                root,
                database,
                1,
                2,
                "promote",
                "Unauthorized synthetic promotion",
            )

        assert predictions() == [0, 0]

        promotion = lifecycle.transition_version(
            root,
            database,
            1,
            2,
            "promote",
            "Authorized synthetic promotion",
            manual_approval=True,
        )

        assert promotion["resolved_version"] == "2"
        assert promotion["transition_verified"] is True
        assert promotion["deployment_decision"] == "NO-GO"
        assert predictions() == [1, 1]

        with pytest.raises(
            RuntimeError,
            match="Current alias differs",
        ):
            lifecycle.transition_version(
                root,
                database,
                1,
                2,
                "promote",
                "Stale synthetic promotion",
                manual_approval=True,
            )

        assert predictions() == [1, 1]

        rollback = lifecycle.transition_version(
            root,
            database,
            2,
            1,
            "rollback",
            "Restore previous synthetic version",
            manual_approval=True,
        )

        assert rollback["resolved_version"] == "1"
        assert rollback["transition_verified"] is True
        assert rollback["deployment_decision"] == "NO-GO"
        assert predictions() == [0, 0]

        assert promotion["event_id"] != rollback["event_id"]

        for event in (promotion, rollback):

            assert event["synthetic_only"] is True
            assert event["deployment_approved"] is False
            assert event["automatic_promotion_allowed"] is False
            assert event["production_promotion_allowed"] is False
            assert event["automated_hiring_allowed"] is False
            assert event["original_registry_unchanged"] is True

        registered = client.get_registered_model(
            lifecycle.MODEL_NAME
        )

        assert {
            key: str(value)
            for key, value in registered.aliases.items()
        } == {
            lifecycle.LIFECYCLE_ALIAS: "1"
        }

        versions = client.search_model_versions(
            f"name = '{lifecycle.MODEL_NAME}'"
        )

        assert len(versions) == 2

        runs = client.search_runs([experiment])

        assert len(runs) == 2

        assert all(
            run.info.status == "FINISHED"
            for run in runs
        )

        with sqlite3.connect(
            database.as_uri() + "?mode=ro",
            uri=True,
        ) as connection:

            assert connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0] == "ok"

            assert connection.execute(
                "PRAGMA foreign_key_check"
            ).fetchall() == []

        assert lifecycle.sha256_file(original) == original_digest

    finally:

        mlflow.set_tracking_uri(previous_tracking)
        mlflow.set_registry_uri(previous_registry)
