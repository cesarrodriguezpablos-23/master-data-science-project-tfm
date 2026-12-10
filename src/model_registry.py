"""MLflow registry for the SmartRecruit academic reference model."""

import argparse
import hashlib
import json
import math
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd

from mlflow.models import infer_signature
from mlflow.tracking import MlflowClient
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline

from src.model_quality_gate import evaluate_quality_gate


from src.paths import resolve_workspace


ROOT = resolve_workspace()

MODEL_NAME = "SmartRecruit_AI_RandomForest"

ACADEMIC_ALIAS = "academic_reference"

EXPECTED_SHA256 = (
    "a34b785a29fbf41d091685d689a8b917f"
    "555400bd3969b53449d5a1ff3abdcd4"
)

FEATURES = [
    "required_skills_count",
    "required_hard_skills_count",
    "required_programming_count",
    "required_tools_count",
    "required_experience_years",
    "contract_type",
    "expertise_count",
    "job_age_days",
]


def read_json(path):
    return json.loads(
        Path(path).read_text(encoding="utf-8-sig")
    )


def sha256_file(path):
    return hashlib.sha256(
        Path(path).read_bytes()
    ).hexdigest()


def synthetic_example():
    """Create artificial inputs without personal data."""

    return pd.DataFrame(
        {
            "required_skills_count": [3.0, 5.0],
            "required_hard_skills_count": [4.0, 6.0],
            "required_programming_count": [2.0, 3.0],
            "required_tools_count": [2.0, 4.0],
            "required_experience_years": [2.0, 5.0],
            "contract_type": ["synthetic", "synthetic"],
            "expertise_count": [1.0, 2.0],
            "job_age_days": [15.0, 30.0],
        },
        columns=FEATURES,
    )


def validate_model(path, final_report, expected_sha256):

    digest = sha256_file(path)

    if digest != expected_sha256:
        raise ValueError("Model SHA256 mismatch.")

    # Only load trusted, locally generated artifacts.
    model = joblib.load(path)

    if not isinstance(model, Pipeline):
        raise TypeError("Expected a scikit-learn Pipeline.")

    if not isinstance(
        model.named_steps.get("model"),
        RandomForestClassifier,
    ):
        raise TypeError("Expected RandomForestClassifier.")

    if list(model.feature_names_in_) != FEATURES:
        raise ValueError("Unexpected model features.")

    parameters = model.get_params()

    for name, value in final_report["parameters"].items():

        if name not in parameters or parameters[name] != value:
            raise ValueError(
                f"Model parameter mismatch: {name}"
            )

    return model, digest


def validate_source_run(client, run_id, final_report):

    run = client.get_run(run_id)

    if run.info.status != "FINISHED":
        raise ValueError("Source run is not finished.")

    expected_tags = {
        "stage": "final_evaluation",
        "registration": "retrospective",
        "deployment_status": "not_approved",
    }

    for key, value in expected_tags.items():

        if run.data.tags.get(key) != value:
            raise ValueError(
                f"Unexpected source run tag: {key}"
            )

    for metric in [
        "average_precision",
        "roc_auc",
        "f1",
        "brier_score",
    ]:

        recorded = run.data.metrics[f"test_{metric}"]

        expected = final_report["test"][metric]

        if not math.isclose(
            recorded,
            expected,
            rel_tol=1e-10,
            abs_tol=1e-12,
        ):
            raise ValueError(
                f"Source run metric mismatch: {metric}"
            )

    return run


def register_academic_model(root=ROOT):

    root = Path(root).resolve()

    metrics = root / "reports" / "metrics"

    evidence = (
        root / "docs" / "evidencias" / "mlops"
        / "04_model_registry"
    )

    database = root / "mlflow.db"

    if not database.is_file():
        raise FileNotFoundError("MLflow database not found.")

    final = read_json(
        metrics / "final_evaluation.json"
    )

    analysis = read_json(
        metrics / "model_analysis.json"
    )

    original = read_json(
        metrics / "mlflow_summary.json"
    )

    reconstructed = read_json(
        evidence / "mlflow_reconstructed_summary.json"
    )

    if final["model_file"] != "B_random_forest_tuned.joblib":
        raise ValueError("Unexpected model artifact.")

    if original["deployment_approved"] is not False:
        raise ValueError("Unexpected original deployment status.")

    if reconstructed["deployment_approved"] is not False:
        raise ValueError("Unexpected reconstructed deployment status.")

    gate = evaluate_quality_gate(final, analysis)

    model_path = root / "models" / final["model_file"]

    model, digest = validate_model(
        model_path,
        final,
        EXPECTED_SHA256,
    )

    uri = f"sqlite:///{database.as_posix()}"

    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)

    client = MlflowClient()

    source_run_id = reconstructed["final_run_id"]

    validate_source_run(
        client,
        source_run_id,
        final,
    )

    existing = client.search_model_versions(
        f"name = '{MODEL_NAME}'"
    )

    if existing:
        raise RuntimeError(
            "Model versions already exist. "
            "Review registry before creating another version."
        )

    example = synthetic_example()

    predictions = model.predict(example)

    probabilities = model.predict_proba(example)

    if not np.isfinite(probabilities).all():
        raise ValueError("Invalid synthetic predictions.")

    signature = infer_signature(
        example,
        predictions,
    )

    tags = {
        "purpose": "academic_research",
        "deployment_status": "not_approved",
        "deployment_approved": "false",
        "production_promotion_allowed": "false",
        "human_review_required": "true",
        "model_sha256": digest,
        "policy_version": gate["policy_version"],
        "scientific_gate_passed": str(
            gate["scientific_gate_passed"]
        ).lower(),
        "source_run_id": source_run_id,
        "original_run_id": original["final_run_id"],
        "registration_type": "retrospective",
        "input_example_type": "synthetic",
    }

    with mlflow.start_run(run_id=source_run_id):

        mlflow.log_artifact(
            str(model_path),
            artifact_path="original_model",
        )

        mlflow.log_dict(
            gate,
            "governance/quality_gate.json",
        )

        info = mlflow.sklearn.log_model(
            sk_model=model,
            name="academic_random_forest",
            signature=signature,
            input_example=example,
            serialization_format="cloudpickle",
            metadata=tags,
        )

    version = mlflow.register_model(
        model_uri=info.model_uri,
        name=MODEL_NAME,
        tags=tags,
    )

    registered = client.get_model_version(
        MODEL_NAME,
        version.version,
    )

    if registered.status != "READY":
        raise RuntimeError("Registered model is not ready.")

    loaded = mlflow.sklearn.load_model(
        f"models:/{MODEL_NAME}/{version.version}"
    )

    np.testing.assert_array_equal(
        predictions,
        loaded.predict(example),
    )

    np.testing.assert_allclose(
        probabilities,
        loaded.predict_proba(example),
        rtol=0,
        atol=1e-12,
    )

    client.set_registered_model_alias(
        MODEL_NAME,
        ACADEMIC_ALIAS,
        version.version,
    )

    resolved = client.get_model_version_by_alias(
        MODEL_NAME,
        ACADEMIC_ALIAS,
    )

    if str(resolved.version) != str(version.version):
        raise RuntimeError("Academic alias mismatch.")

    result = {
        "registered_model": MODEL_NAME,
        "version": str(version.version),
        "status": registered.status,
        "alias": ACADEMIC_ALIAS,
        "model_sha256": digest,
        "original_run_id": original["final_run_id"],
        "source_run_id": source_run_id,
        "logged_model_id": info.model_id,
        "feature_count": len(FEATURES),
        "features": FEATURES,
        "synthetic_prediction_parity": True,
        "raw_data_logged": False,
        "individual_predictions_logged": False,
        "quality_gate": gate,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
    }

    evidence.mkdir(parents=True, exist_ok=True)

    (evidence / "model_registry_summary.json").write_text(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    return result


def main():

    parser = argparse.ArgumentParser(
        description="Register the academic reference model."
    )

    parser.add_argument(
        "--register",
        action="store_true",
        help="Explicitly authorize academic registration.",
    )

    args = parser.parse_args()

    if not args.register:
        parser.error("--register is required.")

    result = register_academic_model()

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False,
        )
    )

    print("ACADEMIC MODEL REGISTRY: OK")


if __name__ == "__main__":
    main()
