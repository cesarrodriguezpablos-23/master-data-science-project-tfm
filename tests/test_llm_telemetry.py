"""Deterministic tests for LLM telemetry and prompt versioning."""

import json
from types import SimpleNamespace

import pytest

from src.recruitment.prompts import (
    JOB_ANALYSIS_PROMPT,
    INTERVIEW_PROMPT,
    JOB_EXTRACTION_PROMPT,
    get_prompt_metadata,
    prompt_sha256,
)

from src.recruitment.llm_telemetry import (
    safe_token_count,
    read_rate,
    estimate_cost_usd,
    extract_usage,
    build_prompt_trace,
)

from src.monitoring.event_store import sanitize_event
from src.monitoring.operational_metrics import load_events


MODEL = "gemini-3.5-flash"


@pytest.mark.parametrize(
    "operation,prompt",
    [
        ("analyze_job", JOB_ANALYSIS_PROMPT),
        ("generate_interview", INTERVIEW_PROMPT),
        ("extract_job_description", JOB_EXTRACTION_PROMPT),
    ],
)
def test_prompt_registry(operation, prompt):
    metadata = get_prompt_metadata(operation)

    assert metadata["version"] == "1.0.0"
    assert metadata["sha256"] == prompt_sha256(prompt)
    assert metadata["characters"] == len(prompt)

    trace = build_prompt_trace(operation)

    assert trace["prompt_version"] == metadata["version"]
    assert trace["base_prompt_sha256"] == metadata["sha256"]


def test_metadata_copy():
    metadata = get_prompt_metadata("analyze_job")
    metadata["version"] = "9.9.9"

    assert get_prompt_metadata("analyze_job")["version"] == "1.0.0"


def test_unknown_operation():
    assert build_prompt_trace("unknown") == {
        "prompt_version": None,
        "base_prompt_sha256": None,
    }


@pytest.mark.parametrize("value", [None, -1, True, False, 1.5, "100", []])
def test_invalid_token_counts(value):
    assert safe_token_count(value) is None


@pytest.mark.parametrize("value", [0, 1, 1000])
def test_valid_token_counts(value):
    assert safe_token_count(value) == value


@pytest.mark.parametrize(
    "value",
    ["", "-1", "nan", "inf", "-inf", "invalid"],
)
def test_invalid_rates(monkeypatch, value):
    monkeypatch.setenv("TEST_LLM_RATE", value)
    assert read_rate("TEST_LLM_RATE") is None


@pytest.fixture
def configured_rates(monkeypatch):
    monkeypatch.setenv(
        "GEMINI_FLASH_INPUT_USD_PER_MILLION", "1.0"
    )
    monkeypatch.setenv(
        "GEMINI_FLASH_OUTPUT_USD_PER_MILLION", "2.0"
    )
    monkeypatch.setenv(
        "GEMINI_FLASH_CACHED_USD_PER_MILLION", "0.25"
    )


def test_cost_with_cache(configured_rates):
    assert estimate_cost_usd(
        MODEL, 1000, 500, 200, 100
    ) == pytest.approx(0.002325)


def test_cost_without_cache(configured_rates):
    assert estimate_cost_usd(
        MODEL, 1000, 500, 0, 0
    ) == pytest.approx(0.002)


def test_unknown_model(configured_rates):
    assert estimate_cost_usd(
        "unknown", 100, 100, 0, 0
    ) is None


def test_invalid_cache(configured_rates):
    assert estimate_cost_usd(
        MODEL, 100, 100, 0, 101
    ) is None


def test_missing_tokens(configured_rates):
    assert estimate_cost_usd(
        MODEL, None, 100, 0, 0
    ) is None


def test_missing_input_rate(monkeypatch, configured_rates):
    monkeypatch.delenv(
        "GEMINI_FLASH_INPUT_USD_PER_MILLION"
    )

    assert estimate_cost_usd(
        MODEL, 100, 100, 0, 0
    ) is None


def test_missing_cache_rate(monkeypatch, configured_rates):
    monkeypatch.delenv(
        "GEMINI_FLASH_CACHED_USD_PER_MILLION"
    )

    assert estimate_cost_usd(
        MODEL, 100, 100, 0, 10
    ) is None


def test_usage_metadata(configured_rates):
    response = SimpleNamespace(
        usage_metadata=SimpleNamespace(
            prompt_token_count=1000,
            candidates_token_count=500,
            thoughts_token_count=200,
            cached_content_token_count=100,
            total_token_count=1700,
        )
    )

    result = extract_usage(response, MODEL)

    assert result["usage_available"] is True
    assert result["input_tokens"] == 1000
    assert result["output_tokens"] == 500
    assert result["thinking_tokens"] == 200
    assert result["cached_tokens"] == 100
    assert result["total_tokens"] == 1700
    assert result["estimated_cost_usd"] == pytest.approx(
        0.002325
    )


def test_missing_usage():
    result = extract_usage(object(), MODEL)

    assert result["usage_available"] is False
    assert result["estimated_cost_usd"] is None
    assert result["total_tokens"] is None


def make_event():
    return {
        "event": "llm_request",
        "operation": "analyze_job",
        "model": MODEL,
        "attempt": 1,
        "status": "success",
        "latency_ms": 100.0,
        "error_code": None,
        "error_type": None,
        "fallback": False,
    }


def test_telemetry_privacy():
    event = make_event()

    event.update({
        "request_id": "a" * 32,
        "request_sequence": 1,
        "prompt_version": "1.0.0",
        "base_prompt_sha256": "b" * 64,
        "input_tokens": 100,
        "output_tokens": 50,
        "estimated_cost_usd": 0.001,
        "prompt": "SYNTHETIC_PRIVATE_CONTENT",
        "response": "SYNTHETIC_PRIVATE_CONTENT",
        "api_key": "SYNTHETIC_PRIVATE_CONTENT",  # pragma: allowlist secret
        "cv_text": "SYNTHETIC_PRIVATE_CONTENT",
    })

    result = sanitize_event(event)

    assert result["schema_version"] == "1.1.0"
    assert result["request_id"] == "a" * 32
    assert result["request_sequence"] == 1
    assert result["prompt_version"] == "1.0.0"
    assert result["input_tokens"] == 100
    assert result["output_tokens"] == 50
    assert result["usage_available"] is True
    assert result["estimated_cost_usd"] == 0.001

    assert "SYNTHETIC_PRIVATE_CONTENT" not in json.dumps(result)

    for field in ("prompt", "response", "api_key", "cv_text"):
        assert field not in result


def test_invalid_telemetry():
    event = make_event()

    event.update({
        "request_id": "invalid",
        "request_sequence": -1,
        "prompt_version": "invalid",
        "base_prompt_sha256": "invalid",
        "input_tokens": -100,
        "output_tokens": True,
        "estimated_cost_usd": float("inf"),
    })

    result = sanitize_event(event)

    for field in (
        "request_id",
        "request_sequence",
        "prompt_version",
        "base_prompt_sha256",
        "input_tokens",
        "output_tokens",
        "estimated_cost_usd",
    ):
        assert result[field] is None

    assert result["usage_available"] is False


def test_mixed_schema_versions(tmp_path):
    current = sanitize_event(make_event())

    legacy = dict(current)
    legacy["schema_version"] = "1.0.0"

    unknown = dict(current)
    unknown["schema_version"] = "99.0.0"

    path = tmp_path / "operations.jsonl"

    path.write_text(
        "".join(
            json.dumps(event) + "\n"
            for event in (legacy, current, unknown)
        ),
        encoding="utf-8",
    )

    result = load_events(path)

    assert len(result["events"]) == 2



def test_cost_overflow(configured_rates):
    assert estimate_cost_usd(
        MODEL, 10**400, 100, 0, 0
    ) is None


def test_nonfinite_cost(monkeypatch, configured_rates):
    monkeypatch.setenv(
        "GEMINI_FLASH_INPUT_USD_PER_MILLION",
        "1e308",
    )

    assert estimate_cost_usd(
        MODEL, 1000, 100, 0, 0
    ) is None


def test_request_trace_across_fallback(
    monkeypatch, configured_rates
):
    from unittest.mock import Mock

    import httpx

    from src.recruitment import llm_client

    events = []

    monkeypatch.setattr(
        llm_client,
        "record_event",
        lambda event: events.append(sanitize_event(event)),
    )

    monkeypatch.setenv(
        "GEMINI_FALLBACK_MODEL",
        "gemini-3.5-flash-lite",
    )

    response = SimpleNamespace(
        usage_metadata=SimpleNamespace(
            prompt_token_count=1000,
            candidates_token_count=500,
            thoughts_token_count=0,
            cached_content_token_count=0,
            total_token_count=1500,
        )
    )

    client = Mock()

    client.models.generate_content.side_effect = [
        httpx.ReadTimeout("Synthetic timeout"),
        httpx.ReadTimeout("Synthetic timeout"),
        response,
    ]

    result = llm_client.generate_content(
        client,
        model=MODEL,
        contents="SYNTHETIC_JOB_DESCRIPTION",
        config=None,
        operation="analyze_job",
        max_attempts=2,
        base_delay=0,
    )

    assert result is response
    assert len(events) == 3

    assert len({
        event["request_id"] for event in events
    }) == 1

    assert events[0]["request_id"] is not None

    assert [
        event["request_sequence"] for event in events
    ] == [1, 2, 3]

    assert [
        event["status"] for event in events
    ] == ["error", "error", "success"]

    assert [
        event["fallback"] for event in events
    ] == [False, False, True]

    assert all(
        event["prompt_version"] == "1.0.0"
        for event in events
    )

    assert all(
        event["base_prompt_sha256"]
        == prompt_sha256(JOB_ANALYSIS_PROMPT)
        for event in events
    )

    assert events[0]["usage_available"] is False
    assert events[1]["usage_available"] is False
    assert events[2]["usage_available"] is True
    assert events[2]["total_tokens"] == 1500

    assert "SYNTHETIC_JOB_DESCRIPTION" not in json.dumps(events)
