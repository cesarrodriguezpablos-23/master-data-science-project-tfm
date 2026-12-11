"""Automated tests for the integrated monitoring pipeline."""

import json
import sys


import pytest

from src.monitoring import pipeline

from src.monitoring.event_store import sanitize_event

from src.monitoring.alerts import AlertPolicy


EXPECTED_FILES = {
    "operational_metrics.json",
    "historical_drift.json",
    "alerts.json",
    "retraining_assessment.json",
    "monitoring_summary.md",
}


@pytest.fixture
def isolated_pipeline(tmp_path, monkeypatch):

    monkeypatch.setattr(
        pipeline, "ROOT", tmp_path
    )

    monkeypatch.setattr(
        pipeline,
        "OUTPUT_ROOT",
        tmp_path / "reports" / "monitoring",
    )

    monkeypatch.setattr(
        pipeline,
        "DEFAULT_LOG",
        tmp_path / "logs" / "operations.jsonl",
    )

    monkeypatch.delenv(
        "SMARTRECRUIT_MONITORING_LOG",
        raising=False,
    )

    def historical_report():

        comparison = {
            "drift_share": 0.0,
            "drifted_feature_count": 0,
            "evaluated_features": 8,
            "target_distribution": {
                "absolute_change": 0.0,
            },
            "missingness_alerts": [],
            "insufficient_features": [],
        }

        return {
            "experiment": "B",
            "total_gold_rows": 300,
            "comparisons": {
                "train_vs_validation": comparison.copy(),
                "train_vs_test": comparison.copy(),
            },
            "deployment_approved": False,
            "deployment_decision": "NO-GO",
        }

    monkeypatch.setattr(
        pipeline,
        "build_historical_report",
        historical_report,
    )

    return tmp_path


def create_log(path, count=25, failed=0):

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    events = []

    for index in range(count):

        error = index < failed

        events.append(sanitize_event({
            "operation": "analyze_job",
            "model": "gemini-3.5-flash",
            "attempt": 1,
            "status": "error" if error else "success",
            "latency_ms": 1000,
            "fallback": False,
            "error_code": 503 if error else None,
            "error_type": (
                "ServerError" if error else None
            ),
        }))

    path.write_text(
        "\n".join(
            json.dumps(event)
            for event in events
        ) + "\n",
        encoding="utf-8",
    )

    return path


def read_report(root, result, filename):

    return json.loads(
        (
            root
            / result["output_directory"]
            / filename
        ).read_text(encoding="utf-8")
    )


def test_atomic_write(tmp_path):

    path = tmp_path / "report.txt"

    pipeline.atomic_write(path, "first")

    assert path.read_text(
        encoding="utf-8"
    ) == "first"

    pipeline.atomic_write(path, "second")

    assert path.read_text(
        encoding="utf-8"
    ) == "second"

    assert list(tmp_path.iterdir()) == [path]


def test_atomic_write_nested_directory(tmp_path):

    path = tmp_path / "nested" / "report.txt"

    pipeline.atomic_write(path, "content")

    assert path.is_file()


def test_atomic_write_failure(tmp_path, monkeypatch):

    path = tmp_path / "report.txt"

    path.write_text("original", encoding="utf-8")

    def fail_replace(*args):

        raise OSError("Simulated write failure")

    monkeypatch.setattr(
        pipeline.os,
        "replace",
        fail_replace,
    )

    with pytest.raises(OSError):

        pipeline.atomic_write(path, "replacement")

    assert path.read_text(
        encoding="utf-8"
    ) == "original"

    assert list(tmp_path.iterdir()) == [path]


def test_write_json(tmp_path):

    path = tmp_path / "report.json"

    report = {
        "status": "completed",
        "deployment_approved": False,
    }

    pipeline.write_json(path, report)

    assert json.loads(
        path.read_text(encoding="utf-8")
    ) == report


def test_write_json_rejects_nan(tmp_path):

    path = tmp_path / "report.json"

    with pytest.raises(ValueError):

        pipeline.write_json(
            path,
            {"value": float("nan")},
        )

    assert not path.exists()


@pytest.mark.parametrize(
    "value, suffix, expected",
    [
        (None, "", "Not available"),
        (0, "%", "0.00%"),
        (12.345, " ms", "12.35 ms"),
        (50, "%", "50.00%"),
    ],
)
def test_format_metric(value, suffix, expected):

    assert pipeline.format_metric(
        value, suffix
    ) == expected


def test_pipeline_without_logs(isolated_pipeline):

    result = pipeline.run_monitoring()

    assert result["execution_status"] == "completed"

    assert result["operational_status"] == (
        "insufficient_data"
    )

    assert result["monitoring_status"] == (
        "insufficient_data"
    )

    assert result["data_complete"] is False
    assert result["files_generated"] == 5
    assert result["retraining_authorized"] is False


def test_pipeline_healthy(isolated_pipeline):

    log = create_log(
        isolated_pipeline / "operations.jsonl"
    )

    result = pipeline.run_monitoring(log_path=log)

    assert result["monitoring_status"] == "healthy"
    assert result["operational_status"] == "healthy"
    assert result["alert_count"] == 0
    assert result["data_complete"] is True


def test_pipeline_critical(isolated_pipeline):

    log = create_log(
        isolated_pipeline / "operations.jsonl",
        count=100,
        failed=20,
    )

    result = pipeline.run_monitoring(log_path=log)

    assert result["monitoring_status"] == "critical"
    assert result["operational_status"] == "critical"
    assert result["critical_count"] == 1

    report = read_report(
        isolated_pipeline,
        result,
        "alerts.json",
    )

    assert report["alerts"][0]["code"] == (
        "LLM_ERROR_RATE"
    )


def test_pipeline_generates_four_files(
    isolated_pipeline,
):

    result = pipeline.run_monitoring()

    output = (
        isolated_pipeline
        / result["output_directory"]
    )

    assert {
        path.name
        for path in output.iterdir()
    } == EXPECTED_FILES


def test_pipeline_run_traceability(
    isolated_pipeline,
):

    result = pipeline.run_monitoring()

    for filename in (
        "operational_metrics.json",
        "historical_drift.json",
        "alerts.json",
    ):

        report = read_report(
            isolated_pipeline,
            result,
            filename,
        )

        assert report["monitoring_run_id"] == (
            result["run_id"]
        )


def test_pipeline_unique_runs(isolated_pipeline):

    first = pipeline.run_monitoring()

    second = pipeline.run_monitoring()

    assert first["run_id"] != second["run_id"]

    assert (
        first["output_directory"]
        != second["output_directory"]
    )

    assert (
        isolated_pipeline
        / first["output_directory"]
    ).is_dir()

    assert (
        isolated_pipeline
        / second["output_directory"]
    ).is_dir()


def test_environment_log_path(
    isolated_pipeline,
    monkeypatch,
):

    log = create_log(
        isolated_pipeline / "configured.jsonl"
    )

    monkeypatch.setenv(
        "SMARTRECRUIT_MONITORING_LOG",
        str(log),
    )

    result = pipeline.run_monitoring()

    assert result["operational_status"] == "healthy"


def test_explicit_log_overrides_environment(
    isolated_pipeline,
    monkeypatch,
):

    log = create_log(
        isolated_pipeline / "explicit.jsonl"
    )

    monkeypatch.setenv(
        "SMARTRECRUIT_MONITORING_LOG",
        str(isolated_pipeline / "missing.jsonl"),
    )

    result = pipeline.run_monitoring(log_path=log)

    assert result["operational_status"] == "healthy"


def test_custom_alert_policy(isolated_pipeline):

    log = create_log(
        isolated_pipeline / "operations.jsonl",
        count=100,
        failed=3,
    )

    result = pipeline.run_monitoring(
        log_path=log,
        policy=AlertPolicy(
            error_warning=2,
            error_critical=4,
        ),
    )

    assert result["monitoring_status"] == "warning"


def test_pipeline_malformed_records(
    isolated_pipeline,
):

    log = create_log(
        isolated_pipeline / "operations.jsonl"
    )

    with log.open("ab") as stream:

        stream.write(b"INVALID_JSON\n")

    result = pipeline.run_monitoring(log_path=log)

    assert result["monitoring_status"] == "warning"
    assert result["data_complete"] is False


def test_pipeline_governance(isolated_pipeline):

    result = pipeline.run_monitoring()

    assert result["deployment_approved"] is False
    assert result["deployment_decision"] == "NO-GO"
    assert result["human_review_required"] is True

    report = read_report(
        isolated_pipeline,
        result,
        "alerts.json",
    )

    assert report["automatic_retraining_allowed"] is False
    assert report["automatic_promotion_allowed"] is False
    assert report["personal_data_included"] is False


def test_original_metrics_protected(
    isolated_pipeline,
):

    original = (
        isolated_pipeline
        / "reports"
        / "metrics"
        / "final_evaluation.json"
    )

    original.parent.mkdir(parents=True)

    original.write_bytes(b"ORIGINAL_METRICS")

    pipeline.run_monitoring()

    assert original.read_bytes() == b"ORIGINAL_METRICS"


def test_invalid_output_directory(
    isolated_pipeline,
    monkeypatch,
):

    monkeypatch.setattr(
        pipeline,
        "OUTPUT_ROOT",
        isolated_pipeline / "reports" / "metrics",
    )

    with pytest.raises(
        ValueError,
        match="Unexpected monitoring output",
    ):

        pipeline.run_monitoring()


def test_markdown_summary(isolated_pipeline):

    result = pipeline.run_monitoring()

    summary = (
        isolated_pipeline
        / result["output_directory"]
        / "monitoring_summary.md"
    ).read_text(encoding="utf-8")

    assert result["run_id"] in summary
    assert "NO-GO" in summary
    assert "Not available" in summary
    assert "No alerts triggered." in summary
    assert "Historical data drift" in summary
    assert "Human review required: True" in summary


def test_markdown_with_alerts(isolated_pipeline):

    log = create_log(
        isolated_pipeline / "operations.jsonl",
        count=100,
        failed=20,
    )

    result = pipeline.run_monitoring(log_path=log)

    summary = (
        isolated_pipeline
        / result["output_directory"]
        / "monitoring_summary.md"
    ).read_text(encoding="utf-8")

    assert "LLM_ERROR_RATE" in summary
    assert "CRITICAL" in summary
    assert "20.00%" in summary


def test_historical_failure_prevents_report_creation(
    isolated_pipeline,
    monkeypatch,
):

    def fail():

        raise ValueError("Invalid historical dataset")

    monkeypatch.setattr(
        pipeline,
        "build_historical_report",
        fail,
    )

    with pytest.raises(
        ValueError,
        match="Invalid historical dataset",
    ):

        pipeline.run_monitoring()

    assert not pipeline.OUTPUT_ROOT.exists()


def test_cli(
    isolated_pipeline,
    monkeypatch,
    capsys,
):

    log = create_log(
        isolated_pipeline / "operations.jsonl"
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "pipeline.py",
            "--log",
            str(log),
        ],
    )

    pipeline.main()

    captured = capsys.readouterr()

    assert "MONITORING PIPELINE: PASS" in captured.out
    assert '"execution_status": "completed"' in captured.out
    assert '"deployment_decision": "NO-GO"' in captured.out


def test_partial_run_is_not_published(
    isolated_pipeline,
    monkeypatch,
):

    original_write = pipeline.write_json

    def fail_on_second_report(path, report):

        if path.name == "historical_drift.json":

            raise OSError("Simulated report failure")

        original_write(path, report)

    monkeypatch.setattr(
        pipeline,
        "write_json",
        fail_on_second_report,
    )

    with pytest.raises(
        OSError,
        match="Simulated report failure",
    ):

        pipeline.run_monitoring()

    assert list(
        pipeline.OUTPUT_ROOT.iterdir()
    ) == []


def test_synthetic_run_identification(
    isolated_pipeline,
):

    log = create_log(
        isolated_pipeline / "synthetic.jsonl"
    )

    result = pipeline.run_monitoring(
        log_path=log,
        synthetic=True,
    )

    assert result["synthetic_operational_data"] is True

    for filename in (
        "operational_metrics.json",
        "historical_drift.json",
        "alerts.json",
    ):

        report = read_report(
            isolated_pipeline,
            result,
            filename,
        )

        assert report["synthetic_operational_data"] is True

    summary = (
        isolated_pipeline
        / result["output_directory"]
        / "monitoring_summary.md"
    ).read_text(encoding="utf-8")

    assert "Synthetic operational data: True" in summary


def test_default_run_not_synthetic(
    isolated_pipeline,
):

    result = pipeline.run_monitoring()

    assert result["synthetic_operational_data"] is False


@pytest.mark.parametrize(
    "value",
    [None, 1, "true"],
)
def test_invalid_synthetic_flag(
    isolated_pipeline,
    value,
):

    with pytest.raises(ValueError):

        pipeline.run_monitoring(
            synthetic=value,
        )


def test_cli_synthetic_flag(
    isolated_pipeline,
    monkeypatch,
    capsys,
):

    log = create_log(
        isolated_pipeline / "synthetic.jsonl"
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "pipeline.py",
            "--log",
            str(log),
            "--synthetic",
        ],
    )

    pipeline.main()

    captured = capsys.readouterr()

    assert '"synthetic_operational_data": true' in captured.out
    assert "MONITORING PIPELINE: PASS" in captured.out
