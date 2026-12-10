"""Verified academic inference service."""

import hashlib
import io
import math
import threading
import time

from pathlib import Path
from uuid import uuid4

import joblib
import numpy as np
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier

from src.paths import resolve_workspace

from src.serving.schemas import (
    PredictionInput,
    BatchPredictionInput,
    PredictionResult,
    PredictionResponse,
    BatchPredictionResponse,
    GovernanceMetadata,
)


MODEL_NAME = "SmartRecruit_AI_RandomForest"

MODEL_SHA256 = (
    "a34b785a29fbf41d091685d689a8b917f"
    "555400bd3969b53449d5a1ff3abdcd4"
)

MODEL_RELATIVE_PATH = Path(
    "models/B_random_forest_tuned.joblib"
)

FEATURES = tuple(PredictionInput.model_fields)

NUMERIC_FEATURES = tuple(
    feature
    for feature in FEATURES
    if feature != "contract_type"
)


class ModelUnavailableError(RuntimeError):
    """The verified academic model is unavailable."""


class InferenceError(RuntimeError):
    """Academic inference could not be completed."""


class AcademicModelService:
    """Serve the immutable academic reference model."""

    def __init__(
        self,
        model_path: Path | None = None,
    ):
        self._model_path = model_path
        self._model = None
        self._lock = threading.RLock()

    @property
    def is_loaded(self) -> bool:

        with self._lock:
            return self._model is not None

    def load(self) -> None:
        """Load only the verified original artifact."""

        with self._lock:

            if self._model is not None:
                return

            try:

                path = (
                    self._model_path
                    if self._model_path is not None
                    else resolve_workspace()
                    / MODEL_RELATIVE_PATH
                )

                content = Path(path).read_bytes()

                digest = hashlib.sha256(
                    content
                ).hexdigest()

                if digest != MODEL_SHA256:

                    raise ModelUnavailableError(
                        "Model integrity verification failed."
                    )

                model = joblib.load(
                    io.BytesIO(content)
                )

                self._validate_model(model)

                self._model = model

            except ModelUnavailableError:
                raise

            except Exception:

                raise ModelUnavailableError(
                    "Academic model is unavailable."
                ) from None

    @staticmethod
    def _validate_model(model) -> None:

        if not isinstance(model, Pipeline):

            raise ModelUnavailableError(
                "Invalid model pipeline."
            )

        if list(model.named_steps) != [
            "preprocessor",
            "model",
        ]:

            raise ModelUnavailableError(
                "Invalid pipeline structure."
            )

        if not isinstance(
            model.named_steps["preprocessor"],
            ColumnTransformer,
        ):

            raise ModelUnavailableError(
                "Invalid preprocessing component."
            )

        if not isinstance(
            model.named_steps["model"],
            RandomForestClassifier,
        ):

            raise ModelUnavailableError(
                "Invalid classifier."
            )

        if tuple(model.feature_names_in_) != FEATURES:

            raise ModelUnavailableError(
                "Invalid model feature contract."
            )

        if list(model.classes_) != [0, 1]:

            raise ModelUnavailableError(
                "Invalid model class contract."
            )

    @staticmethod
    def _build_frame(
        records: list[PredictionInput],
    ) -> pd.DataFrame:

        frame = pd.DataFrame(
            [
                record.model_dump()
                for record in records
            ],
            columns=list(FEATURES),
        )

        numeric = list(NUMERIC_FEATURES)

        frame[numeric] = frame[numeric].astype(float)

        return frame

    def _infer(
        self,
        records: list[PredictionInput],
    ) -> tuple[list[PredictionResult], float]:

        if not 1 <= len(records) <= 100:

            raise InferenceError(
                "Invalid inference batch size."
            )

        start = time.perf_counter()

        with self._lock:

            if self._model is None:

                raise ModelUnavailableError(
                    "Academic model is not loaded."
                )

            try:

                frame = self._build_frame(records)

                classes = np.asarray(
                    self._model.predict(frame)
                )

                probabilities = np.asarray(
                    self._model.predict_proba(frame)
                )

                if classes.shape != (len(records),):

                    raise InferenceError(
                        "Invalid prediction shape."
                    )

                if probabilities.shape != (
                    len(records),
                    2,
                ):

                    raise InferenceError(
                        "Invalid probability shape."
                    )

                if not np.isin(
                    classes, [0, 1]
                ).all():

                    raise InferenceError(
                        "Invalid predicted class."
                    )

                if not np.isfinite(
                    probabilities
                ).all():

                    raise InferenceError(
                        "Non-finite probabilities."
                    )

                if (
                    (probabilities < 0).any()
                    or (probabilities > 1).any()
                ):

                    raise InferenceError(
                        "Probability outside valid range."
                    )

                if not np.allclose(
                    probabilities.sum(axis=1),
                    1.0,
                    rtol=0,
                    atol=1e-8,
                ):

                    raise InferenceError(
                        "Inconsistent probabilities."
                    )

                if not np.array_equal(
                    classes,
                    np.argmax(probabilities, axis=1),
                ):

                    raise InferenceError(
                        "Inconsistent predicted classes."
                    )

                results = [

                    PredictionResult(
                        predicted_class=int(label),
                        probability_class_0=float(
                            probability[0]
                        ),
                        probability_class_1=float(
                            probability[1]
                        ),
                    )

                    for label, probability in zip(
                        classes,
                        probabilities,
                        strict=True,
                    )
                ]

            except InferenceError:
                raise

            except Exception:

                raise InferenceError(
                    "Academic inference failed."
                ) from None

        latency_ms = (
            time.perf_counter() - start
        ) * 1000

        if (
            not math.isfinite(latency_ms)
            or latency_ms < 0
        ):

            raise InferenceError(
                "Invalid inference latency."
            )

        return results, latency_ms

    def predict(
        self,
        record: PredictionInput,
    ) -> PredictionResponse:

        results, latency_ms = self._infer(
            [record]
        )

        return PredictionResponse(
            request_id=str(uuid4()),
            model_name=MODEL_NAME,
            model_sha256=MODEL_SHA256,
            prediction=results[0],
            latency_ms=latency_ms,
            governance=GovernanceMetadata(),
        )

    def predict_batch(
        self,
        batch: BatchPredictionInput,
    ) -> BatchPredictionResponse:

        results, latency_ms = self._infer(
            batch.records
        )

        return BatchPredictionResponse(
            request_id=str(uuid4()),
            model_name=MODEL_NAME,
            model_sha256=MODEL_SHA256,
            count=len(results),
            predictions=results,
            latency_ms=latency_ms,
            governance=GovernanceMetadata(),
        )
