"""Regression tests for monitoring data quality."""

import json

import pytest

from src.monitoring.event_store import sanitize_event

from src.monitoring.operational_metrics import (
    load_events,
    build_operational_report,
)

from src.monitoring.alerts import build_alert_report


def make_event(timestamp=None):

    event = sanitize_event({
        "operation": "analyze_job",
        "model": "gemini-3.5-flash",
        "attempt": 1,
        "status": "success",
        "latency_ms": 1000,
        "fallback": False,
        "error_code": None,
    })

    if timestamp is not None:
        event["timestamp_utc"] = timestamp

    return event


def encode_event(event):

    return (
        json.dumps(event) + "\n"
    ).encode("utf-8")


def stable_historical_report():

    comparison = {
        "drift_share": 0.0,
        "target_distribution": {
            "absolute_change": 0.0,
        },
        "missingness_alerts": [],
        "insufficient_features": [],
    }

    return {
        "comparisons": {
            "train_vs_validation": comparison,
            "train_vs_test": comparison,
        },
    }


def test_invalid_utf8_does_not_stop_reader(tmp_path):

    path = tmp_path / "operations.jsonl"

    path.write_bytes(
        encode_event(make_event())
        + b"\xff\xfe\n"
        + encode_event(make_event())
    )

    result = load_events(path)

    assert len(result["events"]) == 2
    assert result["invalid_lines"] == 1
    assert result["files_read"] == 1


def test_timestamp_microsecond_order(tmp_path):

    path = tmp_path / "operations.jsonl"

    earlier = make_event(
        "2026-12-10T00:00:00+00:00"
    )

    later = make_event(
        "2026-12-10T00:00:00.100000+00:00"
    )

    path.write_bytes(
        encode_event(later)
        + encode_event(earlier)
    )

    result = load_events(path)

    assert result["events"][0]["timestamp_utc"] == (
        earlier["timestamp_utc"]
    )

    assert result["events"][1]["timestamp_utc"] == (
        later["timestamp_utc"]
    )


def test_rotated_file_with_invalid_encoding(tmp_path):

    path = tmp_path / "operations.jsonl"

    rotated = tmp_path / "operations.jsonl.1"

    rotated.write_bytes(
        encode_event(make_event())
        + b"\xff\n"
    )

    path.write_bytes(
        encode_event(make_event())
    )

    result = load_events(path)

    assert len(result["events"]) == 2
    assert result["invalid_lines"] == 1
    assert result["files_read"] == 2


def test_malformed_records_generate_alert(tmp_path):

    path = tmp_path / "operations.jsonl"

    path.write_bytes(
        b"".join(
            encode_event(make_event())
            for _ in range(25)
        )
        + b"INVALID_JSON\n"
    )

    operational = build_operational_report(path)

    report = build_alert_report(
        operational,
        stable_historical_report(),
    )

    assert report["status"] == "warning"
    assert report["data_complete"] is False
    assert report["alert_count"] == 1

    assert report["alerts"][0]["code"] == (
        "INVALID_OPERATIONAL_RECORDS"
    )

    assert report["alerts"][0]["observed_value"] == 1

    assert report["deployment_approved"] is False


def test_only_invalid_records(tmp_path):

    path = tmp_path / "operations.jsonl"

    path.write_bytes(b"\xff\nINVALID_JSON\n")

    operational = build_operational_report(path)

    report = build_alert_report(
        operational,
        stable_historical_report(),
    )

    assert operational["data_available"] is False
    assert operational["invalid_lines"] == 2

    assert report["status"] == "warning"
    assert report["data_complete"] is False

    assert report["operational"]["total_attempts"] == 0

    assert report["alerts"][0]["observed_value"] == 2


@pytest.mark.parametrize(
    "invalid_lines",
    [-1, True, 1.5, None],
)
def test_invalid_record_count(
    tmp_path,
    invalid_lines,
):

    operational = build_operational_report(
        tmp_path / "missing.jsonl"
    )

    operational["invalid_lines"] = invalid_lines

    with pytest.raises(ValueError):

        build_alert_report(
            operational,
            stable_historical_report(),
        )


def test_clean_records_do_not_generate_quality_alert(
    tmp_path,
):

    path = tmp_path / "operations.jsonl"

    path.write_bytes(
        b"".join(
            encode_event(make_event())
            for _ in range(25)
        )
    )

    operational = build_operational_report(path)

    report = build_alert_report(
        operational,
        stable_historical_report(),
    )

    assert report["status"] == "healthy"
    assert report["data_complete"] is True
    assert report["alerts"] == []
