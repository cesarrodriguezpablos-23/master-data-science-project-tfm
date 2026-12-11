"""Academic baseline registration with scientific traceability."""

import hashlib
import math
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import numpy as np

from mlflow.models import infer_signature
from mlflow.tracking import MlflowClient
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline

from src.model_registry import (
    FEATURES,
    read_json,
    synthetic_example,
)


MODEL_NAME = "SmartRecruit_AI_DummyBaseline"

BASELINE_ALIAS = "academic_baseline"

EXPECTED_SHA256 = (
    "f6e47a823f25edb952e19f74a94a897db"
    "258738361f5da247e6873030acd886f"
)

METRIC_NAMES = (
    "average_precision",
    "roc_auc",
    "f1",
    "brier_score",
    "accuracy",
    "balanced_accuracy",
    "log_loss",
    "rows",
)


def validate_baseline_artifact(path):

    path = Path(path)

    digest = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    if digest != EXPECTED_SHA256:
        raise ValueError("Baseline SHA256 mismatch.")

    model = joblib.load(path)

    if not isinstance(model, Pipeline):
        raise TypeError("Expected sklearn Pipeline.")

    estimator = model.named_steps.get("model")

    if not isinstance(estimator, DummyClassifier):
        raise TypeError("Expected DummyClassifier.")

    if estimator.strategy != "prior":
        raise ValueError("Unexpected baseline strategy.")

    if list(model.feature_names_in_) != FEATURES:
        raise ValueError("Unexpected baseline features.")

    if list(estimator.classes_) != [0, 1]:
        raise ValueError("Unexpected baseline classes.")

    prior = np.asarray(
        estimator.class_prior_,
        dtype=float,
    )

    if (
        prior.shape != (2,)
        or not np.isfinite(prior).all()
        or np.any(prior < 0)
        or np.any(prior > 1)
        or not np.isclose(prior.sum(), 1.0)
    ):
        raise ValueError("Invalid baseline class prior.")

    return model, digest


def verify_metrics(recorded, expected, prefix):

    for name in METRIC_NAMES:

        actual = float(recorded[f"{prefix}_{name}"])
        reference = float(expected[name])

        if not math.isfinite(actual):
            raise ValueError("Non-finite source metric.")

        if not math.isclose(
            actual,
            reference,
            rel_tol=1e-10,
            abs_tol=1e-12,
        ):
            raise ValueError(
                f"Source metric mismatch: {prefix}_{name}"
            )


def validate_source_runs(
    client,
    training_run_id,
    evaluation_run_id,
    initial,
    final,
):

    if training_run_id == evaluation_run_id:
        raise ValueError("Source runs must be distinct.")

    training = client.get_run(training_run_id)
    evaluation = client.get_run(evaluation_run_id)

    if training.info.status != "FINISHED":
        raise ValueError("Training run is not finished.")

    if evaluation.info.status != "FINISHED":
        raise ValueError("Evaluation run is not finished.")

    training_params = {
        "experiment": "B",
        "model": "dummy",
        "feature_count": "8",
        "random_state": "42",
    }

    for key, value in training_params.items():

        if training.data.params.get(key) != value:
            raise ValueError(
                f"Unexpected training parameter: {key}"
            )

    training_tags = {
        "stage": "initial_training",
        "registration": "retrospective",
        "test_evaluated": "false",
    }

    evaluation_tags = {
        "stage": "final_evaluation",
        "registration": "retrospective",
        "deployment_status": "not_approved",
        "test_evaluated": "true",
    }

    for run, tags in (
        (training, training_tags),
        (evaluation, evaluation_tags),
    ):

        for key, value in tags.items():

            if run.data.tags.get(key) != value:
                raise ValueError(
                    f"Unexpected source tag: {key}"
                )

    if evaluation.data.params.get("experiment") != "B":
        raise ValueError("Unexpected evaluation experiment.")

    if evaluation.data.params.get("test_period") != "2025":
        raise ValueError("Unexpected test period.")

    matches = [
        item for item in initial["results"]
        if item["experiment"] == "B"
        and item["model"] == "dummy"
    ]

    if len(matches) != 1:
        raise ValueError("Ambiguous baseline report.")

    baseline = matches[0]

    verify_metrics(
        training.data.metrics,
        baseline["train"],
        "train",
    )

    verify_metrics(
        training.data.metrics,
        baseline["validation"],
        "validation",
    )

    verify_metrics(
        evaluation.data.metrics,
        final["baseline_test"],
        "baseline_test",
    )

    verify_metrics(
        evaluation.data.metrics,
        final["unseen_jobs_baseline"],
        "unseen_jobs_baseline",
    )

    return baseline


def register_baseline(
    root,
    tracking_uri,
    training_run_id,
    evaluation_run_id,
):

    root = Path(root).resolve()

    if not tracking_uri.startswith("sqlite:///"):
        raise ValueError("Expected local SQLite tracking URI.")

    database = Path(
        tracking_uri.removeprefix("sqlite:///")
    ).resolve()

    if database == (root / "mlflow.db").resolve():
        raise ValueError(
            "Original MLflow database is protected."
        )

    if not database.is_file():
        raise FileNotFoundError(
            "Isolated MLflow database not found."
        )

    if mlflow.active_run() is not None:
        raise RuntimeError("An MLflow run is already active.")

    model_path = root / "models/B_dummy.joblib"

    initial = read_json(
        root / "reports/metrics/initial_model_results.json"
    )

    final = read_json(
        root / "reports/metrics/final_evaluation.json"
    )

    model, digest = validate_baseline_artifact(
        model_path
    )

    client = MlflowClient(
        tracking_uri=tracking_uri,
        registry_uri=tracking_uri,
    )

    baseline = validate_source_runs(
        client,
        training_run_id,
        evaluation_run_id,
        initial,
        final,
    )

    np.testing.assert_allclose(
        model.named_steps["model"].class_prior_[1],
        baseline["train"]["positive_rate"],
        rtol=0,
        atol=1e-12,
    )

    existing = client.search_model_versions(
        f"name = '{MODEL_NAME}'"
    )

    if existing:
        raise RuntimeError(
            "Baseline versions already exist."
        )

    example = synthetic_example()

    predictions = model.predict(example)
    probabilities = model.predict_proba(example)

    if probabilities.shape != (len(example), 2):
        raise ValueError("Invalid probability shape.")

    if not np.isfinite(probabilities).all():
        raise ValueError("Invalid baseline probabilities.")

    np.testing.assert_allclose(
        probabilities.sum(axis=1),
        1.0,
    )

    tags = {
        "purpose": "academic_research",
        "model_role": "baseline",
        "deployment_status": "not_approved",
        "deployment_approved": "false",
        "production_promotion_allowed": "false",
        "human_review_required": "true",
        "model_sha256": digest,
        "training_source_run_id": training_run_id,
        "evaluation_source_run_id": evaluation_run_id,
        "registration_type": "retrospective",
        "input_example_type": "synthetic",
    }

    previous_tracking = mlflow.get_tracking_uri()
    previous_registry = mlflow.get_registry_uri()

    try:

        mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_registry_uri(tracking_uri)

        experiment = client.get_experiment_by_name(
            "SmartRecruit_AI_Registry_Maturity"
        )

        if experiment is None:

            experiment_id = client.create_experiment(
                "SmartRecruit_AI_Registry_Maturity",
                artifact_location=(
                    database.parent / "registry_artifacts"
                ).as_uri(),
            )

        else:

            experiment_id = experiment.experiment_id

        with mlflow.start_run(
            experiment_id=experiment_id,
            run_name="register_academic_baseline",
            tags=tags,
        ) as run:

            registration_run_id = run.info.run_id

            mlflow.log_params({
                "experiment": "B",
                "model": "dummy",
                "strategy": "prior",
                "feature_count": len(FEATURES),
                "test_period": "2025",
            })

            for name in METRIC_NAMES:

                mlflow.log_metric(
                    f"test_{name}",
                    float(final["baseline_test"][name]),
                )

            mlflow.log_artifact(
                str(model_path),
                artifact_path="original_model",
            )

            mlflow.log_dict(
                {
                    "training_source_run_id": training_run_id,
                    "evaluation_source_run_id": evaluation_run_id,
                    "baseline_test": final["baseline_test"],
                    "deployment_approved": False,
                    "deployment_decision": "NO-GO",
                },
                "governance/baseline_evaluation.json",
            )

            info = mlflow.sklearn.log_model(
                sk_model=model,
                name="academic_dummy_baseline",
                signature=infer_signature(
                    example,
                    predictions,
                ),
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
            raise RuntimeError("Baseline is not ready.")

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
            BASELINE_ALIAS,
            version.version,
        )

        resolved = client.get_model_version_by_alias(
            MODEL_NAME,
            BASELINE_ALIAS,
        )

        if str(resolved.version) != str(version.version):
            raise RuntimeError("Baseline alias mismatch.")

        return {
            "registered_model": MODEL_NAME,
            "version": str(version.version),
            "status": registered.status,
            "alias": BASELINE_ALIAS,
            "model_sha256": digest,
            "training_source_run_id": training_run_id,
            "evaluation_source_run_id": evaluation_run_id,
            "registration_run_id": registration_run_id,
            "logged_model_id": info.model_id,
            "source_metrics_verified": 32,
            "synthetic_prediction_parity": True,
            "raw_data_logged": False,
            "individual_predictions_logged": False,
            "deployment_approved": False,
            "deployment_decision": "NO-GO",
            "production_promotion_allowed": False,
        }

    finally:

        mlflow.set_tracking_uri(previous_tracking)
        mlflow.set_registry_uri(previous_registry)
