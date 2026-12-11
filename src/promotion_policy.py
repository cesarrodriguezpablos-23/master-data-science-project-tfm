"""Controlled academic registry promotion assessment."""

import hashlib
import math
from pathlib import Path

from mlflow.tracking import MlflowClient

from src.baseline_registry import (
    BASELINE_ALIAS,
    EXPECTED_SHA256 as BASELINE_SHA256,
    MODEL_NAME as BASELINE_NAME,
    METRIC_NAMES,
    validate_source_runs,
)

from src.model_registry import (
    ACADEMIC_ALIAS,
    EXPECTED_SHA256 as CHALLENGER_SHA256,
    MODEL_NAME as CHALLENGER_NAME,
    read_json,
    validate_source_run,
)

from src.champion_challenger import compare_models


POLICY_VERSION = "1.0.0"


def sha256_file(path):

    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest()


def validate_registry_location(root, database):

    root = Path(root).resolve()

    database = Path(database).resolve()

    allowed = (
        root / "mlartifacts/registry_maturity"
    ).resolve()

    if not database.is_relative_to(allowed):
        raise ValueError("Registry must be isolated.")

    if database.name != "registry.db":
        raise ValueError("Unexpected registry filename.")

    original = root / "mlflow.db"

    if database == original.resolve():
        raise ValueError("Original registry is protected.")

    if not database.is_file():
        raise FileNotFoundError("Registry database missing.")

    if original.is_file() and database.samefile(original):
        raise ValueError("Registry points to original database.")

    return database


def validate_registered_version(
    client,
    model_name,
    alias,
    expected_sha256,
):

    version = client.get_model_version_by_alias(
        model_name,
        alias,
    )

    if version.name != model_name:
        raise ValueError("Unexpected registered model.")

    if version.status != "READY":
        raise ValueError("Model version is not ready.")

    expected_tags = {
        "purpose": "academic_research",
        "deployment_status": "not_approved",
        "deployment_approved": "false",
        "production_promotion_allowed": "false",
        "human_review_required": "true",
        "model_sha256": expected_sha256,
        "registration_type": "retrospective",
    }

    for key, value in expected_tags.items():

        if version.tags.get(key) != value:
            raise ValueError(
                f"Invalid governance tag: {key}"
            )

    return version


def alias_snapshot(client):

    result = {}

    for name in (BASELINE_NAME, CHALLENGER_NAME):

        model = client.get_registered_model(name)

        result[name] = {
            key: str(value)
            for key, value in model.aliases.items()
        }

    return result


def verify_registration_metrics(
    client,
    version,
    expected,
):

    run = client.get_run(version.run_id)

    if run.info.status != "FINISHED":
        raise ValueError("Registration run is not finished.")

    for metric in METRIC_NAMES:

        actual = run.data.metrics[f"test_{metric}"]

        reference = float(expected[metric])

        if not math.isfinite(actual):
            raise ValueError("Invalid registration metric.")

        if not math.isclose(
            actual,
            reference,
            rel_tol=1e-10,
            abs_tol=1e-12,
        ):
            raise ValueError(
                f"Registration metric mismatch: {metric}"
            )


def assess_promotion(root, database):

    root = Path(root).resolve()

    database = validate_registry_location(
        root,
        database,
    )

    original = root / "mlflow.db"

    original_digest = sha256_file(original)

    final_path = (
        root / "reports/metrics/final_evaluation.json"
    )

    analysis_path = (
        root / "reports/metrics/model_analysis.json"
    )

    initial_path = (
        root / "reports/metrics/initial_model_results.json"
    )

    final = read_json(final_path)
    analysis = read_json(analysis_path)
    initial = read_json(initial_path)

    uri = "sqlite:///" + database.as_posix()

    client = MlflowClient(
        tracking_uri=uri,
        registry_uri=uri,
    )

    aliases_before = alias_snapshot(client)

    baseline = validate_registered_version(
        client,
        BASELINE_NAME,
        BASELINE_ALIAS,
        BASELINE_SHA256,
    )

    challenger = validate_registered_version(
        client,
        CHALLENGER_NAME,
        ACADEMIC_ALIAS,
        CHALLENGER_SHA256,
    )

    if baseline.tags.get("model_role") != "baseline":
        raise ValueError("Unexpected baseline role.")

    training_run_id = baseline.tags[
        "training_source_run_id"
    ]

    evaluation_run_id = baseline.tags[
        "evaluation_source_run_id"
    ]

    if challenger.run_id != evaluation_run_id:
        raise ValueError("Evaluation source mismatch.")

    validate_source_runs(
        client,
        training_run_id,
        evaluation_run_id,
        initial,
        final,
    )

    validate_source_run(
        client,
        evaluation_run_id,
        final,
    )

    verify_registration_metrics(
        client,
        baseline,
        final["baseline_test"],
    )

    verify_registration_metrics(
        client,
        challenger,
        final["test"],
    )

    if sha256_file(
        root / "models/B_dummy.joblib"
    ) != BASELINE_SHA256:
        raise ValueError("Baseline artifact mismatch.")

    if sha256_file(
        root / "models/B_random_forest_tuned.joblib"
    ) != CHALLENGER_SHA256:
        raise ValueError("Challenger artifact mismatch.")

    comparison = compare_models(final, analysis)

    aliases_after = alias_snapshot(client)

    if aliases_before != aliases_after:
        raise RuntimeError("Unexpected alias mutation.")

    if sha256_file(original) != original_digest:
        raise RuntimeError("Original registry changed.")

    return {
        "policy_version": POLICY_VERSION,
        "purpose": "academic_research",
        "baseline": {
            "name": BASELINE_NAME,
            "version": str(baseline.version),
            "alias": BASELINE_ALIAS,
            "run_id": baseline.run_id,
            "model_sha256": BASELINE_SHA256,
        },
        "challenger": {
            "name": CHALLENGER_NAME,
            "version": str(challenger.version),
            "alias": ACADEMIC_ALIAS,
            "run_id": challenger.run_id,
            "model_sha256": CHALLENGER_SHA256,
        },
        "source_reports": {
            "final_evaluation_sha256": sha256_file(
                final_path
            ),
            "model_analysis_sha256": sha256_file(
                analysis_path
            ),
            "initial_model_results_sha256": sha256_file(
                initial_path
            ),
        },
        "historical_training_run_id": training_run_id,
        "historical_evaluation_run_id": evaluation_run_id,
        "registration_metrics_verified": 16,
        "historical_baseline_metrics_verified": 32,
        "comparison": comparison,
        "aliases_before": aliases_before,
        "aliases_after": aliases_after,
        "aliases_unchanged": True,
        "original_registry_unchanged": True,
        "academic_promotion_decision": comparison[
            "academic_promotion_decision"
        ],
        "promotion_executed": False,
        "automatic_promotion_allowed": False,
        "production_promotion_allowed": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "human_review_required": True,
        "automated_hiring_allowed": False,
    }
