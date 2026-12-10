"""Independent tests for academic inference telemetry."""

import json
import logging

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from unittest.mock import Mock
from uuid import UUID, uuid4

import pytest

from src.serving.telemetry import (
    InferenceTelemetry,
    StrictRotatingHandler,
    sanitize_event,
    ALLOWED_ROUTES,
    ALLOWED_METHODS,
)


@pytest.fixture
def event():

    return {
        "request_id": str(uuid4()),
        "route": "/predict",
        "method": "POST",
        "status_code": 200,
        "latency_ms": 12.34567,
    }


@pytest.fixture
def store(tmp_path):

    telemetry = InferenceTelemetry(
        tmp_path / "inference.jsonl"
    )

    yield telemetry

    telemetry.close()


def test_valid_event(event):

    result = sanitize_event(event)

    assert result["schema_version"] == "1.0.0"

    assert result["event"] == "inference_http_request"

    assert result["request_id"] == event["request_id"]

    UUID(result["request_id"])

    timestamp = datetime.fromisoformat(
        result["timestamp_utc"]
    )

    assert timestamp.tzinfo is not None

    assert result["route"] == "/predict"

    assert result["method"] == "POST"

    assert result["status_code"] == 200

    assert result["status"] == "success"

    assert result["latency_ms"] == 12.346

    assert result["deployment_decision"] == "NO-GO"


def test_event_field_allowlist(event):

    event.update({
        "candidate_name": "SYNTHETIC_PRIVATE_NAME",
        "email": "synthetic@example.invalid",
        "payload": {"private": "SYNTHETIC"},
        "prediction": 1,
        "probability": 0.95,
        "authorization": "SYNTHETIC_TOKEN",
    })

    result = sanitize_event(event)

    assert set(result) == {
        "schema_version",
        "timestamp_utc",
        "event",
        "request_id",
        "route",
        "method",
        "status_code",
        "status",
        "latency_ms",
        "deployment_decision",
    }

    serialized = json.dumps(result)

    assert "SYNTHETIC" not in serialized

    assert "example.invalid" not in serialized


@pytest.mark.parametrize(
    "route",
    sorted(ALLOWED_ROUTES),
)
def test_allowed_routes(event, route):

    event["route"] = route

    assert sanitize_event(event)["route"] == route


@pytest.mark.parametrize(
    "route",
    [
        "/private/SYNTHETIC",
        "/predict?token=SYNTHETIC",
        None,
        123,
        ["invalid"],
    ],
)
def test_unknown_routes_sanitized(event, route):

    event["route"] = route

    assert sanitize_event(event)["route"] == "other"


@pytest.mark.parametrize(
    "method",
    sorted(ALLOWED_METHODS),
)
def test_allowed_methods(event, method):

    event["method"] = method

    assert sanitize_event(event)["method"] == method


@pytest.mark.parametrize(
    "method",
    ["SYNTHETIC", None, 123, ["invalid"]],
)
def test_unknown_methods_sanitized(event, method):

    event["method"] = method

    assert sanitize_event(event)["method"] == "other"


@pytest.mark.parametrize(
    "status,expected",
    [
        (100, "error"),
        (200, "success"),
        (201, "success"),
        (299, "success"),
        (301, "success"),
        (399, "success"),
        (400, "error"),
        (403, "error"),
        (422, "error"),
        (500, "error"),
        (503, "error"),
        (599, "error"),
    ],
)
def test_http_status_classification(
    event,
    status,
    expected,
):

    event["status_code"] = status

    assert sanitize_event(event)["status"] == expected


@pytest.mark.parametrize(
    "status",
    [99, 600, True, 200.0, "200", None],
)
def test_invalid_http_status(event, status):

    event["status_code"] = status

    with pytest.raises(ValueError):
        sanitize_event(event)


@pytest.mark.parametrize(
    "latency",
    [
        -1,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        "10",
        None,
    ],
)
def test_invalid_latency(event, latency):

    event["latency_ms"] = latency

    with pytest.raises(ValueError):
        sanitize_event(event)


@pytest.mark.parametrize("latency", [0, 1, 1.5])
def test_valid_latency(event, latency):

    event["latency_ms"] = latency

    assert sanitize_event(event)["latency_ms"] == latency


@pytest.mark.parametrize(
    "request_id",
    ["invalid", "", None, 123],
)
def test_invalid_request_id(event, request_id):

    event["request_id"] = request_id

    with pytest.raises(ValueError):
        sanitize_event(event)


def test_missing_request_id(event):

    del event["request_id"]

    with pytest.raises(KeyError):
        sanitize_event(event)


@pytest.mark.parametrize(
    "size",
    [0, 1023, True, 1024.0, "1024"],
)
def test_invalid_rotation_size(size):

    with pytest.raises(ValueError):
        InferenceTelemetry(max_bytes=size)


@pytest.mark.parametrize(
    "count",
    [0, -1, True, 1.0, "1"],
)
def test_invalid_backup_count(count):

    with pytest.raises(ValueError):
        InferenceTelemetry(backup_count=count)


def test_disabled_telemetry(monkeypatch, event):

    monkeypatch.delenv(
        "SMARTRECRUIT_INFERENCE_LOG",
        raising=False,
    )

    telemetry = InferenceTelemetry()

    assert telemetry.enabled is False

    assert telemetry.record(event) is False

    assert telemetry.write_failures == 0

    telemetry.close()


def test_environment_configuration(
    monkeypatch,
    tmp_path,
    event,
):

    path = tmp_path / "configured.jsonl"

    monkeypatch.setenv(
        "SMARTRECRUIT_INFERENCE_LOG",
        str(path),
    )

    telemetry = InferenceTelemetry()

    try:

        assert telemetry.enabled is True

        assert telemetry.record(event) is True

        assert path.exists()

    finally:

        telemetry.close()


def test_explicit_path_has_priority(
    monkeypatch,
    tmp_path,
    event,
):

    configured = tmp_path / "configured.jsonl"

    explicit = tmp_path / "explicit.jsonl"

    monkeypatch.setenv(
        "SMARTRECRUIT_INFERENCE_LOG",
        str(configured),
    )

    telemetry = InferenceTelemetry(explicit)

    try:

        assert telemetry.record(event) is True

        assert explicit.exists()

        assert not configured.exists()

    finally:

        telemetry.close()


def test_event_persistence(store, event, tmp_path):

    assert store.record(event) is True

    path = tmp_path / "inference.jsonl"

    assert path.exists()

    result = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert result["request_id"] == event["request_id"]

    assert store.write_failures == 0


def test_private_content_not_persisted(
    store,
    event,
    tmp_path,
):

    event["payload"] = "SYNTHETIC_PRIVATE_BODY"

    event["route"] = "/private/SYNTHETIC_IDENTIFIER"

    assert store.record(event) is True

    raw = (
        tmp_path / "inference.jsonl"
    ).read_text(encoding="utf-8")

    assert "SYNTHETIC" not in raw

    assert "payload" not in raw

    assert json.loads(raw)["route"] == "other"


def test_multiple_events(store, event, tmp_path):

    expected = set()

    for _ in range(10):

        request_id = str(uuid4())

        expected.add(request_id)

        assert store.record({
            **event,
            "request_id": request_id,
        }) is True

    path = tmp_path / "inference.jsonl"

    events = [
        json.loads(line)
        for line in path.read_text(
            encoding="utf-8"
        ).splitlines()
    ]

    assert len(events) == 10

    assert {
        item["request_id"]
        for item in events
    } == expected


def test_invalid_event_not_persisted(
    store,
    event,
    tmp_path,
):

    event["status_code"] = 999

    assert store.record(event) is False

    assert store.write_failures == 1

    assert not (
        tmp_path / "inference.jsonl"
    ).exists()


def test_open_failure_sanitized(
    store,
    event,
    monkeypatch,
    caplog,
):

    monkeypatch.setattr(
        store,
        "_open",
        Mock(
            side_effect=OSError(
                "SYNTHETIC_PRIVATE_PATH"
            )
        ),
    )

    with caplog.at_level(logging.WARNING):

        assert store.record(event) is False

    assert store.write_failures == 1

    assert "SYNTHETIC" not in caplog.text

    assert "event not persisted" in caplog.text


def test_write_failure_sanitized(
    store,
    event,
    monkeypatch,
    caplog,
):

    assert store.record(event) is True

    monkeypatch.setattr(
        store._handler,
        "handle",
        Mock(
            side_effect=OSError(
                "SYNTHETIC_PRIVATE_ERROR"
            )
        ),
    )

    with caplog.at_level(logging.WARNING):

        assert store.record(event) is False

        assert store.record(event) is False

    assert store.write_failures == 2

    assert "SYNTHETIC" not in caplog.text


def test_strict_handler_propagates_error(
    tmp_path,
):

    handler = StrictRotatingHandler(
        tmp_path / "strict.jsonl",
        delay=True,
    )

    try:

        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="",
            lineno=0,
            msg="synthetic",
            args=(),
            exc_info=None,
        )

        with pytest.raises(
            OSError,
            match="Telemetry write failed",
        ):

            handler.handleError(record)

    finally:

        handler.close()


def test_rotation_and_retention(tmp_path, event):

    path = tmp_path / "rotation.jsonl"

    telemetry = InferenceTelemetry(
        path,
        max_bytes=1024,
        backup_count=2,
    )

    try:

        for _ in range(30):

            assert telemetry.record({
                **event,
                "request_id": str(uuid4()),
            }) is True

    finally:

        telemetry.close()

    assert path.exists()

    assert (tmp_path / "rotation.jsonl.1").exists()

    assert (tmp_path / "rotation.jsonl.2").exists()

    assert not (tmp_path / "rotation.jsonl.3").exists()

    files = list(
        tmp_path.glob("rotation.jsonl*")
    )

    assert len(files) == 3

    for file in files:

        assert file.stat().st_size <= 1024

        for line in file.read_text(
            encoding="utf-8"
        ).splitlines():

            result = json.loads(line)

            UUID(result["request_id"])

            assert result["deployment_decision"] == "NO-GO"


def test_concurrent_event_persistence(
    store,
    event,
    tmp_path,
):

    records = [
        {
            **event,
            "request_id": str(uuid4()),
        }
        for _ in range(100)
    ]

    with ThreadPoolExecutor(
        max_workers=8
    ) as executor:

        results = list(
            executor.map(store.record, records)
        )

    assert all(results)

    path = tmp_path / "inference.jsonl"

    persisted = [
        json.loads(line)
        for line in path.read_text(
            encoding="utf-8"
        ).splitlines()
    ]

    assert len(persisted) == 100

    assert {
        item["request_id"]
        for item in persisted
    } == {
        item["request_id"]
        for item in records
    }

    assert store.write_failures == 0


def test_close_is_idempotent(store, event):

    assert store.record(event) is True

    assert store._handler is not None

    store.close()

    assert store._handler is None

    store.close()

    assert store._handler is None


def test_record_after_close(store, event, tmp_path):

    assert store.record(event) is True

    store.close()

    assert store.record({
        **event,
        "request_id": str(uuid4()),
    }) is True

    path = tmp_path / "inference.jsonl"

    assert len(
        path.read_text(
            encoding="utf-8"
        ).splitlines()
    ) == 2
