"""Independent tests for training metrics and evaluation."""

import numpy as np
import pandas as pd
import pytest

from src import train_models as training


@pytest.fixture
def binary_labels():
    return np.array([0, 0, 1, 1])


@pytest.fixture
def synthetic_data():
    df = pd.DataFrame({
        column: [1.0, 2.0, 3.0, 4.0]
        for column in training.FEATURE_COLUMNS
        if column != "contract_type"
    })

    df["contract_type"] = [
        "permanent",
        "freelance",
        "permanent",
        "freelance",
    ]

    df[training.TARGET] = [0, 0, 1, 1]

    df["application_id"] = [
        "synthetic_1",
        "synthetic_2",
        "synthetic_3",
        "synthetic_4",
    ]

    return df


class FixedProbabilityPipeline:

    def __init__(self, probabilities):
        self.probabilities = np.asarray(
            probabilities, dtype=float
        )

        self.received_features = None

    def predict_proba(self, features):

        self.received_features = features.copy()

        return np.column_stack([
            1 - self.probabilities,
            self.probabilities,
        ])


def test_perfect_classification(binary_labels):

    probabilities = np.array([0.0, 0.0, 1.0, 1.0])

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    for name in (
        "accuracy",
        "balanced_accuracy",
        "precision",
        "recall",
        "f1",
        "roc_auc",
        "average_precision",
    ):
        assert metrics[name] == pytest.approx(1.0)

    assert metrics["brier_score"] == pytest.approx(0.0)

    assert metrics["log_loss"] == pytest.approx(
        0.0, abs=1e-12
    )

    assert metrics["confusion_matrix"] == {
        "tn": 2,
        "fp": 0,
        "fn": 0,
        "tp": 2,
    }


def test_completely_incorrect_classification(binary_labels):

    probabilities = np.array([1.0, 1.0, 0.0, 0.0])

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    for name in (
        "accuracy",
        "balanced_accuracy",
        "precision",
        "recall",
        "f1",
        "roc_auc",
    ):
        assert metrics[name] == pytest.approx(0.0)

    # Tied scores are grouped at the same threshold.
    # Both positives enter at recall 1 and precision 2/4.
    assert metrics["average_precision"] == pytest.approx(
        0.5
    )

    assert metrics["brier_score"] == pytest.approx(1.0)

    assert metrics["confusion_matrix"] == {
        "tn": 0,
        "fp": 2,
        "fn": 2,
        "tp": 0,
    }


def test_known_confusion_matrix(binary_labels):

    probabilities = np.array([0.1, 0.8, 0.4, 0.9])

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    assert metrics["rows"] == 4

    assert metrics["positive_rate"] == pytest.approx(0.5)

    assert metrics["threshold"] == pytest.approx(0.5)

    for name in (
        "accuracy",
        "balanced_accuracy",
        "precision",
        "recall",
        "f1",
    ):
        assert metrics[name] == pytest.approx(0.5)

    assert metrics["roc_auc"] == pytest.approx(0.75)

    assert metrics["average_precision"] == pytest.approx(
        5 / 6
    )

    assert metrics["confusion_matrix"] == {
        "tn": 1,
        "fp": 1,
        "fn": 1,
        "tp": 1,
    }


def test_brier_score_manual_calculation(binary_labels):

    probabilities = np.array([0.1, 0.3, 0.7, 0.9])

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    expected = (
        0.1 ** 2
        + 0.3 ** 2
        + (1 - 0.7) ** 2
        + (1 - 0.9) ** 2
    ) / 4

    assert metrics["brier_score"] == pytest.approx(expected)


def test_log_loss_manual_calculation(binary_labels):

    probabilities = np.array([0.1, 0.3, 0.7, 0.9])

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    expected = -np.log(
        [0.9, 0.7, 0.7, 0.9]
    ).mean()

    assert metrics["log_loss"] == pytest.approx(expected)


@pytest.mark.parametrize(
    "threshold,expected",
    [
        (0.0, {"tn": 0, "fp": 2, "fn": 0, "tp": 2}),
        (0.3, {"tn": 1, "fp": 1, "fn": 0, "tp": 2}),
        (0.5, {"tn": 2, "fp": 0, "fn": 0, "tp": 2}),
        (0.7, {"tn": 2, "fp": 0, "fn": 0, "tp": 2}),
        (0.9, {"tn": 2, "fp": 0, "fn": 1, "tp": 1}),
        (1.0, {"tn": 2, "fp": 0, "fn": 2, "tp": 0}),
    ],
)
def test_threshold_boundaries(
    binary_labels, threshold, expected
):

    probabilities = np.array([0.1, 0.3, 0.7, 0.9])

    metrics = training.calculate_metrics(
        binary_labels,
        probabilities,
        threshold=threshold,
    )

    assert metrics["confusion_matrix"] == expected

    assert metrics["threshold"] == pytest.approx(
        threshold
    )


def test_probability_equal_to_threshold_is_positive(
    binary_labels
):

    probabilities = np.full(4, 0.5)

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    assert metrics["confusion_matrix"] == {
        "tn": 0,
        "fp": 2,
        "fn": 0,
        "tp": 2,
    }


def test_no_positive_predictions(binary_labels):

    probabilities = np.full(4, 0.1)

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    assert metrics["precision"] == 0.0
    assert metrics["recall"] == 0.0
    assert metrics["f1"] == 0.0


def test_constant_probability_baseline(binary_labels):

    probabilities = np.full(4, 0.5)

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    assert metrics["roc_auc"] == pytest.approx(0.5)

    assert metrics["average_precision"] == pytest.approx(
        0.5
    )

    assert metrics["brier_score"] == pytest.approx(0.25)

    assert metrics["log_loss"] == pytest.approx(
        np.log(2)
    )


def test_imbalanced_classification():

    labels = np.array([0] * 9 + [1])

    probabilities = np.full(10, 0.1)

    metrics = training.calculate_metrics(
        labels, probabilities
    )

    assert metrics["accuracy"] == pytest.approx(0.9)

    assert metrics["balanced_accuracy"] == pytest.approx(
        0.5
    )

    assert metrics["positive_rate"] == pytest.approx(0.1)

    assert metrics["average_precision"] == pytest.approx(
        0.1
    )

    assert metrics["recall"] == 0.0


def test_probability_metrics_independent_of_threshold(
    binary_labels
):

    probabilities = np.array([0.1, 0.3, 0.7, 0.9])

    low = training.calculate_metrics(
        binary_labels, probabilities, threshold=0.2
    )

    high = training.calculate_metrics(
        binary_labels, probabilities, threshold=0.8
    )

    for name in (
        "roc_auc",
        "average_precision",
        "brier_score",
        "log_loss",
    ):
        assert low[name] == pytest.approx(high[name])

    assert low["confusion_matrix"] != high[
        "confusion_matrix"
    ]


def test_metrics_json_serializable(binary_labels):

    import json

    metrics = training.calculate_metrics(
        binary_labels,
        np.array([0.1, 0.3, 0.7, 0.9]),
    )

    encoded = json.dumps(metrics, allow_nan=False)

    assert json.loads(encoded) == metrics


def test_evaluate_model_uses_expected_features(
    synthetic_data
):

    pipeline = FixedProbabilityPipeline(
        [0.1, 0.3, 0.7, 0.9]
    )

    metrics = training.evaluate_model(
        pipeline, synthetic_data
    )

    assert list(
        pipeline.received_features.columns
    ) == training.FEATURE_COLUMNS

    assert training.TARGET not in (
        pipeline.received_features.columns
    )

    assert "application_id" not in (
        pipeline.received_features.columns
    )

    assert metrics["accuracy"] == pytest.approx(1.0)


def test_evaluation_matches_direct_calculation(
    synthetic_data
):

    probabilities = np.array([0.1, 0.8, 0.4, 0.9])

    pipeline = FixedProbabilityPipeline(probabilities)

    actual = training.evaluate_model(
        pipeline, synthetic_data
    )

    expected = training.calculate_metrics(
        synthetic_data[training.TARGET],
        probabilities,
    )

    assert actual == expected


@pytest.mark.parametrize(
    "invalid_probability",
    [np.nan, np.inf, -np.inf, -0.01, 1.01],
)
def test_invalid_probabilities_rejected(
    synthetic_data, invalid_probability
):

    pipeline = FixedProbabilityPipeline(
        [0.1, invalid_probability, 0.7, 0.9]
    )

    with pytest.raises(AssertionError):
        training.evaluate_model(
            pipeline, synthetic_data
        )


def test_missing_feature_rejected(synthetic_data):

    pipeline = FixedProbabilityPipeline(
        [0.1, 0.3, 0.7, 0.9]
    )

    invalid = synthetic_data.drop(
        columns=[training.FEATURE_COLUMNS[0]]
    )

    with pytest.raises(KeyError):
        training.evaluate_model(pipeline, invalid)


def test_missing_target_rejected(synthetic_data):

    pipeline = FixedProbabilityPipeline(
        [0.1, 0.3, 0.7, 0.9]
    )

    invalid = synthetic_data.drop(
        columns=[training.TARGET]
    )

    with pytest.raises(KeyError):
        training.evaluate_model(pipeline, invalid)


def test_evaluation_preserves_original_data(
    synthetic_data
):

    original = synthetic_data.copy(deep=True)

    pipeline = FixedProbabilityPipeline(
        [0.1, 0.3, 0.7, 0.9]
    )

    training.evaluate_model(
        pipeline, synthetic_data
    )

    pd.testing.assert_frame_equal(
        synthetic_data, original
    )


def test_inverted_ranking_without_ties(binary_labels):

    probabilities = np.array([0.9, 0.8, 0.2, 0.1])

    metrics = training.calculate_metrics(
        binary_labels, probabilities
    )

    # Positives occupy ranks three and four.
    expected_ap = (1 / 3 + 2 / 4) / 2

    assert metrics["average_precision"] == pytest.approx(
        expected_ap
    )

    assert metrics["roc_auc"] == pytest.approx(0.0)

    assert metrics["accuracy"] == pytest.approx(0.0)

    assert metrics["confusion_matrix"] == {
        "tn": 0,
        "fp": 2,
        "fn": 2,
        "tp": 0,
    }


def test_complete_training_workflow(
    tmp_path, monkeypatch, capsys
):
    import json
    import joblib

    from src import split_data

    rng = np.random.default_rng(42)

    rows = []

    periods = [
        ("2023-10-01", 40),
        ("2024-02-01", 40),
        ("2024-08-01", 40),
        ("2025-02-01", 40),
    ]

    for period, (start, count) in enumerate(periods):

        for index in range(count):

            observed = (
                pd.Timestamp(start)
                + pd.Timedelta(days=index)
            )

            identifier = f"synthetic_{period}_{index}"

            row = {
                "application_id": identifier,
                "candidate_id": f"candidate_{identifier}",
                "job_id": f"job_{identifier}",
                "first_observed_date": observed,
                "label_available_date": (
                    observed + pd.Timedelta(days=1)
                ),
                training.TARGET: index % 2,
                "contract_type": (
                    "permanent"
                    if index % 3
                    else "freelance"
                ),
            }

            for feature in training.FEATURE_COLUMNS:

                if feature != "contract_type":

                    row[feature] = float(
                        rng.integers(1, 15)
                    )

            rows.append(row)

    df = pd.DataFrame(rows)

    assert len(df) == 160

    # Introduce known jobs while preserving both classes
    # among the unseen validation records.
    for index in range(10):

        df.loc[
            df.application_id == f"synthetic_2_{index}",
            "job_id",
        ] = f"job_synthetic_0_{index}"

    # Exercise missing-value handling.
    df.loc[0, training.FEATURE_COLUMNS[0]] = np.nan

    data_path = tmp_path / "development_processes.parquet"

    metrics_dir = tmp_path / "reports" / "metrics"

    models_dir = tmp_path / "models"

    df.to_parquet(data_path, index=False)

    original_data = data_path.read_bytes()

    monkeypatch.setattr(
        split_data, "DATA_PATH", data_path
    )

    monkeypatch.setattr(
        training, "METRICS_DIR", metrics_dir
    )

    monkeypatch.setattr(
        training, "MODELS_DIR", models_dir
    )

    monkeypatch.setenv("GEMINI_API_KEY", "")
    monkeypatch.setenv("GOOGLE_API_KEY", "")

    original_builder = training.build_pipeline

    original_evaluator = training.evaluate_model

    fitted_ids = []

    evaluated_ids = []

    reserved_ids = set(
        df.loc[
            df.first_observed_date
            >= pd.Timestamp("2025-01-01"),
            "application_id",
        ]
    )

    id_by_index = df["application_id"].to_dict()

    def tracked_builder(model_name):

        pipeline = original_builder(model_name)

        model = pipeline.named_steps["model"]

        if model_name in {"random_forest", "xgboost"}:
            model.set_params(n_jobs=1)

        return pipeline

    def tracked_evaluator(pipeline, data):

        identifiers = set(data["application_id"])

        assert not identifiers.intersection(reserved_ids)

        evaluated_ids.append(identifiers)

        return original_evaluator(pipeline, data)

    monkeypatch.setattr(
        training, "build_pipeline", tracked_builder
    )

    monkeypatch.setattr(
        training, "evaluate_model", tracked_evaluator
    )

    from sklearn.pipeline import Pipeline

    original_fit = Pipeline.fit

    def tracked_fit(self, X, y=None, **params):

        if list(self.named_steps) == [
            "preprocessor", "model"
        ]:

            identifiers = {
                id_by_index[index]
                for index in X.index
            }

            assert not identifiers.intersection(
                reserved_ids
            )

            fitted_ids.append(identifiers)

        return original_fit(self, X, y, **params)

    monkeypatch.setattr(
        Pipeline, "fit", tracked_fit
    )

    assert not metrics_dir.exists()
    assert not models_dir.exists()

    training.main()

    report_path = (
        metrics_dir / "initial_model_results.json"
    )

    assert report_path.is_file()

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert set(report) == {
        "random_state",
        "features",
        "test_evaluated",
        "selection_metric",
        "common_validation_start",
        "total_experiments",
        "results",
    }

    assert report["random_state"] == 42

    assert report["features"] == training.FEATURE_COLUMNS

    assert report["test_evaluated"] is False

    assert report["selection_metric"] == "average_precision"

    assert report["common_validation_start"] == "2024-07-01"

    assert report["total_experiments"] == 8

    assert len(report["results"]) == 8

    expected_models = {
        "dummy",
        "logistic_regression",
        "random_forest",
        "xgboost",
    }

    expected_pairs = {
        (experiment, model)
        for experiment in ("A", "B")
        for model in expected_models
    }

    actual_pairs = {
        (result["experiment"], result["model"])
        for result in report["results"]
    }

    assert actual_pairs == expected_pairs

    assert len(fitted_ids) == 8

    assert len(evaluated_ids) == 32

    assert all(
        not identifiers.intersection(reserved_ids)
        for identifiers in fitted_ids + evaluated_ids
    )

    assert [len(ids) for ids in fitted_ids] == (
        [40] * 4 + [80] * 4
    )

    expected_files = {
        f"{experiment}_{model}.joblib"
        for experiment, model in expected_pairs
    }

    actual_files = {
        file.name
        for file in models_dir.glob("*.joblib")
    }

    assert actual_files == expected_files

    common_validation = df.loc[
        (df.first_observed_date >= "2024-07-01")
        & (df.first_observed_date < "2025-01-01")
    ]

    assert len(common_validation) == 40

    for result in report["results"]:

        experiment = result["experiment"]

        assert result["training_seconds"] >= 0

        assert result["train"]["rows"] == (
            40 if experiment == "A" else 80
        )

        assert result["validation"]["rows"] == (
            80 if experiment == "A" else 40
        )

        assert result["common_validation"]["rows"] == 40

        assert result["unseen_jobs_validation"]["rows"] == 30

        assert "test" not in result

        for partition in (
            "train",
            "validation",
            "common_validation",
            "unseen_jobs_validation",
        ):

            metrics = result[partition]

            for metric in (
                "accuracy",
                "balanced_accuracy",
                "precision",
                "recall",
                "f1",
                "roc_auc",
                "average_precision",
                "brier_score",
            ):

                assert np.isfinite(metrics[metric])

                assert (
                    -1e-12
                    <= metrics[metric]
                    <= 1 + 1e-12
                )

            assert np.isfinite(metrics["log_loss"])

            assert metrics["log_loss"] >= 0

            assert sum(
                metrics["confusion_matrix"].values()
            ) == metrics["rows"]

        model_path = models_dir / result["model_file"]

        assert model_path.is_file()

        pipeline = joblib.load(model_path)

        assert list(pipeline.classes_) == [0, 1]

        recovered_metrics = original_evaluator(
            pipeline, common_validation
        )

        assert recovered_metrics == result[
            "common_validation"
        ]

    output = capsys.readouterr().out

    assert "EXPERIMENTO A" in output
    assert "EXPERIMENTO B" in output
    assert "[OK] Ocho modelos entrenados" in output
    assert "[OK] Test 2025 no evaluado" in output
    assert "ENTRENAMIENTO INICIAL COMPLETADO" in output

    assert data_path.read_bytes() == original_data

    assert not (tmp_path / "mlflow.db").exists()
