"""Independent tests for academic inference metrics."""

import json
import subprocess
import sys

from pathlib import Path
from uuid import uuid4

import pytest

from src.serving.metrics import (
    percentile,
    validate_event,
    load_events,
    summarize_events,
    build_report,
    main,
)

from src.serving.telemetry import sanitize_event


@pytest.fixture
def event():

    return sanitize_event({
        "request_id": str(uuid4()),
        "route": "/predict",
        "method": "POST",
        "status_code": 200,
        "latency_ms": 10.0,
    })


def make_event(status=200, latency=10.0, route="/predict"):

    return sanitize_event({
        "request_id": str(uuid4()),
        "route": route,
        "method": "POST",
        "status_code": status,
        "latency_ms": latency,
    })


def write_events(path, events):

    path.write_text(
        "".join(
            json.dumps(event) + "\n"
            for event in events
        ),
        encoding="utf-8",
    )


@pytest.mark.parametrize(
    "values,quantile,expected",
    [
        ([], 0.5, None),
        ([10], 0.5, 10),
        ([10, 20], 0.5, 15),
        ([30, 10, 20], 0.5, 20),
        ([10, 20, 30, 40, 50], 0.95, 48),
        ([10, 20, 30, 40, 50], 0.99, 49.6),
        ([10, 20, 30], 0, 10),
        ([10, 20, 30], 1, 30),
        ([1, 2], 0.123456, 1.123),
    ],
)
def test_percentiles(values, quantile, expected):

    assert percentile(values, quantile) == expected


@pytest.mark.parametrize(
    "quantile",
    [-0.1, 1.1, float("nan"), float("inf")],
)
def test_invalid_quantile(quantile):

    with pytest.raises(ValueError):
        percentile([10, 20], quantile)


def test_valid_event(event):

    result = validate_event(event)

    assert result == {
        "request_id": event["request_id"],
        "route": "/predict",
        "method": "POST",
        "status_code": 200,
        "latency_ms": 10.0,
    }


def test_private_fields_removed(event):

    event["candidate_name"] = "SYNTHETIC_PRIVATE"

    event["email"] = "synthetic@example.invalid"

    result = validate_event(event)

    assert "candidate_name" not in result

    assert "email" not in result

    assert "SYNTHETIC" not in json.dumps(result)


@pytest.mark.parametrize(
    "value",
    [None, [], "invalid", 123],
)
def test_invalid_event_type(value):

    with pytest.raises(ValueError):
        validate_event(value)


@pytest.mark.parametrize(
    "field,value",
    [
        ("schema_version", "2.0.0"),
        ("event", "invalid"),
        ("request_id", "invalid"),
        ("route", "/private"),
        ("method", "INVALID"),
        ("status_code", 99),
        ("status_code", 600),
        ("status_code", True),
        ("status_code", "200"),
        ("latency_ms", -1),
        ("latency_ms", float("nan")),
        ("latency_ms", float("inf")),
        ("latency_ms", True),
        ("latency_ms", "10"),
        ("deployment_decision", "GO"),
        ("status", "error"),
    ],
)
def test_invalid_event_fields(event, field, value):

    event[field] = value

    with pytest.raises(ValueError):
        validate_event(event)


@pytest.mark.parametrize(
    "field",
    [
        "request_id",
        "route",
        "method",
        "status_code",
        "latency_ms",
    ],
)
def test_missing_required_fields(event, field):

    del event[field]

    with pytest.raises(KeyError):
        validate_event(event)


def test_other_method(event):

    event["method"] = "other"

    assert validate_event(event)["method"] == "other"


@pytest.mark.parametrize(
    "count",
    [-1, True, 1.0, "1", None],
)
def test_invalid_backup_count(tmp_path, count):

    with pytest.raises(ValueError):

        load_events(
            tmp_path / "inference.jsonl",
            backup_count=count,
        )


def test_missing_log(tmp_path):

    result = load_events(
        tmp_path / "missing.jsonl"
    )

    assert result == {
        "events": [],
        "invalid_events": 0,
        "duplicate_events": 0,
        "unreadable_files": 0,
        "files_read": 0,
    }


def test_empty_log(tmp_path):

    path = tmp_path / "inference.jsonl"

    path.touch()

    result = load_events(path)

    assert result["events"] == []

    assert result["files_read"] == 1


def test_active_log(tmp_path, event):

    path = tmp_path / "inference.jsonl"

    write_events(path, [event])

    result = load_events(path)

    assert result["events"] == [
        validate_event(event)
    ]

    assert result["files_read"] == 1

    assert result["invalid_events"] == 0


def test_rotated_logs(tmp_path):

    path = tmp_path / "inference.jsonl"

    oldest = make_event(latency=10)

    previous = make_event(latency=20)

    current = make_event(latency=30)

    write_events(
        tmp_path / "inference.jsonl.2",
        [oldest],
    )

    write_events(
        tmp_path / "inference.jsonl.1",
        [previous],
    )

    write_events(path, [current])

    result = load_events(path, backup_count=2)

    assert result["files_read"] == 3

    assert result["events"] == [
        validate_event(oldest),
        validate_event(previous),
        validate_event(current),
    ]


def test_zero_backups(tmp_path):

    path = tmp_path / "inference.jsonl"

    write_events(path, [make_event()])

    write_events(
        tmp_path / "inference.jsonl.1",
        [make_event()],
    )

    result = load_events(path, backup_count=0)

    assert len(result["events"]) == 1

    assert result["files_read"] == 1


def test_duplicate_events(tmp_path, event):

    path = tmp_path / "inference.jsonl"

    write_events(
        tmp_path / "inference.jsonl.1",
        [event],
    )

    write_events(path, [event, event])

    result = load_events(path)

    assert len(result["events"]) == 1

    assert result["duplicate_events"] == 2

    assert result["files_read"] == 2


def test_corrupted_lines(tmp_path, event):

    path = tmp_path / "inference.jsonl"

    invalid = [
        b"invalid json",
        b"{}",
        b"null",
        b"[]",
        bytes([255, 254]),
        b"",
    ]

    valid = json.dumps(event).encode("utf-8")

    path.write_bytes(
        b"\n".join([valid, *invalid]) + b"\n"
    )

    result = load_events(path)

    assert len(result["events"]) == 1

    assert result["invalid_events"] == 6


def test_unreadable_log(tmp_path, monkeypatch):

    path = tmp_path / "inference.jsonl"

    path.touch()

    original_open = Path.open

    def failing_open(self, *args, **kwargs):

        if self == path:

            raise PermissionError(
                "SYNTHETIC_PRIVATE_PATH"
            )

        return original_open(
            self, *args, **kwargs
        )

    monkeypatch.setattr(
        Path,
        "open",
        failing_open,
    )

    result = load_events(path)

    assert result["unreadable_files"] == 1

    assert result["files_read"] == 0

    assert result["events"] == []


def test_empty_summary():

    result = summarize_events([])

    assert result["total_requests"] == 0

    assert result["successful_requests"] == 0

    assert result["error_requests"] == 0

    assert result["client_errors"] == 0

    assert result["server_errors"] == 0

    assert result["success_rate"] is None

    assert result["error_rate"] is None

    assert result["status_codes"] == {}

    assert all(
        value is None
        for value in result["latency_ms"].values()
    )


def test_known_summary():

    events = [
        validate_event(make_event(200, 10)),
        validate_event(make_event(201, 20)),
        validate_event(make_event(302, 30)),
        validate_event(make_event(422, 40)),
        validate_event(make_event(503, 50)),
    ]

    result = summarize_events(events)

    assert result["total_requests"] == 5

    assert result["successful_requests"] == 3

    assert result["error_requests"] == 2

    assert result["client_errors"] == 1

    assert result["server_errors"] == 1

    assert result["success_rate"] == 0.6

    assert result["error_rate"] == 0.4

    assert result["status_codes"] == {
        "200": 1,
        "201": 1,
        "302": 1,
        "422": 1,
        "503": 1,
    }

    assert result["latency_ms"] == {
        "mean": 30,
        "min": 10,
        "max": 50,
        "p50": 30,
        "p95": 48,
        "p99": 49.6,
    }


def test_informational_status():

    result = summarize_events([
        validate_event(make_event(100, 10))
    ])

    assert result["error_requests"] == 1

    assert result["client_errors"] == 0

    assert result["server_errors"] == 0


def test_rate_rounding():

    result = summarize_events([
        validate_event(make_event(200)),
        validate_event(make_event(422)),
        validate_event(make_event(503)),
    ])

    assert result["success_rate"] == 0.333333

    assert result["error_rate"] == 0.666667


def test_insufficient_data_report(tmp_path):

    report = build_report(
        tmp_path / "missing.jsonl"
    )

    assert report["status"] == "insufficient_data"

    assert report["data_quality_ok"] is True

    assert report["overall"]["total_requests"] == 0

    assert report["by_endpoint"] == {}

    assert report["deployment_decision"] == "NO-GO"


def test_available_report(tmp_path):

    path = tmp_path / "inference.jsonl"

    events = [
        make_event(200, 10, "/predict"),
        make_event(200, 20, "/predict/batch"),
        make_event(422, 30, "/predict"),
    ]

    write_events(path, events)

    report = build_report(path)

    assert report["schema_version"] == "1.0.0"

    assert report["status"] == "available"

    assert report["data_quality_ok"] is True

    assert report["overall"]["total_requests"] == 3

    assert report["by_endpoint"]["/predict"][
        "total_requests"
    ] == 2

    assert report["by_endpoint"]["/predict/batch"][
        "total_requests"
    ] == 1

    serialized = json.dumps(
        report,
        allow_nan=False,
    )

    for event in events:

        assert event["request_id"] not in serialized

    assert "request_id" not in serialized


def test_degraded_data_quality(tmp_path, event):

    path = tmp_path / "inference.jsonl"

    write_events(path, [event, event])

    with path.open("a", encoding="utf-8") as stream:

        stream.write("invalid json\n")

    report = build_report(path)

    assert report["status"] == "degraded_data_quality"

    assert report["data_quality_ok"] is False

    assert report["data_quality"]["invalid_events"] == 1

    assert report["data_quality"]["duplicate_events"] == 1

    assert report["overall"]["total_requests"] == 1


def test_only_invalid_data(tmp_path):

    path = tmp_path / "inference.jsonl"

    path.write_text(
        "invalid json\n",
        encoding="utf-8",
    )

    report = build_report(path)

    assert report["status"] == "insufficient_data"

    assert report["data_quality_ok"] is False

    assert report["overall"]["total_requests"] == 0


def test_main_cli(tmp_path, monkeypatch, capsys):

    path = tmp_path / "inference.jsonl"

    write_events(path, [make_event()])

    monkeypatch.setattr(
        sys,
        "argv",
        ["metrics", "--log", str(path)],
    )

    main()

    result = json.loads(
        capsys.readouterr().out
    )

    assert result["status"] == "available"

    assert result["overall"]["total_requests"] == 1

    assert result["deployment_decision"] == "NO-GO"


def test_cli_requires_log(monkeypatch):

    monkeypatch.setattr(
        sys,
        "argv",
        ["metrics"],
    )

    with pytest.raises(SystemExit) as error:

        main()

    assert error.value.code == 2


def test_module_execution(tmp_path):

    path = tmp_path / "inference.jsonl"

    write_events(path, [make_event()])

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "src.serving.metrics",
            "--log",
            str(path),
        ],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )

    report = json.loads(result.stdout)

    assert report["status"] == "available"

    assert report["overall"]["total_requests"] == 1
