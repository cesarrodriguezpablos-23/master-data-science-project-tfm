"""Dataset fingerprinting for reproducible training."""

import hashlib
from pathlib import Path


def sha256_file(path):
    """Calculate a SHA256 fingerprint without loading the entire file."""

    path = Path(path)

    digest = hashlib.sha256()

    with path.open("rb") as stream:
        for chunk in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def build_data_manifest(path, dataframe):
    """Describe a dataset without retaining individual records."""

    path = Path(path)

    return {
        "schema_version": "1.0.0",
        "dataset_name": path.name,
        "dataset_sha256": sha256_file(path),
        "size_bytes": path.stat().st_size,
        "rows": int(len(dataframe)),
        "columns": list(dataframe.columns),
        "raw_records_included": False,
    }


def load_versioned_data(path, loader):
    """Load data and verify that the source remains unchanged."""

    path = Path(path)

    before = sha256_file(path)

    dataframe = loader()

    manifest = build_data_manifest(path, dataframe)

    if manifest["dataset_sha256"] != before:
        raise RuntimeError(
            "Dataset changed during loading."
        )

    return dataframe, manifest


def log_training_lineage(
    manifest,
    parameters,
    metrics,
    model_path,
    report,
):
    """Log training metadata inside an explicit MLflow run."""

    import mlflow

    if mlflow.active_run() is None:
        raise RuntimeError(
            "An explicit MLflow run is required."
        )

    model_path = Path(model_path)

    if not model_path.is_file():
        raise FileNotFoundError(model_path)

    mlflow.log_params(parameters)

    mlflow.log_param(
        "dataset_sha256",
        manifest["dataset_sha256"],
    )

    mlflow.log_param(
        "dataset_rows",
        manifest["rows"],
    )

    mlflow.log_param(
        "dataset_name",
        manifest["dataset_name"],
    )

    mlflow.log_metrics(metrics)

    mlflow.set_tags({
        "registration": "live_training",
        "production_approved": "false",
        "governance": "NO-GO",
        "raw_data_logged": "false",
    })

    mlflow.log_dict(
        manifest,
        "lineage/dataset_manifest.json",
    )

    mlflow.log_dict(
        report,
        "reports/training_report.json",
    )

    mlflow.log_artifact(
        str(model_path),
        artifact_path="model",
    )


def record_training_run(
    tracking_uri,
    experiment_id,
    run_name,
    manifest,
    parameters,
    metrics,
    model_path,
    report,
):
    """Record an academic training run in isolated MLflow."""

    import mlflow

    if mlflow.active_run() is not None:
        raise RuntimeError(
            "An unexpected MLflow run is already active."
        )

    if mlflow.get_tracking_uri() != tracking_uri:
        raise RuntimeError(
            "Unexpected MLflow tracking destination."
        )

    if not tracking_uri.startswith("sqlite:///"):
        raise ValueError(
            "An isolated SQLite tracking URI is required."
        )

    database = Path(
        tracking_uri.removeprefix("sqlite:///")
    ).resolve()

    if database.name != "training_lineage.db":
        raise RuntimeError(
            "Historical MLflow database is not allowed."
        )

    if not database.is_file():
        raise FileNotFoundError(database)

    with mlflow.start_run(
        experiment_id=experiment_id,
        run_name=run_name,
    ) as run:

        log_training_lineage(
            manifest=manifest,
            parameters=parameters,
            metrics=metrics,
            model_path=model_path,
            report=report,
        )

        run_id = run.info.run_id

    return run_id
