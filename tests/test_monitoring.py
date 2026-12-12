"""Tests for privacy-preserving operational monitoring."""

import json

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from unittest.mock import Mock

import pytest

from src.monitoring import event_store
from src.monitoring.event_store import (
    close_event_store,
    record_event,
    sanitize_event,
)
from src.recruitment import llm_client


@pytest.fixture
def event():

    return {
        "operation": "analyze_job",
        "model": "gemini-3.5-flash",
        "attempt": 1,
        "status": "success",
        "latency_ms": 1250.45,
        "fallback": False,
        "error_code": None,
        "error_type": None,
    }


@pytest.fixture
def log_path(tmp_path, monkeypatch):

    close_event_store()

    path = tmp_path / "operations.jsonl"

    monkeypatch.setenv(
        "SMARTRECRUIT_MONITORING_LOG",
        str(path),
    )

    yield path

    close_event_store()


def test_valid_event(event):

    result = sanitize_event(event)

    assert result["schema_version"] == "1.1.0"
    assert result["event"] == "llm_request"
    assert result["operation"] == "analyze_job"
    assert result["latency_ms"] == 1250.45
    assert result["status"] == "success"


def test_timestamp_is_utc(event):

    result = sanitize_event(event)

    timestamp = datetime.fromisoformat(
        result["timestamp_utc"]
    )

    assert timestamp.utcoffset().total_seconds() == 0


def test_private_fields_are_removed(event):

    event.update({
        "prompt": "PRIVATE_PROMPT",
        "response": "PRIVATE_RESPONSE",
        "candidate_name": "PRIVATE_NAME",
        "api_key": "PRIVATE_KEY",
        "cv_text": "PRIVATE_CV",
        "email": "PRIVATE_EMAIL",
    })

    result = sanitize_event(event)

    assert "PRIVATE_" not in json.dumps(result)

    for field in (
        "prompt",
        "response",
        "candidate_name",
        "api_key",
        "cv_text",
        "email",
    ):
        assert field not in result


def test_unknown_labels_are_sanitized(event):

    event.update({
        "operation": "PRIVATE_OPERATION",
        "model": "PRIVATE_MODEL",
        "error_type": "PRIVATE_ERROR",
    })

    result = sanitize_event(event)

    assert result["operation"] == "other"
    assert result["model"] == "other"
    assert result["error_type"] == "other"

    assert "PRIVATE_" not in json.dumps(result)


@pytest.mark.parametrize(
    "status",
    ["unknown", "", None],
)
def test_invalid_status(event, status):

    event["status"] = status

    with pytest.raises(ValueError):
        sanitize_event(event)


@pytest.mark.parametrize(
    "attempt",
    [0, -1, True, 1.5, "1"],
)
def test_invalid_attempt(event, attempt):

    event["attempt"] = attempt

    with pytest.raises(ValueError):
        sanitize_event(event)


@pytest.mark.parametrize(
    "latency",
    [-1, float("nan"), float("inf"), True, "100"],
)
def test_invalid_latency(event, latency):

    event["latency_ms"] = latency

    with pytest.raises(ValueError):
        sanitize_event(event)


@pytest.mark.parametrize(
    "code",
    [99, 600, True, "503"],
)
def test_invalid_error_code_is_removed(event, code):

    event["error_code"] = code

    assert sanitize_event(event)["error_code"] is None


def test_fallback_event(event):

    event.update({
        "model": "gemini-3.5-flash-lite",
        "fallback": True,
        "attempt": 2,
    })

    result = sanitize_event(event)

    assert result["fallback"] is True
    assert result["attempt"] == 2


def test_error_event(event):

    event.update({
        "status": "error",
        "error_code": 503,
        "error_type": "ServerError",
    })

    result = sanitize_event(event)

    assert result["status"] == "error"
    assert result["error_code"] == 503
    assert result["error_type"] == "ServerError"


def test_monitoring_disabled(event, monkeypatch):

    monkeypatch.delenv(
        "SMARTRECRUIT_MONITORING_LOG",
        raising=False,
    )

    assert record_event(event) is False


def test_jsonl_persistence(event, log_path):

    assert record_event(event) is True
    assert record_event(event) is True

    close_event_store()

    lines = log_path.read_text(
        encoding="utf-8"
    ).splitlines()

    assert len(lines) == 2

    for line in lines:

        result = json.loads(line)

        assert result["status"] == "success"


def test_reopen_preserves_events(event, log_path):

    record_event(event)

    close_event_store()

    record_event(event)

    close_event_store()

    assert len(
        log_path.read_text(
            encoding="utf-8"
        ).splitlines()
    ) == 2


def test_log_rotation(event, log_path):

    record_event(event)

    event_store._HANDLER.maxBytes = 1024

    for _ in range(30):
        record_event(event)

    close_event_store()

    backups = list(
        log_path.parent.glob("operations.jsonl.*")
    )

    assert 1 <= len(backups) <= 3

    for path in [log_path, *backups]:

        for line in path.read_text(
            encoding="utf-8"
        ).splitlines():

            assert json.loads(line)["event"] == "llm_request"


def test_concurrent_writes(event, log_path):

    with ThreadPoolExecutor(max_workers=8) as executor:

        results = list(
            executor.map(
                record_event,
                [event] * 100,
            )
        )

    close_event_store()

    assert all(results)

    lines = log_path.read_text(
        encoding="utf-8"
    ).splitlines()

    assert len(lines) == 100

    assert all(
        json.loads(line)["status"] == "success"
        for line in lines
    )


def test_change_log_destination(
    event,
    log_path,
    monkeypatch,
):

    record_event(event)

    second = log_path.parent / "second.jsonl"

    monkeypatch.setenv(
        "SMARTRECRUIT_MONITORING_LOG",
        str(second),
    )

    record_event(event)

    close_event_store()

    assert log_path.exists()
    assert second.exists()


def test_llm_request_is_persisted(
    log_path,
):

    client = Mock()

    response = Mock()

    client.models.generate_content.return_value = response

    result = llm_client.generate_content(
        client,
        model="gemini-3.5-flash",
        contents="PRIVATE_SYNTHETIC_PROMPT",
        config=None,
        operation="analyze_job",
    )

    close_event_store()

    assert result is response

    raw = log_path.read_text(encoding="utf-8")

    assert "PRIVATE_SYNTHETIC_PROMPT" not in raw

    event = json.loads(raw)

    assert event["status"] == "success"
    assert event["operation"] == "analyze_job"


def test_monitoring_failure_does_not_break_llm(
    monkeypatch,
):

    def failing_store(event):

        raise OSError("PRIVATE_STORAGE_ERROR")

    monkeypatch.setattr(
        llm_client,
        "record_event",
        failing_store,
    )

    client = Mock()

    response = Mock()

    client.models.generate_content.return_value = response

    result = llm_client.generate_content(
        client,
        model="gemini-3.5-flash",
        contents="synthetic",
        config=None,
        operation="analyze_job",
    )

    assert result is response

    assert client.models.generate_content.call_count == 1


def test_console_privacy(monkeypatch):

    captured = []

    monkeypatch.setattr(
        llm_client.logger,
        "log",
        lambda level, message: captured.append(message),
    )

    monkeypatch.setattr(
        llm_client,
        "record_event",
        lambda event: False,
    )

    llm_client._log_event(
        operation="PRIVATE_OPERATION",
        model="PRIVATE_MODEL",
        attempt=1,
        status="error",
        elapsed=0.1,
        error_code=503,
        error_type="PRIVATE_ERROR",
    )

    assert len(captured) == 1

    assert "PRIVATE_" not in captured[0]

    result = json.loads(captured[0])

    assert result["operation"] == "other"
    assert result["model"] == "other"
    assert result["error_type"] == "other"
