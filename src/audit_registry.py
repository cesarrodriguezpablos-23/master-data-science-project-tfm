"""Independent audit of the academic MLflow registry."""

import json
import sqlite3
from pathlib import Path

import mlflow
import mlflow.sklearn
import numpy as np

from mlflow.tracking import MlflowClient

from src.model_registry import (
    ROOT,
    MODEL_NAME,
    ACADEMIC_ALIAS,
    EXPECTED_SHA256,
    synthetic_example,
    sha256_file,
    read_json,
    validate_model,
    validate_source_run,
)


def audit_registry(root=ROOT):

    root = Path(root).resolve()

    database = root / "mlflow.db"

    if not database.is_file():
        raise FileNotFoundError("MLflow database not found.")

    with sqlite3.connect(database) as connection:
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

    assert integrity == "ok"

    uri = f"sqlite:///{database.as_posix()}"

    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)

    client = MlflowClient()

    registered = client.get_registered_model(
        MODEL_NAME
    )

    versions = client.search_model_versions(
        f"name = '{MODEL_NAME}'"
    )

    assert len(versions) == 1

    version = client.get_model_version_by_alias(
        MODEL_NAME,
        ACADEMIC_ALIAS,
    )

    assert str(version.version) == "1"
    assert version.status == "READY"

    aliases = {
        key: str(value)
        for key, value in registered.aliases.items()
    }

    assert aliases == {ACADEMIC_ALIAS: "1"}

    expected_tags = {
        "model_sha256": EXPECTED_SHA256,
        "deployment_approved": "false",
        "production_promotion_allowed": "false",
        "scientific_gate_passed": "false",
        "human_review_required": "true",
        "purpose": "academic_research",
        "registration_type": "retrospective",
    }

    for key, expected in expected_tags.items():

        assert version.tags.get(key) == expected, (
            f"Unexpected registry tag: {key}"
        )

    experiment = client.get_experiment_by_name(
        "SmartRecruit_AI_TFM"
    )

    assert experiment is not None

    runs = client.search_runs(
        [experiment.experiment_id],
        max_results=1000,
    )

    assert len(runs) == 59

    assert all(
        run.info.status == "FINISHED"
        for run in runs
    )

    final = read_json(
        root / "reports/metrics/final_evaluation.json"
    )

    evidence = (
        root / "docs/evidencias/mlops/04_model_registry"
    )

    summary = read_json(
        evidence / "model_registry_summary.json"
    )

    reconstructed = read_json(
        evidence / "mlflow_reconstructed_summary.json"
    )

    source_run_id = version.tags["source_run_id"]

    assert source_run_id == reconstructed["final_run_id"]
    assert source_run_id == summary["source_run_id"]

    validate_source_run(
        client,
        source_run_id,
        final,
    )

    artifact = client.download_artifacts(
        source_run_id,
        "original_model/B_random_forest_tuned.joblib",
    )

    assert sha256_file(artifact) == EXPECTED_SHA256

    original, digest = validate_model(
        root / "models" / final["model_file"],
        final,
        EXPECTED_SHA256,
    )

    by_version = mlflow.sklearn.load_model(
        f"models:/{MODEL_NAME}/1"
    )

    by_alias = mlflow.sklearn.load_model(
        f"models:/{MODEL_NAME}@{ACADEMIC_ALIAS}"
    )

    example = synthetic_example()

    for recovered in [by_version, by_alias]:

        np.testing.assert_array_equal(
            original.predict(example),
            recovered.predict(example),
        )

        np.testing.assert_allclose(
            original.predict_proba(example),
            recovered.predict_proba(example),
            rtol=0,
            atol=1e-12,
        )

    assert summary["synthetic_prediction_parity"] is True
    assert summary["deployment_approved"] is False
    assert summary["deployment_decision"] == "NO-GO"

    result = {
        "audit_status": "PASS",
        "mlflow_version": mlflow.__version__,
        "registered_model": MODEL_NAME,
        "model_version": str(version.version),
        "registry_status": version.status,
        "aliases": aliases,
        "registered_versions": len(versions),
        "historical_runs": len(runs),
        "sqlite_integrity": integrity,
        "source_run_id": source_run_id,
        "model_sha256": digest,
        "original_artifact_integrity": True,
        "recovery_by_version": True,
        "recovery_by_alias": True,
        "synthetic_prediction_parity": True,
        "synthetic_probability_parity": True,
        "synthetic_samples": len(example),
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "production_promotion_allowed": False,
        "human_review_required": True,
    }

    (evidence / "registry_audit.json").write_text(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    return result


if __name__ == "__main__":

    result = audit_registry()

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False,
        )
    )

    print("MODEL REGISTRY AUDIT: PASS")
