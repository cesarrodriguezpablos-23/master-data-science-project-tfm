"""End-to-end integration test for the academic MLflow registry."""

import json

import joblib
import mlflow
import pytest

from mlflow.tracking import MlflowClient
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

import src.model_registry as registry
import src.audit_registry as audit


def write_json(path, content):

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        json.dumps(content, indent=4),
        encoding="utf-8",
    )


def test_academic_registry_end_to_end(
    tmp_path,
    monkeypatch,
):

    previous_tracking = mlflow.get_tracking_uri()
    previous_registry = mlflow.get_registry_uri()

    monkeypatch.chdir(tmp_path)

    database = tmp_path / "mlflow.db"

    uri = f"sqlite:///{database.as_posix()}"

    try:

        mlflow.set_tracking_uri(uri)
        mlflow.set_registry_uri(uri)

        client = MlflowClient()

        experiment_id = client.create_experiment(
            "SmartRecruit_AI_TFM",
            artifact_location=(
                tmp_path / "artifacts"
            ).as_uri(),
        )

        example = registry.synthetic_example()

        numeric = [
            name
            for name in registry.FEATURES
            if name != "contract_type"
        ]

        preprocessor = ColumnTransformer(
            [
                (
                    "numeric",
                    "passthrough",
                    numeric,
                ),
                (
                    "categorical",
                    OneHotEncoder(
                        handle_unknown="ignore"
                    ),
                    ["contract_type"],
                ),
            ]
        )

        model = Pipeline(
            [
                ("preprocessor", preprocessor),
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

        models = tmp_path / "models"

        models.mkdir()

        model_path = (
            models / "B_random_forest_tuned.joblib"
        )

        joblib.dump(model, model_path)

        digest = registry.sha256_file(model_path)

        monkeypatch.setattr(
            registry,
            "EXPECTED_SHA256",
            digest,
        )

        monkeypatch.setattr(
            audit,
            "EXPECTED_SHA256",
            digest,
        )

        final = {
            "model_file": model_path.name,
            "parameters": {
                "model__n_estimators": 5,
                "model__max_depth": 2,
            },
            "test": {
                "average_precision": 0.30,
                "roc_auc": 0.65,
                "f1": 0.40,
                "brier_score": 0.25,
            },
            "baseline_test": {
                "average_precision": 0.20,
                "brier_score": 0.15,
            },
        }

        analysis = {
            "bootstrap": {
                "ap_improvement_vs_baseline": {
                    "lower_95": -0.05,
                    "upper_95": 0.20,
                }
            }
        }

        metrics = tmp_path / "reports" / "metrics"

        evidence = (
            tmp_path / "docs" / "evidencias"
            / "mlops" / "04_model_registry"
        )

        write_json(
            metrics / "final_evaluation.json",
            final,
        )

        write_json(
            metrics / "model_analysis.json",
            analysis,
        )

        write_json(
            metrics / "mlflow_summary.json",
            {
                "final_run_id": "synthetic-original",
                "deployment_approved": False,
            },
        )

        for index in range(58):

            run = client.create_run(
                experiment_id,
                tags={
                    "registration": "retrospective",
                    "purpose": "synthetic_test",
                },
                run_name=f"synthetic_{index}",
            )

            client.set_terminated(
                run.info.run_id
            )

        with mlflow.start_run(
            experiment_id=experiment_id,
            run_name="synthetic_final",
        ) as run:

            source_run_id = run.info.run_id

            mlflow.set_tags(
                {
                    "stage": "final_evaluation",
                    "registration": "retrospective",
                    "deployment_status": "not_approved",
                }
            )

            mlflow.log_metrics(
                {
                    f"test_{key}": value
                    for key, value in final["test"].items()
                }
            )

        write_json(
            evidence / "mlflow_reconstructed_summary.json",
            {
                "final_run_id": source_run_id,
                "deployment_approved": False,
            },
        )

        result = registry.register_academic_model(
            tmp_path
        )

        assert result["version"] == "1"
        assert result["status"] == "READY"

        assert result["model_sha256"] == digest

        assert result["synthetic_prediction_parity"]
        assert result["deployment_approved"] is False
        assert result["deployment_decision"] == "NO-GO"

        assert (
            result["quality_gate"]["scientific_gate_passed"]
            is False
        )

        report = audit.audit_registry(tmp_path)

        assert report["audit_status"] == "PASS"
        assert report["historical_runs"] == 59
        assert report["registered_versions"] == 1
        assert report["recovery_by_version"]
        assert report["recovery_by_alias"]
        assert report["synthetic_probability_parity"]

        assert report["aliases"] == {
            registry.ACADEMIC_ALIAS: "1"
        }

        assert (
            evidence / "registry_audit.json"
        ).is_file()

        with pytest.raises(
            RuntimeError,
            match="Model versions already exist",
        ):
            registry.register_academic_model(
                tmp_path
            )

        versions = client.search_model_versions(
            f"name = '{registry.MODEL_NAME}'"
        )

        assert len(versions) == 1

        runs = client.search_runs(
            [experiment_id],
            max_results=1000,
        )

        assert len(runs) == 59

        assert all(
            run.info.status == "FINISHED"
            for run in runs
        )

    finally:

        mlflow.set_tracking_uri(
            previous_tracking
        )

        mlflow.set_registry_uri(
            previous_registry
        )
