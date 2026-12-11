"""Independent tests for model construction and preprocessing."""

import numpy as np
import pandas as pd
import pytest

from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier

from src.model_pipeline import (
    RANDOM_STATE,
    build_models,
    build_pipeline,
    build_preprocessor,
)

from src.split_data import (
    NUMERIC_FEATURES,
    CATEGORICAL_FEATURES,
    FEATURE_COLUMNS,
)


MODEL_NAMES = [
    "dummy",
    "logistic_regression",
    "random_forest",
    "xgboost",
]


@pytest.fixture
def synthetic_features():
    rng = np.random.default_rng(42)

    df = pd.DataFrame({
        column: rng.integers(1, 10, size=60).astype(float)
        for column in NUMERIC_FEATURES
    })

    df["contract_type"] = np.where(
        np.arange(60) % 2 == 0,
        "permanent",
        "freelance",
    )

    df = df[FEATURE_COLUMNS]

    df.loc[0, NUMERIC_FEATURES[0]] = np.nan

    df.loc[1, "contract_type"] = np.nan

    target = np.tile([0, 1], 30)

    return df, target


def test_random_state():
    assert RANDOM_STATE == 42


def test_expected_model_inventory():
    models = build_models()

    assert set(models) == set(MODEL_NAMES)

    assert isinstance(
        models["dummy"], DummyClassifier
    )

    assert isinstance(
        models["logistic_regression"],
        LogisticRegression,
    )

    assert isinstance(
        models["random_forest"],
        RandomForestClassifier,
    )

    assert isinstance(
        models["xgboost"],
        XGBClassifier,
    )


def test_dummy_strategy():
    assert build_models()["dummy"].strategy == "prior"


def test_logistic_configuration():
    model = build_models()["logistic_regression"]

    assert model.max_iter == 2000
    assert model.class_weight == "balanced"
    assert model.random_state == RANDOM_STATE


def test_random_forest_configuration():
    model = build_models()["random_forest"]

    assert model.n_estimators == 300
    assert model.max_depth == 8
    assert model.min_samples_leaf == 10
    assert model.class_weight == "balanced"
    assert model.random_state == RANDOM_STATE


def test_xgboost_configuration():
    model = build_models()["xgboost"]

    params = model.get_params()

    assert params["n_estimators"] == 300
    assert params["max_depth"] == 4
    assert params["learning_rate"] == 0.05
    assert params["subsample"] == 0.8
    assert params["colsample_bytree"] == 0.8
    assert params["reg_lambda"] == 1.0
    assert params["objective"] == "binary:logistic"
    assert params["eval_metric"] == "logloss"
    assert params["random_state"] == RANDOM_STATE


def test_model_instances_are_independent():
    first = build_models()
    second = build_models()

    for name in MODEL_NAMES:
        assert first[name] is not second[name]


def test_preprocessor_type():
    preprocessor = build_preprocessor()

    assert isinstance(
        preprocessor, ColumnTransformer
    )

    assert preprocessor.remainder == "drop"


def test_preprocessor_feature_configuration():
    preprocessor = build_preprocessor()

    configured = {
        name: list(columns)
        for name, _, columns in preprocessor.transformers
    }

    assert sorted(configured.values()) == sorted([
        list(NUMERIC_FEATURES),
        list(CATEGORICAL_FEATURES),
    ])


def test_missing_values_are_imputed(synthetic_features):
    df, _ = synthetic_features

    preprocessor = build_preprocessor()

    transformed = preprocessor.fit_transform(df)

    assert transformed.shape[0] == len(df)

    assert np.isfinite(transformed).all()


def test_unknown_category_is_supported(synthetic_features):
    df, _ = synthetic_features

    preprocessor = build_preprocessor()

    preprocessor.fit(df)

    validation = df.iloc[:5].copy()

    validation["contract_type"] = "unseen_contract"

    transformed = preprocessor.transform(validation)

    assert transformed.shape[0] == 5

    assert np.isfinite(transformed).all()


def test_extra_features_are_ignored(synthetic_features):
    df, _ = synthetic_features

    preprocessor = build_preprocessor()

    preprocessor.fit(df)

    original = preprocessor.transform(df)

    extra = df.assign(
        irrelevant_feature=999,
        candidate_identifier="synthetic",
    )

    np.testing.assert_allclose(
        preprocessor.transform(extra),
        original,
    )


def test_numeric_scaling(synthetic_features):
    df, _ = synthetic_features

    preprocessor = build_preprocessor()

    transformed = preprocessor.fit_transform(df)

    numeric = transformed[:, :len(NUMERIC_FEATURES)]

    np.testing.assert_allclose(
        numeric.mean(axis=0),
        np.zeros(len(NUMERIC_FEATURES)),
        atol=1e-10,
    )

    np.testing.assert_allclose(
        numeric.std(axis=0),
        np.ones(len(NUMERIC_FEATURES)),
        atol=1e-10,
    )


def test_preprocessing_does_not_mutate_input(
    synthetic_features
):
    df, _ = synthetic_features

    original = df.copy(deep=True)

    build_preprocessor().fit_transform(df)

    pd.testing.assert_frame_equal(df, original)


@pytest.mark.parametrize("model_name", MODEL_NAMES)
def test_pipeline_structure(model_name):
    pipeline = build_pipeline(model_name)

    assert isinstance(pipeline, Pipeline)

    assert list(pipeline.named_steps) == [
        "preprocessor",
        "model",
    ]

    assert isinstance(
        pipeline.named_steps["preprocessor"],
        ColumnTransformer,
    )

    assert type(pipeline.named_steps["model"]) is type(
        build_models()[model_name]
    )


@pytest.mark.parametrize("model_name", MODEL_NAMES)
def test_pipeline_prediction_contract(
    synthetic_features, model_name
):
    df, target = synthetic_features

    pipeline = build_pipeline(model_name)

    model = pipeline.named_steps["model"]

    if model_name in {"random_forest", "xgboost"}:
        model.set_params(n_jobs=1)

    pipeline.fit(df, target)

    probabilities = pipeline.predict_proba(df)

    predictions = pipeline.predict(df)

    assert probabilities.shape == (len(df), 2)

    assert np.isfinite(probabilities).all()

    assert (probabilities >= 0).all()
    assert (probabilities <= 1).all()

    np.testing.assert_allclose(
        probabilities.sum(axis=1),
        np.ones(len(df)),
        atol=1e-6,
    )

    assert set(predictions).issubset({0, 1})

    assert list(pipeline.classes_) == [0, 1]


@pytest.mark.parametrize(
    "model_name",
    ["unknown_model", "", "unsupported"],
)
def test_unknown_model_is_rejected(model_name):
    with pytest.raises(ValueError):
        build_pipeline(model_name)


@pytest.mark.parametrize(
    "execution_mode",
    ["module", "script"],
)
def test_pipeline_cli_execution(
    execution_mode, tmp_path
):
    import os
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]

    if execution_mode == "module":
        command = [
            sys.executable,
            "-m",
            "src.model_pipeline",
        ]
    else:
        command = [
            sys.executable,
            str(root / "src" / "model_pipeline.py"),
        ]

    environment = os.environ.copy()

    environment["SMARTRECRUIT_HOME"] = str(tmp_path)
    environment["PYTHONPATH"] = str(root)
    environment["GEMINI_API_KEY"] = ""
    environment["GOOGLE_API_KEY"] = ""

    environment.pop("PYTHONSAFEPATH", None)

    environment["OMP_NUM_THREADS"] = "1"
    environment["OPENBLAS_NUM_THREADS"] = "1"
    environment["MKL_NUM_THREADS"] = "1"

    result = subprocess.run(
        command,
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )

    assert result.returncode == 0, result.stderr

    output = result.stdout

    assert (
        "SMARTRECRUIT AI - PIPELINE DE MODELOS"
        in output
    )

    assert "Variables numericas:" in output
    assert "Variables categoricas:" in output
    assert "Modelos disponibles:" in output

    for feature in FEATURE_COLUMNS:
        assert f" - {feature}" in output

    for model_name in MODEL_NAMES:
        assert f"[OK] {model_name}" in output

    expected_messages = [
        "[OK] Preprocesamiento modular",
        "[OK] Imputacion de valores ausentes",
        "[OK] Codificacion de variables categoricas",
        "[OK] Semilla reproducible: 42",
        "[OK] Cuatro pipelines construidos",
        "PIPELINE COMPLETADO",
    ]

    for message in expected_messages:
        assert message in output

    assert not (tmp_path / "mlflow.db").exists()
    assert not (tmp_path / "models").exists()
    assert not (tmp_path / "reports").exists()
