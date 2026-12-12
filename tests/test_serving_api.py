"""Independent HTTP contract tests for academic serving."""

import json

from unittest.mock import Mock
from uuid import UUID, uuid4

import pytest

from fastapi.testclient import TestClient

from src.serving.api import create_app

from src.serving.model_service import (
    AcademicModelService,
    ModelUnavailableError,
    InferenceError,
    MODEL_NAME,
    MODEL_SHA256,
    FEATURES,
)

from src.serving.schemas import (
    PredictionResult,
    PredictionResponse,
    BatchPredictionResponse,
    GovernanceMetadata,
)

from src.serving.telemetry import InferenceTelemetry


@pytest.fixture
def sample():

    return {
        "required_skills_count": 3,
        "required_hard_skills_count": 4,
        "required_programming_count": 2,
        "required_tools_count": 2,
        "required_experience_years": 2,
        "contract_type": "permanent",
        "expertise_count": 1,
        "job_age_days": 15,
    }


@pytest.fixture
def service():

    model = Mock(spec=AcademicModelService)

    model.is_loaded = True

    prediction = PredictionResult(
        predicted_class=0,
        probability_class_0=0.8,
        probability_class_1=0.2,
    )

    model.predict.return_value = PredictionResponse(
        request_id=str(uuid4()),
        model_name=MODEL_NAME,
        model_sha256=MODEL_SHA256,
        prediction=prediction,
        latency_ms=1.0,
        governance=GovernanceMetadata(),
    )

    def batch(payload):

        count = len(payload.records)

        return BatchPredictionResponse(
            request_id=str(uuid4()),
            model_name=MODEL_NAME,
            model_sha256=MODEL_SHA256,
            count=count,
            predictions=[prediction] * count,
            latency_ms=2.0,
            governance=GovernanceMetadata(),
        )

    model.predict_batch.side_effect = batch

    return model


@pytest.fixture
def telemetry(tmp_path):

    return InferenceTelemetry(
        tmp_path / "inference.jsonl"
    )


@pytest.fixture
def client(monkeypatch, service, telemetry):

    monkeypatch.setenv(
        "SMARTRECRUIT_ACADEMIC_INFERENCE",
        "1",
    )

    with TestClient(
        create_app(service, telemetry)
    ) as instance:

        yield instance


def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200

    body = response.json()

    assert body["status"] == "ok"

    assert body["academic_inference_enabled"] is True

    assert body["telemetry_enabled"] is True

    assert body["telemetry_write_failures"] == 0


def test_readiness(client):

    response = client.get("/ready")

    assert response.status_code == 200

    assert response.json()["model_loaded"] is True

    assert response.json()["deployment_decision"] == "NO-GO"


def test_model_metadata(client):

    response = client.get("/model/info")

    assert response.status_code == 200

    body = response.json()

    assert body["model_name"] == MODEL_NAME

    assert body["model_sha256"] == MODEL_SHA256

    assert body["features"] == list(FEATURES)

    assert body["classes"] == [0, 1]

    assert body["maximum_batch_size"] == 100

    assert body["synthetic_data_only"] is True

    assert body["governance"]["deployment_approved"] is False


def test_single_prediction(client, sample, service):

    response = client.post(
        "/predict",
        json=sample,
    )

    assert response.status_code == 200

    body = response.json()

    UUID(body["request_id"])

    assert body["prediction"]["predicted_class"] == 0

    assert body["prediction"]["probability_class_0"] == 0.8

    assert body["governance"]["deployment_decision"] == "NO-GO"

    assert body["governance"]["automated_hiring_allowed"] is False

    service.predict.assert_called_once()


@pytest.mark.parametrize("size", [1, 10, 100])
def test_batch_prediction(client, sample, size):

    response = client.post(
        "/predict/batch",
        json={"records": [sample] * size},
    )

    assert response.status_code == 200

    body = response.json()

    assert body["count"] == size

    assert len(body["predictions"]) == size

    assert body["governance"]["deployment_decision"] == "NO-GO"


@pytest.mark.parametrize(
    "endpoint,payload",
    [
        ("/predict", {}),
        ("/predict/batch", {}),
        ("/predict/batch", {"records": []}),
    ],
)
def test_invalid_payload(client, endpoint, payload):

    response = client.post(
        endpoint,
        json=payload,
    )

    assert response.status_code == 422

    assert response.json()["code"] == "VALIDATION_ERROR"


def test_private_input_not_echoed(client, sample):

    response = client.post(
        "/predict",
        json={
            **sample,
            "candidate_name": "SYNTHETIC_PRIVATE_NAME",
            "email": "synthetic@example.invalid",
        },
    )

    assert response.status_code == 422

    assert "SYNTHETIC" not in response.text

    assert "example.invalid" not in response.text

    assert "candidate_name" not in response.text


def test_malformed_json(client):

    response = client.post(
        "/predict",
        content='{"SYNTHETIC_PRIVATE_BODY":',
        headers={"Content-Type": "application/json"},
    )

    assert response.status_code == 422

    assert "SYNTHETIC" not in response.text


def test_oversized_batch(client, sample):

    response = client.post(
        "/predict/batch",
        json={"records": [sample] * 101},
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "value",
    ["", "0", "true", "yes", "production", " 1 "],
)
def test_disabled_mode(
    monkeypatch,
    service,
    telemetry,
    sample,
    value,
):

    monkeypatch.setenv(
        "SMARTRECRUIT_ACADEMIC_INFERENCE",
        value,
    )

    service.is_loaded = False

    with TestClient(
        create_app(service, telemetry)
    ) as instance:

        assert instance.get("/health").json()[
            "academic_inference_enabled"
        ] is False

        assert instance.get("/ready").status_code == 503

        assert instance.get("/model/info").status_code == 200

        for endpoint, payload in (
            ("/predict", sample),
            ("/predict/batch", {"records": [sample]}),
            ("/predict", {}),
            ("/predict/batch", {}),
        ):

            response = instance.post(
                endpoint,
                json=payload,
            )

            assert response.status_code == 403

            assert response.json()["code"] == (
                "ACADEMIC_MODE_DISABLED"
            )

    service.load.assert_not_called()

    service.predict.assert_not_called()

    service.predict_batch.assert_not_called()


def test_missing_activation_variable(
    monkeypatch,
    service,
    telemetry,
):

    monkeypatch.delenv(
        "SMARTRECRUIT_ACADEMIC_INFERENCE",
        raising=False,
    )

    with TestClient(
        create_app(service, telemetry)
    ) as instance:

        assert instance.post(
            "/predict",
            json={},
        ).status_code == 403

    service.load.assert_not_called()


def test_unavailable_model_at_startup(
    monkeypatch,
    service,
    telemetry,
):

    monkeypatch.setenv(
        "SMARTRECRUIT_ACADEMIC_INFERENCE",
        "1",
    )

    service.is_loaded = False

    service.load.side_effect = ModelUnavailableError(
        "SYNTHETIC_PRIVATE_ERROR"
    )

    with TestClient(
        create_app(service, telemetry)
    ) as instance:

        assert instance.get("/health").status_code == 200

        assert instance.get("/ready").status_code == 503

        assert instance.get("/model/info").json()[
            "model_loaded"
        ] is False


@pytest.mark.parametrize(
    "exception,status,code",
    [
        (ModelUnavailableError, 503, "MODEL_UNAVAILABLE"),
        (InferenceError, 500, "INFERENCE_ERROR"),
        (RuntimeError, 500, "INTERNAL_ERROR"),
    ],
)
@pytest.mark.parametrize(
    "endpoint",
    ["/predict", "/predict/batch"],
)
def test_sanitized_service_errors(
    client,
    service,
    sample,
    exception,
    status,
    code,
    endpoint,
):

    error = exception("SYNTHETIC_PRIVATE_ERROR")

    if endpoint == "/predict":

        service.predict.side_effect = error

        payload = sample

    else:

        service.predict_batch.side_effect = error

        payload = {"records": [sample]}

    response = client.post(
        endpoint,
        json=payload,
    )

    assert response.status_code == status

    assert response.json()["code"] == code

    assert "SYNTHETIC" not in response.text


@pytest.mark.parametrize(
    "endpoint",
    [
        "/health",
        "/ready",
        "/model/info",
        "/docs",
        "/redoc",
        "/openapi.json",
    ],
)
def test_public_contract_endpoints(client, endpoint):

    response = client.get(endpoint)

    assert response.status_code == 200

    UUID(response.headers["X-Correlation-ID"])

    assert response.headers["Cache-Control"] == "no-store"


def test_unknown_route(client):

    response = client.get(
        "/private/SYNTHETIC_IDENTIFIER"
    )

    assert response.status_code == 404

    UUID(response.headers["X-Correlation-ID"])


def test_openapi_contract(client):

    schema = client.get("/openapi.json").json()

    assert schema["info"]["version"] == "2.1.0"

    assert set(schema["paths"]) == {
        "/health",
        "/ready",
        "/model/info",
        "/predict",
        "/predict/batch",
    }

    for endpoint in (
        "/predict",
        "/predict/batch",
    ):

        responses = schema["paths"][
            endpoint
        ]["post"]["responses"]

        assert set(responses) == {
            "200",
            "403",
            "422",
            "500",
            "503",
        }

        properties = responses["422"]["content"][
            "application/json"
        ]["schema"]["properties"]

        assert set(properties) == {"detail", "code"}


def test_http_telemetry(
    client,
    sample,
    tmp_path,
):

    responses = [
        client.get("/health"),
        client.post("/predict", json=sample),
        client.post("/predict", json={}),
        client.get("/private/SYNTHETIC_IDENTIFIER"),
    ]

    expected = {
        response.headers["X-Correlation-ID"]:
        response.status_code
        for response in responses
    }

    path = tmp_path / "inference.jsonl"

    raw = path.read_text(encoding="utf-8")

    events = [
        json.loads(line)
        for line in raw.splitlines()
    ]

    assert len(events) == 4

    assert len(expected) == 4

    for event in events:

        assert event["status_code"] == expected[
            event["request_id"]
        ]

        assert event["latency_ms"] >= 0

        assert event["deployment_decision"] == "NO-GO"

    assert "SYNTHETIC" not in raw

    assert "required_skills_count" not in raw

    assert "probability_class_0" not in raw

    assert any(
        event["route"] == "other"
        for event in events
    )


def test_telemetry_shutdown(
    monkeypatch,
    service,
    telemetry,
):

    monkeypatch.setenv(
        "SMARTRECRUIT_ACADEMIC_INFERENCE",
        "1",
    )

    with TestClient(
        create_app(service, telemetry)
    ) as instance:

        assert instance.get("/health").status_code == 200

        assert telemetry._handler is not None

    assert telemetry._handler is None


def test_telemetry_disabled(
    monkeypatch,
    service,
):

    monkeypatch.setenv(
        "SMARTRECRUIT_ACADEMIC_INFERENCE",
        "1",
    )

    monkeypatch.delenv(
        "SMARTRECRUIT_INFERENCE_LOG",
        raising=False,
    )

    with TestClient(create_app(service)) as instance:

        response = instance.get("/health")

        assert response.status_code == 200

        assert response.json()["telemetry_enabled"] is False


def test_prediction_endpoint_bounded_latency(client, sample):
    from time import perf_counter

    maximum_latency_ms = 500.0

    warmup = client.post("/predict", json=sample)
    assert warmup.status_code == 200

    measurements = []

    for _ in range(20):
        started = perf_counter()

        response = client.post("/predict", json=sample)

        elapsed_ms = (perf_counter() - started) * 1000

        assert response.status_code == 200
        assert response.json()["governance"]["deployment_decision"] == "NO-GO"

        measurements.append(elapsed_ms)

    maximum = max(measurements)
    average = sum(measurements) / len(measurements)

    print(f"\nRequests measured: {len(measurements)}")
    print(f"Average latency: {average:.2f} ms")
    print(f"Maximum latency: {maximum:.2f} ms")
    print(f"Latency threshold: {maximum_latency_ms:.2f} ms")

    assert maximum < maximum_latency_ms, (
        f"Endpoint latency exceeded: {maximum:.2f} ms"
    )
