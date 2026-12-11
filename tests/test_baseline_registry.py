"""Independent tests for academic baseline registration."""

import hashlib
from types import SimpleNamespace
from unittest.mock import Mock

import joblib
import numpy as np
import pytest

from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

import src.baseline_registry as registry


@pytest.fixture
def baseline_artifact(tmp_path, monkeypatch):

    example = registry.synthetic_example()

    numeric = [
        name for name in registry.FEATURES
        if name != "contract_type"
    ]

    preprocess = ColumnTransformer([
        ("numeric", "passthrough", numeric),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            ["contract_type"],
        ),
    ])

    model = Pipeline([
        ("preprocess", preprocess),
        ("model", DummyClassifier(strategy="prior")),
    ])

    model.fit(example, [0, 1])

    path = tmp_path / "baseline.joblib"

    joblib.dump(model, path)

    digest = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    monkeypatch.setattr(
        registry,
        "EXPECTED_SHA256",
        digest,
    )

    return path, model, digest


def test_valid_baseline_artifact(baseline_artifact):

    path, _, digest = baseline_artifact

    model, actual = registry.validate_baseline_artifact(
        path
    )

    assert actual == digest

    assert isinstance(model, Pipeline)

    assert isinstance(
        model.named_steps["model"],
        DummyClassifier,
    )

    assert model.named_steps["model"].strategy == "prior"

    assert list(model.feature_names_in_) == registry.FEATURES

    probabilities = model.predict_proba(
        registry.synthetic_example()
    )

    assert probabilities.shape == (2, 2)

    np.testing.assert_allclose(
        probabilities,
        [[0.5, 0.5], [0.5, 0.5]],
    )


def test_invalid_hash_rejected_before_deserialization(
    baseline_artifact,
    monkeypatch,
):

    path, _, _ = baseline_artifact

    path.write_bytes(b"modified artifact")

    loader = Mock()

    monkeypatch.setattr(joblib, "load", loader)

    with pytest.raises(ValueError):

        registry.validate_baseline_artifact(path)

    loader.assert_not_called()


def test_non_pipeline_rejected(
    tmp_path,
    monkeypatch,
):

    path = tmp_path / "invalid.joblib"

    joblib.dump({"invalid": True}, path)

    monkeypatch.setattr(
        registry,
        "EXPECTED_SHA256",
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )

    with pytest.raises(TypeError):

        registry.validate_baseline_artifact(path)


def test_wrong_estimator_rejected(
    tmp_path,
    monkeypatch,
):

    path = tmp_path / "invalid.joblib"

    model = Pipeline([
        ("model", "passthrough"),
    ])

    joblib.dump(model, path)

    monkeypatch.setattr(
        registry,
        "EXPECTED_SHA256",
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )

    with pytest.raises(TypeError):

        registry.validate_baseline_artifact(path)


def test_wrong_strategy_rejected(
    baseline_artifact,
    monkeypatch,
):

    path, model, _ = baseline_artifact

    model.named_steps["model"].strategy = "most_frequent"

    joblib.dump(model, path)

    monkeypatch.setattr(
        registry,
        "EXPECTED_SHA256",
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )

    with pytest.raises(ValueError):

        registry.validate_baseline_artifact(path)


def test_wrong_features_rejected(
    baseline_artifact,
    monkeypatch,
):

    path, model, _ = baseline_artifact

    model.named_steps["preprocess"].feature_names_in_ = (
        np.asarray(["unexpected_feature"], dtype=object)
    )

    joblib.dump(model, path)

    monkeypatch.setattr(
        registry,
        "EXPECTED_SHA256",
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )

    with pytest.raises(ValueError):

        registry.validate_baseline_artifact(path)


@pytest.fixture
def metric_report():

    return {
        "average_precision": 0.20,
        "roc_auc": 0.50,
        "f1": 0.0,
        "brier_score": 0.16,
        "accuracy": 0.80,
        "balanced_accuracy": 0.50,
        "log_loss": 0.50,
        "rows": 100,
        "positive_rate": 0.20,
    }


def prefixed_metrics(report, prefix):

    return {
        f"{prefix}_{name}": float(report[name])
        for name in registry.METRIC_NAMES
    }


def test_valid_metrics(metric_report):

    registry.verify_metrics(
        prefixed_metrics(metric_report, "test"),
        metric_report,
        "test",
    )


@pytest.mark.parametrize(
    "metric",
    registry.METRIC_NAMES,
)
def test_metric_mismatch(metric_report, metric):

    recorded = prefixed_metrics(metric_report, "test")

    recorded[f"test_{metric}"] += 0.1

    with pytest.raises(ValueError):

        registry.verify_metrics(
            recorded,
            metric_report,
            "test",
        )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_non_finite_recorded_metric(
    metric_report,
    value,
):

    recorded = prefixed_metrics(metric_report, "test")

    recorded["test_average_precision"] = value

    with pytest.raises(ValueError):

        registry.verify_metrics(
            recorded,
            metric_report,
            "test",
        )


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_non_finite_expected_metric(
    metric_report,
    value,
):

    recorded = prefixed_metrics(metric_report, "test")

    metric_report["average_precision"] = value

    with pytest.raises(ValueError):

        registry.verify_metrics(
            recorded,
            metric_report,
            "test",
        )


@pytest.fixture
def source_runs(metric_report):

    baseline = {
        "experiment": "B",
        "model": "dummy",
        "train": dict(metric_report),
        "validation": dict(metric_report),
    }

    initial = {
        "results": [baseline],
    }

    final = {
        "baseline_test": dict(metric_report),
        "unseen_jobs_baseline": dict(metric_report),
    }

    training = SimpleNamespace(
        info=SimpleNamespace(
            status="FINISHED",
            run_id="training",
        ),
        data=SimpleNamespace(
            params={
                "experiment": "B",
                "model": "dummy",
                "feature_count": "8",
                "random_state": "42",
            },
            tags={
                "stage": "initial_training",
                "registration": "retrospective",
                "test_evaluated": "false",
            },
            metrics={
                **prefixed_metrics(
                    metric_report, "train"
                ),
                **prefixed_metrics(
                    metric_report, "validation"
                ),
            },
        ),
    )

    evaluation = SimpleNamespace(
        info=SimpleNamespace(
            status="FINISHED",
            run_id="evaluation",
        ),
        data=SimpleNamespace(
            params={
                "experiment": "B",
                "test_period": "2025",
            },
            tags={
                "stage": "final_evaluation",
                "registration": "retrospective",
                "deployment_status": "not_approved",
                "test_evaluated": "true",
            },
            metrics={
                **prefixed_metrics(
                    metric_report, "baseline_test"
                ),
                **prefixed_metrics(
                    metric_report, "unseen_jobs_baseline"
                ),
            },
        ),
    )

    client = Mock()

    runs = {
        "training": training,
        "evaluation": evaluation,
    }

    client.get_run.side_effect = runs.__getitem__

    return client, training, evaluation, initial, final


def validate_sources(source_runs):

    client, _, _, initial, final = source_runs

    return registry.validate_source_runs(
        client,
        "training",
        "evaluation",
        initial,
        final,
    )


def test_valid_source_runs(source_runs):

    result = validate_sources(source_runs)

    assert result == source_runs[3]["results"][0]


def test_identical_source_run_ids_rejected(source_runs):

    client, _, _, initial, final = source_runs

    with pytest.raises(ValueError):

        registry.validate_source_runs(
            client,
            "training",
            "training",
            initial,
            final,
        )


@pytest.mark.parametrize("index", [1, 2])
def test_unfinished_source_run(source_runs, index):

    source_runs[index].info.status = "RUNNING"

    with pytest.raises(ValueError, match="not finished"):

        validate_sources(source_runs)


@pytest.mark.parametrize(
    "key",
    [
        "experiment",
        "model",
        "feature_count",
        "random_state",
    ],
)
def test_invalid_training_parameters(source_runs, key):

    source_runs[1].data.params[key] = "unexpected"

    with pytest.raises(
        ValueError,
        match="Unexpected training parameter",
    ):

        validate_sources(source_runs)


@pytest.mark.parametrize(
    "index,key",
    [
        (1, "stage"),
        (1, "registration"),
        (1, "test_evaluated"),
        (2, "stage"),
        (2, "registration"),
        (2, "deployment_status"),
        (2, "test_evaluated"),
    ],
)
def test_invalid_source_tags(source_runs, index, key):

    source_runs[index].data.tags[key] = "unexpected"

    with pytest.raises(
        ValueError,
        match="Unexpected source tag",
    ):

        validate_sources(source_runs)


@pytest.mark.parametrize(
    "key",
    ["experiment", "test_period"],
)
def test_invalid_evaluation_parameters(source_runs, key):

    source_runs[2].data.params[key] = "unexpected"

    with pytest.raises(ValueError):

        validate_sources(source_runs)


def test_missing_baseline_report(source_runs):

    source_runs[3]["results"] = []

    with pytest.raises(
        ValueError,
        match="Ambiguous baseline report",
    ):

        validate_sources(source_runs)


def test_duplicate_baseline_report(source_runs):

    results = source_runs[3]["results"]

    results.append(dict(results[0]))

    with pytest.raises(
        ValueError,
        match="Ambiguous baseline report",
    ):

        validate_sources(source_runs)


@pytest.mark.parametrize(
    "index,prefix",
    [
        (1, "train"),
        (1, "validation"),
        (2, "baseline_test"),
        (2, "unseen_jobs_baseline"),
    ],
)
@pytest.mark.parametrize(
    "metric",
    registry.METRIC_NAMES,
)
def test_historical_metric_mismatch(
    source_runs,
    index,
    prefix,
    metric,
):

    source_runs[index].data.metrics[
        f"{prefix}_{metric}"
    ] += 0.1

    with pytest.raises(ValueError):

        validate_sources(source_runs)


@pytest.mark.parametrize(
    "uri",
    [
        "http://localhost:5000",
        "https://example.com",
        "file:///tmp/mlruns",
        "postgresql://localhost/database",
    ],
)
def test_non_sqlite_registry_rejected(tmp_path, uri):

    with pytest.raises(
        ValueError,
        match="Expected local SQLite",
    ):

        registry.register_baseline(
            tmp_path,
            uri,
            "training",
            "evaluation",
        )


def test_original_database_protected(tmp_path):

    database = tmp_path / "mlflow.db"

    database.write_bytes(b"protected database")

    before = database.read_bytes()

    with pytest.raises(
        ValueError,
        match="Original MLflow database is protected",
    ):

        registry.register_baseline(
            tmp_path,
            f"sqlite:///{database.as_posix()}",
            "training",
            "evaluation",
        )

    assert database.read_bytes() == before


def test_missing_isolated_database(tmp_path):

    database = tmp_path / "missing.db"

    with pytest.raises(
        FileNotFoundError,
        match="Isolated MLflow database not found",
    ):

        registry.register_baseline(
            tmp_path,
            f"sqlite:///{database.as_posix()}",
            "training",
            "evaluation",
        )

    assert not database.exists()


def test_active_run_rejected(tmp_path, monkeypatch):

    database = tmp_path / "isolated.db"

    database.touch()

    monkeypatch.setattr(
        registry.mlflow,
        "active_run",
        lambda: object(),
    )

    with pytest.raises(
        RuntimeError,
        match="MLflow run is already active",
    ):

        registry.register_baseline(
            tmp_path,
            f"sqlite:///{database.as_posix()}",
            "training",
            "evaluation",
        )


def test_baseline_registry_end_to_end(
    tmp_path,
    monkeypatch,
    baseline_artifact,
    source_runs,
):

    import json
    import shutil
    import sqlite3

    import mlflow

    from mlflow.tracking import MlflowClient

    previous_tracking = mlflow.get_tracking_uri()
    previous_registry = mlflow.get_registry_uri()

    monkeypatch.chdir(tmp_path)

    root = tmp_path / "workspace"
    root.mkdir()

    original_database = root / "mlflow.db"

    original_database.write_bytes(
        b"protected original registry"
    )

    original_bytes = original_database.read_bytes()

    sandbox = root / "isolated"
    sandbox.mkdir()

    database = sandbox / "registry.db"

    uri = f"sqlite:///{database.as_posix()}"

    artifact, model, digest = baseline_artifact

    models = root / "models"
    models.mkdir()

    model_path = models / "B_dummy.joblib"

    shutil.copyfile(artifact, model_path)

    _, training, evaluation, initial, final = source_runs

    initial["results"][0]["train"]["positive_rate"] = (
        float(model.named_steps["model"].class_prior_[1])
    )

    metrics = root / "reports" / "metrics"

    metrics.mkdir(parents=True)

    for filename, report in (
        ("initial_model_results.json", initial),
        ("final_evaluation.json", final),
    ):

        (metrics / filename).write_text(
            json.dumps(report, indent=2),
            encoding="utf-8",
        )

    try:

        mlflow.set_tracking_uri(uri)
        mlflow.set_registry_uri(uri)

        client = MlflowClient(
            tracking_uri=uri,
            registry_uri=uri,
        )

        experiment_id = client.create_experiment(
            "Synthetic_Baseline_Source",
            artifact_location=(
                sandbox / "source_artifacts"
            ).as_uri(),
        )

        source_ids = []

        for source in (training, evaluation):

            with mlflow.start_run(
                experiment_id=experiment_id,
            ) as run:

                mlflow.log_params(source.data.params)
                mlflow.set_tags(source.data.tags)
                mlflow.log_metrics(source.data.metrics)

                source_ids.append(run.info.run_id)

        assert database.is_file()

        training_id, evaluation_id = source_ids

        result = registry.register_baseline(
            root,
            uri,
            training_id,
            evaluation_id,
        )

        assert result["registered_model"] == (
            registry.MODEL_NAME
        )

        assert result["version"] == "1"
        assert result["status"] == "READY"

        assert result["alias"] == (
            registry.BASELINE_ALIAS
        )

        assert result["model_sha256"] == digest

        assert result["training_source_run_id"] == (
            training_id
        )

        assert result["evaluation_source_run_id"] == (
            evaluation_id
        )

        assert result["source_metrics_verified"] == 32

        assert result["synthetic_prediction_parity"] is True

        assert result["raw_data_logged"] is False

        assert result["individual_predictions_logged"] is False

        assert result["deployment_approved"] is False

        assert result["deployment_decision"] == "NO-GO"

        assert result["production_promotion_allowed"] is False

        version = client.get_model_version_by_alias(
            registry.MODEL_NAME,
            registry.BASELINE_ALIAS,
        )

        assert str(version.version) == "1"
        assert version.status == "READY"

        assert version.tags["purpose"] == (
            "academic_research"
        )

        assert version.tags["model_role"] == "baseline"

        assert version.tags["deployment_approved"] == "false"

        assert version.tags[
            "production_promotion_allowed"
        ] == "false"

        assert version.tags["human_review_required"] == "true"

        assert version.tags["input_example_type"] == "synthetic"

        assert version.tags["model_sha256"] == digest

        example = registry.synthetic_example()

        by_version = mlflow.sklearn.load_model(
            f"models:/{registry.MODEL_NAME}/1"
        )

        by_alias = mlflow.sklearn.load_model(
            f"models:/{registry.MODEL_NAME}@"
            f"{registry.BASELINE_ALIAS}"
        )

        for loaded in (by_version, by_alias):

            np.testing.assert_array_equal(
                model.predict(example),
                loaded.predict(example),
            )

            np.testing.assert_allclose(
                model.predict_proba(example),
                loaded.predict_proba(example),
                rtol=0,
                atol=1e-12,
            )

        registration_run = client.get_run(
            result["registration_run_id"]
        )

        assert registration_run.info.status == "FINISHED"

        registry.verify_metrics(
            registration_run.data.metrics,
            final["baseline_test"],
            "test",
        )

        assert registration_run.data.tags[
            "deployment_approved"
        ] == "false"

        assert registration_run.data.tags[
            "training_source_run_id"
        ] == training_id

        assert registration_run.data.tags[
            "evaluation_source_run_id"
        ] == evaluation_id

        with pytest.raises(
            RuntimeError,
            match="Baseline versions already exist",
        ):

            registry.register_baseline(
                root,
                uri,
                training_id,
                evaluation_id,
            )

        versions = client.search_model_versions(
            f"name = '{registry.MODEL_NAME}'"
        )

        assert len(versions) == 1

        registered = client.get_registered_model(
            registry.MODEL_NAME
        )

        aliases = {
            key: str(value)
            for key, value in registered.aliases.items()
        }

        assert aliases == {
            registry.BASELINE_ALIAS: "1"
        }

        connection = sqlite3.connect(
            database.resolve().as_uri() + "?mode=ro",
            uri=True,
        )

        try:

            integrity = connection.execute(
                "PRAGMA integrity_check"
            ).fetchone()[0]

            assert integrity == "ok"

            statuses = connection.execute(
                """
                SELECT status, COUNT(*)
                FROM runs
                GROUP BY status
                """
            ).fetchall()

            assert statuses == [("FINISHED", 3)]

        finally:

            connection.close()

        assert original_database.read_bytes() == original_bytes

        assert hashlib.sha256(
            model_path.read_bytes()
        ).hexdigest() == digest

        assert mlflow.active_run() is None

    finally:

        mlflow.set_tracking_uri(previous_tracking)
        mlflow.set_registry_uri(previous_registry)

    assert mlflow.get_tracking_uri() == previous_tracking

    assert mlflow.get_registry_uri() == previous_registry


def test_invalid_baseline_classes(
    baseline_artifact,
    monkeypatch,
):

    path, model, _ = baseline_artifact

    model.named_steps["model"].classes_ = (
        np.asarray([0, 2])
    )

    joblib.dump(model, path)

    monkeypatch.setattr(
        registry,
        "EXPECTED_SHA256",
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )

    with pytest.raises(
        ValueError,
        match="Unexpected baseline classes",
    ):

        registry.validate_baseline_artifact(path)


@pytest.mark.parametrize(
    "prior",
    [
        [1.0],
        [0.2, 0.3, 0.5],
        [float("nan"), 0.5],
        [float("inf"), 0.5],
        [-0.1, 1.1],
        [1.1, 0.0],
        [0.2, 0.2],
    ],
)
def test_invalid_baseline_class_prior(
    baseline_artifact,
    monkeypatch,
    prior,
):

    path, model, _ = baseline_artifact

    model.named_steps["model"].class_prior_ = (
        np.asarray(prior)
    )

    joblib.dump(model, path)

    monkeypatch.setattr(
        registry,
        "EXPECTED_SHA256",
        hashlib.sha256(path.read_bytes()).hexdigest(),
    )

    with pytest.raises(
        ValueError,
        match="Invalid baseline class prior",
    ):

        registry.validate_baseline_artifact(path)


@pytest.fixture
def mocked_registration(
    tmp_path,
    monkeypatch,
    baseline_artifact,
    source_runs,
):

    monkeypatch.chdir(tmp_path)

    monkeypatch.setenv(
        "MLFLOW_TRACKING_URI",
        (tmp_path / "fallback_tracking").as_uri(),
    )

    monkeypatch.setenv(
        "MLFLOW_REGISTRY_URI",
        (tmp_path / "fallback_tracking").as_uri(),
    )

    import json
    import shutil

    root = tmp_path / "workspace"
    root.mkdir()

    original_db = root / "mlflow.db"

    original_db.write_bytes(
        b"protected original database"
    )

    sandbox = root / "isolated"
    sandbox.mkdir()

    database = sandbox / "registry.db"
    database.touch()

    uri = f"sqlite:///{database.as_posix()}"

    artifact, model, digest = baseline_artifact

    models = root / "models"
    models.mkdir()

    shutil.copyfile(
        artifact,
        models / "B_dummy.joblib",
    )

    client, _, _, initial, final = source_runs

    initial["results"][0]["train"]["positive_rate"] = (
        float(model.named_steps["model"].class_prior_[1])
    )

    metrics = root / "reports" / "metrics"
    metrics.mkdir(parents=True)

    for filename, report in (
        ("initial_model_results.json", initial),
        ("final_evaluation.json", final),
    ):

        (metrics / filename).write_text(
            json.dumps(report),
            encoding="utf-8",
        )

    client.search_model_versions.return_value = []

    client.get_experiment_by_name.return_value = (
        SimpleNamespace(experiment_id="existing")
    )

    client.get_model_version.return_value = (
        SimpleNamespace(
            version="1",
            status="READY",
        )
    )

    client.get_model_version_by_alias.return_value = (
        SimpleNamespace(version="1")
    )

    monkeypatch.setattr(
        registry,
        "MlflowClient",
        Mock(return_value=client),
    )

    monkeypatch.setattr(
        registry,
        "validate_baseline_artifact",
        Mock(return_value=(model, digest)),
    )

    monkeypatch.setattr(
        registry.mlflow,
        "active_run",
        Mock(return_value=None),
    )

    tracking_setter = Mock()
    registry_setter = Mock()

    monkeypatch.setattr(
        registry.mlflow,
        "get_tracking_uri",
        Mock(return_value="original-tracking"),
    )

    monkeypatch.setattr(
        registry.mlflow,
        "get_registry_uri",
        Mock(return_value="original-registry"),
    )

    monkeypatch.setattr(
        registry.mlflow,
        "set_tracking_uri",
        tracking_setter,
    )

    monkeypatch.setattr(
        registry.mlflow,
        "set_registry_uri",
        registry_setter,
    )

    from unittest.mock import MagicMock

    context = MagicMock()

    context.__enter__.return_value = (
        SimpleNamespace(
            info=SimpleNamespace(
                run_id="registration-run",
            )
        )
    )

    monkeypatch.setattr(
        registry.mlflow,
        "start_run",
        Mock(return_value=context),
    )

    for name in (
        "log_params",
        "log_metric",
        "log_metrics",
        "log_artifact",
        "log_dict",
    ):

        monkeypatch.setattr(
            registry.mlflow,
            name,
            Mock(),
        )

    monkeypatch.setattr(
        registry.mlflow.sklearn,
        "log_model",
        Mock(
            return_value=SimpleNamespace(
                model_uri="models:/synthetic-model",
                model_id="synthetic-model",
            )
        ),
    )

    monkeypatch.setattr(
        registry.mlflow,
        "register_model",
        Mock(
            return_value=SimpleNamespace(version="1")
        ),
    )

    monkeypatch.setattr(
        registry.mlflow.sklearn,
        "load_model",
        Mock(return_value=model),
    )

    return SimpleNamespace(
        root=root,
        uri=uri,
        model=model,
        client=client,
        original_db=original_db,
        tracking_setter=tracking_setter,
        registry_setter=registry_setter,
    )


def execute_mocked_registration(context):

    assert isinstance(registry.mlflow.log_metric, Mock)

    return registry.register_baseline(
        context.root,
        context.uri,
        "training",
        "evaluation",
    )


def assert_original_registry_protected(context):

    assert context.original_db.read_bytes() == (
        b"protected original database"
    )


def assert_configuration_restored(context):

    context.tracking_setter.assert_called_with(
        "original-tracking"
    )

    context.registry_setter.assert_called_with(
        "original-registry"
    )

    assert_original_registry_protected(context)


@pytest.mark.parametrize(
    "probabilities,error",
    [
        (
            [[1.0], [1.0]],
            "Invalid probability shape",
        ),
        (
            [[0.5, 0.5]],
            "Invalid probability shape",
        ),
        (
            [[float("nan"), 0.5], [0.5, 0.5]],
            "Invalid baseline probabilities",
        ),
        (
            [[float("inf"), 0.5], [0.5, 0.5]],
            "Invalid baseline probabilities",
        ),
    ],
)
def test_invalid_registration_probabilities(
    mocked_registration,
    monkeypatch,
    probabilities,
    error,
):

    context = mocked_registration

    monkeypatch.setattr(
        context.model,
        "predict_proba",
        Mock(return_value=np.asarray(probabilities)),
    )

    with pytest.raises(ValueError, match=error):

        execute_mocked_registration(context)

    registry.mlflow.start_run.assert_not_called()

    registry.mlflow.register_model.assert_not_called()

    context.client.set_registered_model_alias.assert_not_called()

    assert_original_registry_protected(context)


def test_existing_experiment_reused(
    mocked_registration,
):

    context = mocked_registration

    result = execute_mocked_registration(context)

    assert result["version"] == "1"
    assert result["status"] == "READY"

    assert result["deployment_approved"] is False
    assert result["deployment_decision"] == "NO-GO"

    context.client.create_experiment.assert_not_called()

    assert (
        registry.mlflow.start_run.call_args.kwargs[
            "experiment_id"
        ] == "existing"
    )

    assert_configuration_restored(context)


def test_registered_model_not_ready(
    mocked_registration,
):

    context = mocked_registration

    context.client.get_model_version.return_value = (
        SimpleNamespace(
            version="1",
            status="PENDING_REGISTRATION",
        )
    )

    with pytest.raises(
        RuntimeError,
        match="Baseline is not ready",
    ):

        execute_mocked_registration(context)

    registry.mlflow.sklearn.load_model.assert_not_called()

    context.client.set_registered_model_alias.assert_not_called()

    assert_configuration_restored(context)


def test_registered_alias_mismatch(
    mocked_registration,
):

    context = mocked_registration

    context.client.get_model_version_by_alias.return_value = (
        SimpleNamespace(version="2")
    )

    with pytest.raises(
        RuntimeError,
        match="Baseline alias mismatch",
    ):

        execute_mocked_registration(context)

    context.client.set_registered_model_alias.assert_called_once()

    assert_configuration_restored(context)
