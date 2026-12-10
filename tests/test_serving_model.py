"""Independent tests for the academic model service."""

import hashlib
import math

from pathlib import Path
from unittest.mock import Mock
from uuid import UUID

import joblib
import numpy as np
import pandas as pd
import pytest

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.serving import model_service as module

from src.serving.model_service import (
    AcademicModelService,
    ModelUnavailableError,
    InferenceError,
    FEATURES,
    NUMERIC_FEATURES,
)

from src.serving.schemas import (
    PredictionInput,
    BatchPredictionInput,
)


@pytest.fixture
def sample():

    return PredictionInput(
        required_skills_count=3,
        required_hard_skills_count=4,
        required_programming_count=2,
        required_tools_count=2,
        required_experience_years=2,
        contract_type="permanent",
        expertise_count=1,
        job_age_days=15,
    )


@pytest.fixture
def synthetic_pipeline(sample):

    rows = []

    for index in range(12):

        row = sample.model_dump()

        row["job_age_days"] = float(index + 1)

        row["contract_type"] = (
            "permanent"
            if index % 2 == 0
            else "freelance"
        )

        rows.append(row)

    frame = pd.DataFrame(
        rows,
        columns=list(FEATURES),
    )

    preprocessor = ColumnTransformer([
        (
            "numeric",
            "passthrough",
            list(NUMERIC_FEATURES),
        ),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            ["contract_type"],
        ),
    ])

    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        (
            "model",
            RandomForestClassifier(
                n_estimators=5,
                random_state=42,
            ),
        ),
    ])

    pipeline.fit(
        frame,
        np.array([0, 1] * 6),
    )

    return pipeline


@pytest.fixture
def verified_artifact(
    tmp_path,
    monkeypatch,
    synthetic_pipeline,
):

    path = tmp_path / "synthetic_model.joblib"

    joblib.dump(synthetic_pipeline, path)

    digest = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    monkeypatch.setattr(
        module,
        "MODEL_SHA256",
        digest,
    )

    return path


@pytest.fixture
def loaded_service(verified_artifact):

    service = AcademicModelService(
        verified_artifact
    )

    service.load()

    return service


def test_initial_state():

    service = AcademicModelService()

    assert not service.is_loaded


def test_verified_model_loads(verified_artifact):

    service = AcademicModelService(
        verified_artifact
    )

    service.load()

    assert service.is_loaded


def test_repeated_load_is_idempotent(
    loaded_service,
    monkeypatch,
):

    loader = Mock()

    monkeypatch.setattr(
        module.joblib,
        "load",
        loader,
    )

    loaded_service.load()

    loader.assert_not_called()


def test_default_workspace_resolution(
    verified_artifact,
    monkeypatch,
):

    monkeypatch.setattr(
        module,
        "resolve_workspace",
        lambda: verified_artifact.parent,
    )

    monkeypatch.setattr(
        module,
        "MODEL_RELATIVE_PATH",
        Path(verified_artifact.name),
    )

    service = AcademicModelService()

    service.load()

    assert service.is_loaded


def test_missing_model_rejected(
    tmp_path,
    monkeypatch,
):

    loader = Mock()

    monkeypatch.setattr(
        module.joblib,
        "load",
        loader,
    )

    service = AcademicModelService(
        tmp_path / "missing.joblib"
    )

    with pytest.raises(ModelUnavailableError):
        service.load()

    loader.assert_not_called()

    assert not service.is_loaded


def test_tampered_model_rejected_before_deserialization(
    verified_artifact,
    monkeypatch,
):

    with verified_artifact.open("ab") as stream:
        stream.write(b"synthetic-tampering")

    loader = Mock()

    monkeypatch.setattr(
        module.joblib,
        "load",
        loader,
    )

    service = AcademicModelService(
        verified_artifact
    )

    with pytest.raises(
        ModelUnavailableError,
        match="integrity",
    ):
        service.load()

    loader.assert_not_called()

    assert not service.is_loaded


def test_deserialization_error_sanitized(
    verified_artifact,
    monkeypatch,
):

    monkeypatch.setattr(
        module.joblib,
        "load",
        Mock(
            side_effect=RuntimeError(
                "SYNTHETIC_PRIVATE_ERROR"
            )
        ),
    )

    service = AcademicModelService(
        verified_artifact
    )

    with pytest.raises(
        ModelUnavailableError
    ) as error:

        service.load()

    assert "SYNTHETIC" not in str(error.value)

    assert not service.is_loaded


def test_invalid_pipeline_type():

    with pytest.raises(
        ModelUnavailableError,
        match="pipeline",
    ):

        AcademicModelService._validate_model(
            object()
        )


def test_invalid_pipeline_structure():

    pipeline = Pipeline([
        ("classifier", RandomForestClassifier())
    ])

    with pytest.raises(
        ModelUnavailableError,
        match="structure",
    ):

        AcademicModelService._validate_model(
            pipeline
        )


def test_invalid_preprocessor():

    pipeline = Pipeline([
        ("preprocessor", "passthrough"),
        ("model", RandomForestClassifier()),
    ])

    with pytest.raises(
        ModelUnavailableError,
        match="preprocessing",
    ):

        AcademicModelService._validate_model(
            pipeline
        )


def test_invalid_classifier(synthetic_pipeline):

    synthetic_pipeline.set_params(
        model=LogisticRegression()
    )

    with pytest.raises(
        ModelUnavailableError,
        match="classifier",
    ):

        AcademicModelService._validate_model(
            synthetic_pipeline
        )


def test_invalid_feature_contract(
    synthetic_pipeline,
):

    synthetic_pipeline.named_steps[
        "preprocessor"
    ].feature_names_in_ = np.array(
        ["invalid_feature"]
    )

    with pytest.raises(
        ModelUnavailableError,
        match="feature contract",
    ):

        AcademicModelService._validate_model(
            synthetic_pipeline
        )


def test_invalid_class_contract(
    synthetic_pipeline,
):

    synthetic_pipeline.named_steps[
        "model"
    ].classes_ = np.array([1, 2])

    with pytest.raises(
        ModelUnavailableError,
        match="class contract",
    ):

        AcademicModelService._validate_model(
            synthetic_pipeline
        )


def test_frame_feature_order(sample):

    frame = AcademicModelService._build_frame(
        [sample]
    )

    assert tuple(frame.columns) == FEATURES

    assert frame.shape == (1, 8)

    assert all(
        pd.api.types.is_float_dtype(frame[column])
        for column in NUMERIC_FEATURES
    )


def test_nullable_numeric_features(sample):

    record = sample.model_copy(
        update={"required_skills_count": None}
    )

    frame = AcademicModelService._build_frame(
        [record]
    )

    assert pd.isna(
        frame.loc[0, "required_skills_count"]
    )


def test_unloaded_model_rejects_inference(sample):

    service = AcademicModelService()

    with pytest.raises(ModelUnavailableError):
        service.predict(sample)


@pytest.mark.parametrize("size", [0, 101])
def test_invalid_internal_batch_size(sample, size):

    service = AcademicModelService()

    with pytest.raises(
        InferenceError,
        match="batch size",
    ):

        service._infer([sample] * size)


def test_single_prediction(
    loaded_service,
    sample,
):

    response = loaded_service.predict(sample)

    UUID(response.request_id)

    assert response.model_name == module.MODEL_NAME

    assert response.model_sha256 == module.MODEL_SHA256

    assert response.prediction.predicted_class in (0, 1)

    assert math.isclose(
        response.prediction.probability_class_0
        + response.prediction.probability_class_1,
        1.0,
        abs_tol=1e-8,
    )

    assert math.isfinite(response.latency_ms)

    assert response.latency_ms >= 0

    assert response.governance.deployment_decision == "NO-GO"

    assert not response.governance.deployment_approved

    assert not response.governance.automated_hiring_allowed


@pytest.mark.parametrize("size", [1, 10, 100])
def test_batch_prediction(
    loaded_service,
    sample,
    size,
):

    batch = BatchPredictionInput(
        records=[sample] * size
    )

    response = loaded_service.predict_batch(batch)

    assert response.count == size

    assert len(response.predictions) == size

    assert response.governance.deployment_decision == "NO-GO"

    UUID(response.request_id)


def test_single_batch_parity(
    loaded_service,
    sample,
):

    single = loaded_service.predict(sample)

    batch = loaded_service.predict_batch(
        BatchPredictionInput(records=[sample])
    )

    assert single.prediction == batch.predictions[0]

    assert single.request_id != batch.request_id


@pytest.mark.parametrize(
    "classes,probabilities,message",
    [
        (
            [0, 1],
            [[0.8, 0.2]],
            "prediction shape",
        ),
        (
            [0],
            [[1.0]],
            "probability shape",
        ),
        (
            [2],
            [[0.8, 0.2]],
            "predicted class",
        ),
        (
            [0],
            [[float("nan"), 0.2]],
            "Non-finite",
        ),
        (
            [0],
            [[float("inf"), 0.2]],
            "Non-finite",
        ),
        (
            [0],
            [[1.1, -0.1]],
            "outside valid range",
        ),
        (
            [0],
            [[0.8, 0.8]],
            "Inconsistent probabilities",
        ),
        (
            [1],
            [[0.8, 0.2]],
            "Inconsistent predicted classes",
        ),
    ],
)
def test_invalid_model_outputs(
    sample,
    classes,
    probabilities,
    message,
):

    service = AcademicModelService()

    service._model = Mock()

    service._model.predict.return_value = np.array(
        classes
    )

    service._model.predict_proba.return_value = np.array(
        probabilities
    )

    with pytest.raises(
        InferenceError,
        match=message,
    ):

        service.predict(sample)


def test_unexpected_inference_error_sanitized(sample):

    service = AcademicModelService()

    service._model = Mock()

    service._model.predict.side_effect = RuntimeError(
        "SYNTHETIC_PRIVATE_ERROR"
    )

    with pytest.raises(
        InferenceError
    ) as error:

        service.predict(sample)

    assert "SYNTHETIC" not in str(error.value)


@pytest.mark.parametrize(
    "end_time",
    [0.0, float("nan"), float("inf")],
)
def test_invalid_latency_rejected(
    loaded_service,
    sample,
    monkeypatch,
    end_time,
):

    clock = Mock(
        side_effect=[1.0, end_time]
    )

    monkeypatch.setattr(
        module,
        "time",
        Mock(perf_counter=clock),
    )

    with pytest.raises(
        InferenceError,
        match="latency",
    ):

        loaded_service.predict(sample)
