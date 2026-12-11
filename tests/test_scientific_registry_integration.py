"""Integration against the preserved academic registry."""

import hashlib
import sqlite3
from pathlib import Path

import pytest

from mlflow.tracking import MlflowClient

from src import promotion_policy as policy


ROOT = Path(__file__).resolve().parents[1]

DATABASE = (
    ROOT / "mlartifacts/registry_maturity"
    / "ceda629085d64cbd8a89209b386b7f28"
    / "registry.db"
)


def digest(path):

    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_preserved_scientific_registry(monkeypatch, tmp_path):

    required = [
        ROOT / "mlflow.db",
        DATABASE,
        ROOT / "models/B_dummy.joblib",
        ROOT / "models/B_random_forest_tuned.joblib",
        ROOT / "reports/metrics/final_evaluation.json",
        ROOT / "reports/metrics/model_analysis.json",
        ROOT / "reports/metrics/initial_model_results.json",
    ]

    if not all(path.is_file() for path in required):
        pytest.skip("Local academic registry artifacts unavailable")

    protected = [
        *required[:4],
        *sorted((ROOT / "reports/metrics").glob("*.json")),
    ]

    before = {
        path: digest(path)
        for path in protected
    }

    monkeypatch.chdir(tmp_path)

    fallback = tmp_path / "fallback.db"
    fallback_uri = "sqlite:///" + fallback.as_posix()

    monkeypatch.setenv("MLFLOW_TRACKING_URI", fallback_uri)
    monkeypatch.setenv("MLFLOW_REGISTRY_URI", fallback_uri)

    uri = "sqlite:///" + DATABASE.as_posix()

    client = MlflowClient(
        tracking_uri=uri,
        registry_uri=uri,
    )

    aliases_before = policy.alias_snapshot(client)

    try:

        assessment = policy.assess_promotion(
            ROOT,
            DATABASE,
        )

        assert isinstance(assessment, dict)

        assert assessment["registration_metrics_verified"] == 16
        assert assessment["historical_baseline_metrics_verified"] == 32

        assert assessment["baseline"]["name"] == policy.BASELINE_NAME
        assert assessment["challenger"]["name"] == policy.CHALLENGER_NAME

        assert assessment["baseline"]["version"] == "1"
        assert assessment["challenger"]["version"] == "1"

        assert assessment["baseline"]["model_sha256"] == digest(
            ROOT / "models/B_dummy.joblib"
        )

        assert assessment["challenger"]["model_sha256"] == digest(
            ROOT / "models/B_random_forest_tuned.joblib"
        )

        for filename in (
            "final_evaluation",
            "model_analysis",
            "initial_model_results",
        ):

            assert assessment["source_reports"][
                f"{filename}_sha256"
            ] == digest(
                ROOT / f"reports/metrics/{filename}.json"
            )

        comparison = assessment["comparison"]

        assert comparison["scientific_checks_passed"] == 2
        assert comparison["scientific_checks_total"] == 4
        assert comparison["scientific_gate_passed"] is False

        assert set(comparison["failed_checks"]) == {
            "statistically_positive_improvement",
            "brier_not_worse_than_baseline",
        }

        assert comparison[
            "academic_reference_recommendation"
        ] == policy.BASELINE_NAME

        assert comparison["registry_mutated"] is False

        assert assessment["aliases_before"] == aliases_before
        assert assessment["aliases_after"] == aliases_before
        assert assessment["aliases_unchanged"] is True

        assert assessment["original_registry_unchanged"] is True
        assert assessment["academic_promotion_decision"] == "REJECTED"
        assert assessment["promotion_executed"] is False

        assert assessment["automatic_promotion_allowed"] is False
        assert assessment["production_promotion_allowed"] is False
        assert assessment["deployment_approved"] is False
        assert assessment["deployment_decision"] == "NO-GO"
        assert assessment["human_review_required"] is True
        assert assessment["automated_hiring_allowed"] is False

        assert policy.alias_snapshot(client) == aliases_before

        baseline = client.get_model_version_by_alias(
            policy.BASELINE_NAME,
            policy.BASELINE_ALIAS,
        )

        challenger = client.get_model_version_by_alias(
            policy.CHALLENGER_NAME,
            policy.ACADEMIC_ALIAS,
        )

        for version in (baseline, challenger):

            assert version.status == "READY"

            assert version.tags["deployment_approved"] == "false"

            assert version.tags[
                "production_promotion_allowed"
            ] == "false"

        for database in (ROOT / "mlflow.db", DATABASE):

            connection = sqlite3.connect(
                database.as_uri() + "?mode=ro",
                uri=True,
            )

            try:

                assert connection.execute(
                    "PRAGMA integrity_check"
                ).fetchone()[0] == "ok"

                assert connection.execute(
                    "PRAGMA foreign_key_check"
                ).fetchall() == []

            finally:

                connection.close()

        print("Scientific promotion assessment:", assessment)

    finally:

        for path, expected in before.items():

            assert digest(path) == expected, str(path)
