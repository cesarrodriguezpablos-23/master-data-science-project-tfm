"""Tests for Gemini resilience and operational logging."""

import json
import logging
from unittest.mock import Mock

import pytest
from google.genai import errors

from src.recruitment.llm_client import (
    DEFAULT_PRIMARY_MODEL,
    DEFAULT_FALLBACK_MODEL,
    generate_content,
)


@pytest.fixture(autouse=True)
def configure_fallback(monkeypatch):
    monkeypatch.setenv(
        "GEMINI_FALLBACK_MODEL",
        DEFAULT_FALLBACK_MODEL,
    )


def api_error(code):
    error_class = (
        errors.ServerError
        if code >= 500
        else errors.ClientError
    )

    return error_class(
        code,
        {
            "error": {
                "code": code,
                "message": "Simulated API error",
            }
        },
    )


def execute(client, **kwargs):
    options = {
        "model": DEFAULT_PRIMARY_MODEL,
        "contents": "PRIVATE_TEST_PROMPT",
        "config": {},
        "operation": "test_operation",
        "max_attempts": 2,
        "base_delay": 0,
    }

    options.update(kwargs)

    return generate_content(client, **options)


def called_models(client):
    return [
        call.kwargs["model"]
        for call in client.models.generate_content.call_args_list
    ]


def test_primary_success():
    client = Mock()

    result = execute(client)

    assert result is client.models.generate_content.return_value
    assert called_models(client) == [
        DEFAULT_PRIMARY_MODEL
    ]


def test_retry_recovers_from_503():
    client = Mock()
    response = Mock()

    client.models.generate_content.side_effect = [
        api_error(503),
        response,
    ]

    assert execute(client) is response

    assert called_models(client) == [
        DEFAULT_PRIMARY_MODEL,
        DEFAULT_PRIMARY_MODEL,
    ]


def test_fallback_after_503():
    client = Mock()
    response = Mock()

    client.models.generate_content.side_effect = [
        api_error(503),
        api_error(503),
        response,
    ]

    assert execute(client) is response

    assert called_models(client) == [
        DEFAULT_PRIMARY_MODEL,
        DEFAULT_PRIMARY_MODEL,
        DEFAULT_FALLBACK_MODEL,
    ]


def test_fallback_after_404():
    client = Mock()
    response = Mock()

    client.models.generate_content.side_effect = [
        api_error(404),
        response,
    ]

    assert execute(client) is response

    assert called_models(client) == [
        DEFAULT_PRIMARY_MODEL,
        DEFAULT_FALLBACK_MODEL,
    ]


@pytest.mark.parametrize("code", [400, 401, 403])
def test_permanent_error_is_not_retried(code):
    client = Mock()

    client.models.generate_content.side_effect = api_error(code)

    with pytest.raises(errors.APIError) as exc:
        execute(client)

    assert exc.value.code == code
    assert client.models.generate_content.call_count == 1


def test_both_models_unavailable():
    client = Mock()

    client.models.generate_content.side_effect = api_error(503)

    with pytest.raises(errors.APIError) as exc:
        execute(client)

    assert exc.value.code == 503

    assert called_models(client) == [
        DEFAULT_PRIMARY_MODEL,
        DEFAULT_PRIMARY_MODEL,
        DEFAULT_FALLBACK_MODEL,
        DEFAULT_FALLBACK_MODEL,
    ]


def test_duplicate_models_are_not_repeated(monkeypatch):
    monkeypatch.setenv(
        "GEMINI_FALLBACK_MODEL",
        DEFAULT_PRIMARY_MODEL,
    )

    client = Mock()

    client.models.generate_content.side_effect = api_error(503)

    with pytest.raises(errors.APIError):
        execute(client)

    assert client.models.generate_content.call_count == 2


def test_exponential_backoff(monkeypatch):
    client = Mock()
    sleep = Mock()

    monkeypatch.setattr(
        "src.recruitment.llm_client.time.sleep",
        sleep,
    )

    client.models.generate_content.side_effect = [
        api_error(503),
        api_error(503),
        Mock(),
    ]

    execute(
        client,
        max_attempts=3,
        base_delay=1,
    )

    assert [
        call.args[0]
        for call in sleep.call_args_list
    ] == [1, 2]


def test_structured_logging_preserves_privacy(caplog):
    client = Mock()

    client.models.generate_content.side_effect = [
        api_error(503),
        Mock(),
    ]

    logger = logging.getLogger(
        "src.recruitment.llm_client"
    )

    logger.addHandler(caplog.handler)

    try:
        with caplog.at_level(
            logging.INFO,
            logger="src.recruitment.llm_client",
        ):
            execute(client)
    finally:
        logger.removeHandler(caplog.handler)

    events = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == "src.recruitment.llm_client"
    ]

    assert len(events) == 2
    assert events[0]["status"] == "error"
    assert events[0]["error_code"] == 503
    assert events[0]["error_type"] == "ServerError"
    assert events[1]["error_type"] is None
    assert events[1]["status"] == "success"

    assert all(
        event["latency_ms"] >= 0
        for event in events
    )

    assert "PRIVATE_TEST_PROMPT" not in caplog.text
    assert "Simulated API error" not in caplog.text


@pytest.mark.parametrize(
    "options",
    [
        {"max_attempts": 0},
        {"base_delay": -1},
    ],
)
def test_invalid_configuration(options):
    client = Mock()

    with pytest.raises(ValueError):
        execute(client, **options)

    client.models.generate_content.assert_not_called()


def test_sdk_http_configuration():
    from src.recruitment.llm_client import build_http_options

    options = build_http_options()

    assert options.timeout == 60000
    assert options.retry_options.attempts == 1


def test_request_budget_limit():
    from src.recruitment.llm_client import RequestBudget

    budget = RequestBudget(limit=2)

    budget.consume()
    budget.consume()

    assert budget.used == 2

    with pytest.raises(RuntimeError, match="budget exhausted"):
        budget.consume()

    assert budget.used == 2


def test_request_budget_shared_between_calls():
    from src.recruitment.llm_client import RequestBudget

    client = Mock()
    budget = RequestBudget(limit=2)

    execute(client, budget=budget)
    execute(client, budget=budget)

    with pytest.raises(RuntimeError, match="budget exhausted"):
        execute(client, budget=budget)

    assert client.models.generate_content.call_count == 2
    assert budget.used == 2


def test_invalid_request_budget():
    from src.recruitment.llm_client import RequestBudget

    with pytest.raises(ValueError):
        RequestBudget(limit=0)


@pytest.mark.parametrize("error_type", [
    "timeout",
    "connection",
])
def test_transport_error_recovery(error_type):
    import httpx

    client = Mock()

    error = (
        httpx.ReadTimeout("Simulated timeout")
        if error_type == "timeout"
        else httpx.ConnectError("Simulated connection failure")
    )

    expected = object()

    client.models.generate_content.side_effect = [
        error,
        expected,
    ]

    assert execute(client) is expected
    assert client.models.generate_content.call_count == 2


def test_transport_error_fallback():
    import httpx

    client = Mock()
    expected = object()

    client.models.generate_content.side_effect = [
        httpx.ConnectError("Connection failure"),
        httpx.ConnectError("Connection failure"),
        expected,
    ]

    assert execute(client) is expected

    assert called_models(client) == [
        "gemini-3.5-flash",
        "gemini-3.5-flash",
        "gemini-3.5-flash-lite",
    ]


def test_budget_limits_provider_failures():
    from src.recruitment.llm_client import RequestBudget

    client = Mock()
    budget = RequestBudget(limit=3)

    client.models.generate_content.side_effect = api_error(503)

    with pytest.raises(RuntimeError, match="budget exhausted"):
        execute(client, budget=budget)

    assert client.models.generate_content.call_count == 3
    assert budget.used == 3


def test_logging_does_not_propagate():
    logger = logging.getLogger(
        "src.recruitment.llm_client"
    )

    assert logger.propagate is False

    handlers = [
        handler
        for handler in logger.handlers
        if getattr(handler, "smartrecruit_llm", False)
    ]

    assert len(handlers) == 1


def test_transport_logging_preserves_privacy(caplog):
    import httpx

    client = Mock()

    client.models.generate_content.side_effect = [
        httpx.ReadTimeout("PRIVATE_TRANSPORT_ERROR"),
        Mock(),
    ]

    logger = logging.getLogger(
        "src.recruitment.llm_client"
    )

    logger.addHandler(caplog.handler)

    try:
        execute(client)
    finally:
        logger.removeHandler(caplog.handler)

    events = [
        json.loads(record.getMessage())
        for record in caplog.records
        if record.name == logger.name
    ]

    assert len(events) == 2
    assert events[0]["error_code"] == 408
    assert events[0]["error_type"] == "ReadTimeout"
    assert events[1]["status"] == "success"
    assert "PRIVATE_TRANSPORT_ERROR" not in caplog.text
    assert "PRIVATE_TEST_PROMPT" not in caplog.text


def test_job_analyzer_global_request_budget(monkeypatch):
    from types import SimpleNamespace
    from src.recruitment import job_analyzer
    from src.recruitment import llm_client

    client = Mock()

    client.models.generate_content.side_effect = [
        api_error(503),
        api_error(503),
        SimpleNamespace(text="invalid json"),
        api_error(503),
        api_error(503),
        SimpleNamespace(text="invalid json"),
    ]

    monkeypatch.setattr(
        job_analyzer.genai,
        "Client",
        lambda **kwargs: client,
    )

    monkeypatch.setattr(
        llm_client.time,
        "sleep",
        lambda seconds: None,
    )

    monkeypatch.setenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash",
    )

    monkeypatch.setenv(
        "GEMINI_FALLBACK_MODEL",
        "gemini-3.5-flash-lite",
    )

    with pytest.raises(
        RuntimeError,
        match="budget exhausted",
    ):
        job_analyzer.analyze_job(
            "Oferta ficticia de Data Engineer con Python y SQL.",
            api_key="fake-test-key",
        )

    assert client.models.generate_content.call_count == 6


def test_job_analyzer_validation_attempts_are_bounded(monkeypatch):
    from types import SimpleNamespace
    from src.recruitment import job_analyzer

    client = Mock()

    client.models.generate_content.return_value = (
        SimpleNamespace(text="invalid json")
    )

    monkeypatch.setattr(
        job_analyzer.genai,
        "Client",
        lambda **kwargs: client,
    )

    monkeypatch.setenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash",
    )

    with pytest.raises(
        ValueError,
        match="tres intentos",
    ):
        job_analyzer.analyze_job(
            "Oferta ficticia de Data Engineer con Python y SQL.",
            api_key="fake-test-key",
        )

    assert client.models.generate_content.call_count == 3
