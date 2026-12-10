"""Automated tests for operational monitoring metrics."""

import json

import pytest

from src.monitoring.event_store import sanitize_event

from src.monitoring.operational_metrics import (
    build_operational_report,
    latency_summary,
    load_events,
    percentage,
    summarize_events,
)


def make_event(**changes):

    event = {
        "operation": "analyze_job",
        "model": "gemini-3.5-flash",
        "attempt": 1,
        "status": "success",
        "latency_ms": 1000,
        "fallback": False,
        "error_code": None,
        "error_type": None,
    }

    event.update(changes)

    return sanitize_event(event)


def write_events(path, events):

    path.write_text(
        "".join(
            json.dumps(event) + "\n"
            for event in events
        ),
        encoding="utf-8",
    )


def test_percentage():

    assert percentage(25, 100) == 25
    assert percentage(1, 3) == 33.3333


def test_percentage_without_data():

    assert percentage(0, 0) is None


def test_empty_latency():

    result = latency_summary([])

    assert all(
        value is None
        for value in result.values()
    )


def test_single_latency():

    result = latency_summary([1500])

    assert all(
        value == 1500
        for value in result.values()
    )


def test_latency_percentiles():

    values = [
        1000 + index * 100
        for index in range(100)
    ]

    result = latency_summary(values)

    assert result["mean"] == 5950
    assert result["min"] == 1000
    assert result["max"] == 10900
    assert result["p50"] == 5950
    assert result["p95"] == 10405
    assert result["p99"] == 10801


@pytest.mark.parametrize(
    "value",
    [-1, float("nan"), float("inf")],
)
def test_invalid_latency(value):

    with pytest.raises(ValueError):

        latency_summary([value])


def test_empty_summary():

    result = summarize_events([])

    assert result["total_attempts"] == 0
    assert result["success_rate_percent"] is None
    assert result["error_rate_percent"] is None
    assert result["error_codes"] == {}


def test_all_successful():

    result = summarize_events([
        make_event(),
        make_event(),
    ])

    assert result["total_attempts"] == 2
    assert result["successful_attempts"] == 2
    assert result["success_rate_percent"] == 100
    assert result["error_rate_percent"] == 0


def test_all_failed():

    result = summarize_events([
        make_event(
            status="error",
            error_code=503,
        ),
        make_event(
            status="error",
            error_code=429,
        ),
    ])

    assert result["failed_attempts"] == 2
    assert result["error_rate_percent"] == 100
    assert result["success_rate_percent"] == 0

    assert (
        result["successful_latency_ms"]["p95"]
        is None
    )


def test_retry_and_fallback():

    result = summarize_events([
        make_event(),
        make_event(attempt=2),
        make_event(
            model="gemini-3.5-flash-lite",
            fallback=True,
        ),
        make_event(
            attempt=2,
            fallback=True,
        ),
    ])

    assert result["retry_attempts"] == 2
    assert result["fallback_attempts"] == 2
    assert result["retry_rate_percent"] == 50
    assert result["fallback_rate_percent"] == 50


def test_error_code_distribution():

    result = summarize_events([
        make_event(
            status="error",
            error_code=503,
        ),
        make_event(
            status="error",
            error_code=503,
        ),
        make_event(
            status="error",
            error_code=429,
        ),
        make_event(
            status="error",
            error_code=None,
        ),
    ])

    assert result["error_codes"] == {
        "429": 1,
        "503": 2,
        "unknown": 1,
    }


def test_successful_latency_is_separate():

    result = summarize_events([
        make_event(latency_ms=1000),
        make_event(
            status="error",
            latency_ms=9000,
        ),
    ])

    assert result["latency_ms"]["mean"] == 5000

    assert (
        result["successful_latency_ms"]["mean"]
        == 1000
    )


def test_missing_log(tmp_path):

    result = load_events(
        tmp_path / "missing.jsonl"
    )

    assert result["events"] == []
    assert result["files_read"] == 0
    assert result["invalid_lines"] == 0


def test_valid_log(tmp_path):

    path = tmp_path / "operations.jsonl"

    write_events(path, [
        make_event(),
        make_event(),
    ])

    result = load_events(path)

    assert len(result["events"]) == 2
    assert result["files_read"] == 1
    assert result["invalid_lines"] == 0


def test_invalid_json_lines(tmp_path):

    path = tmp_path / "operations.jsonl"

    path.write_text(
        json.dumps(make_event()) + "\n"
        "INVALID JSON\n"
        "[]\n"
        "{}\n"
        "\n",
        encoding="utf-8",
    )

    result = load_events(path)

    assert len(result["events"]) == 1
    assert result["invalid_lines"] == 3


@pytest.mark.parametrize(
    "changes",
    [
        {"schema_version": "invalid"},
        {"event": "invalid"},
        {"timestamp_utc": "invalid"},
        {"timestamp_utc": "2026-01-01T10:00:00"},
        {"status": "invalid"},
        {"attempt": 0},
        {"latency_ms": -1},
    ],
)
def test_invalid_event_schema(tmp_path, changes):

    path = tmp_path / "operations.jsonl"

    event = make_event()

    event.update(changes)

    write_events(path, [event])

    result = load_events(path)

    assert result["events"] == []
    assert result["invalid_lines"] == 1


def test_rotated_logs(tmp_path):

    path = tmp_path / "operations.jsonl"

    for filename in [
        path,
        path.with_name("operations.jsonl.1"),
        path.with_name("operations.jsonl.2"),
        path.with_name("operations.jsonl.3"),
    ]:

        write_events(filename, [make_event()])

    result = load_events(path)

    assert result["files_read"] == 4
    assert len(result["events"]) == 4


def test_exclude_rotated_logs(tmp_path):

    path = tmp_path / "operations.jsonl"

    write_events(path, [make_event()])

    write_events(
        path.with_name("operations.jsonl.1"),
        [make_event()],
    )

    result = load_events(
        path,
        include_rotated=False,
    )

    assert result["files_read"] == 1
    assert len(result["events"]) == 1


def test_timestamp_order_and_normalization(tmp_path):

    path = tmp_path / "operations.jsonl"

    first = make_event()
    second = make_event()

    first["timestamp_utc"] = (
        "2026-01-01T12:00:00+01:00"
    )

    second["timestamp_utc"] = (
        "2026-01-01T10:00:00+00:00"
    )

    write_events(path, [first, second])

    result = load_events(path)

    timestamps = [
        event["timestamp_utc"]
        for event in result["events"]
    ]

    assert timestamps == [
        "2026-01-01T10:00:00+00:00",
        "2026-01-01T11:00:00+00:00",
    ]


def test_report_grouping(tmp_path):

    path = tmp_path / "operations.jsonl"

    write_events(path, [
        make_event(),
        make_event(),
        make_event(
            model="gemini-3.5-flash-lite",
            operation="generate_interview",
            fallback=True,
        ),
    ])

    report = build_operational_report(path)

    assert report["overall"]["total_attempts"] == 3

    assert (
        report["by_model"]
        ["gemini-3.5-flash"]
        ["total_attempts"] == 2
    )

    assert (
        report["by_operation"]
        ["generate_interview"]
        ["total_attempts"] == 1
    )


def test_report_privacy(tmp_path):

    path = tmp_path / "operations.jsonl"

    event = make_event()

    event.update({
        "prompt": "PRIVATE_PROMPT",
        "candidate_name": "PRIVATE_NAME",
        "model": "PRIVATE_MODEL",
        "operation": "PRIVATE_OPERATION",
    })

    write_events(path, [event])

    report = build_operational_report(path)

    assert "PRIVATE_" not in json.dumps(report)
    assert report["raw_events_included"] is False
    assert report["personal_data_included"] is False
    assert report["deployment_approved"] is False

    assert "other" in report["by_model"]
    assert "other" in report["by_operation"]


def test_empty_report(tmp_path):

    report = build_operational_report(
        tmp_path / "missing.jsonl"
    )

    assert report["data_available"] is False
    assert report["period_start_utc"] is None
    assert report["period_end_utc"] is None
    assert report["by_model"] == {}
    assert report["by_operation"] == {}


def test_report_with_only_invalid_data(tmp_path):

    path = tmp_path / "operations.jsonl"

    path.write_text(
        "INVALID JSON\n",
        encoding="utf-8",
    )

    report = build_operational_report(path)

    assert report["data_available"] is False
    assert report["invalid_lines"] == 1
    assert report["files_read"] == 1


def test_report_is_json_serializable(tmp_path):

    path = tmp_path / "operations.jsonl"

    write_events(path, [make_event()])

    report = build_operational_report(path)

    encoded = json.dumps(
        report,
        allow_nan=False,
    )

    assert json.loads(encoded) == report
