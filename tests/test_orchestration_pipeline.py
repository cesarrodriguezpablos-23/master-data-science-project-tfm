"""Tests for the executable academic orchestration pipeline."""

import json
import sys

from pathlib import Path
from unittest.mock import Mock

import pytest

from src.orchestration import pipeline
from src.orchestration import tasks
from src.orchestration.locking import (
    pipeline_lock,
    PipelineLockedError,
)


@pytest.fixture
def workspace(tmp_path, monkeypatch):

    monkeypatch.setattr(
        pipeline,
        "ROOT",
        tmp_path,
    )

    monkeypatch.setattr(
        pipeline,
        "OUTPUT_ROOT",
        tmp_path / "reports" / "orchestration",
    )

    return tmp_path


@pytest.fixture
def dependencies(monkeypatch):

    integrity = {
        "integrity_status": "verified",
        "verified_artifact_count": 8,
        "artifacts": {"synthetic": "checksum"},
        "original_artifacts_modified": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
    }

    monitoring = {
        "run_id": "synthetic_monitoring_run",
        "execution_status": "completed",
        "monitoring_status": "critical",
        "operational_status": "critical",
        "alert_count": 6,
        "critical_count": 5,
        "warning_count": 1,
        "data_complete": True,
        "files_generated": 5,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
    }

    quality = {
        "scientific_gate_passed": False,
        "checks": {
            "average_precision_above_baseline": True,
            "statistically_positive_improvement": False,
        },
        "failed_checks": [
            "statistically_positive_improvement"
        ],
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "production_promotion_allowed": False,
    }

    mocks = {
        "verify_original_artifacts": Mock(
            return_value=integrity
        ),
        "capture_snapshot": Mock(
            return_value=integrity["artifacts"]
        ),
        "verify_unchanged": Mock(
            return_value=True
        ),
        "run_monitoring": Mock(
            return_value=monitoring
        ),
        "read_json": Mock(
            return_value={}
        ),
        "evaluate_quality_gate": Mock(
            return_value=quality
        ),
    }

    for name, dependency in mocks.items():

        monkeypatch.setattr(
            tasks,
            name,
            dependency,
        )

    return mocks


def test_output_directory_creation(workspace):

    result = pipeline.resolve_output_root()

    assert result.is_dir()

    assert result == (
        workspace / "reports" / "orchestration"
    )


def test_unexpected_output_directory(
    workspace,
    monkeypatch,
):

    monkeypatch.setattr(
        pipeline,
        "OUTPUT_ROOT",
        workspace / "unexpected",
    )

    with pytest.raises(
        ValueError,
        match="Unexpected orchestration",
    ):

        pipeline.resolve_output_root()


def test_successful_pipeline(
    workspace,
    dependencies,
):

    report = pipeline.run_pipeline()

    assert report["execution_status"] == "completed"

    assert report["task_counts"]["success"] == 4

    assert report["task_counts"]["failed"] == 0

    assert report["task_counts"]["skipped"] == 0

    assert report["integrity"]["initial_verified"]

    assert report["integrity"]["final_status"] == "verified"

    assert report["integrity"]["verified_artifact_count"] == 8

    assert report["integrity"]["original_artifacts_modified"] is False


def test_report_is_persisted(
    workspace,
    dependencies,
):

    report = pipeline.run_pipeline()

    path = workspace / report["report_path"]

    assert path.is_file()

    saved = json.loads(
        path.read_text(encoding="utf-8")
    )

    assert saved == report


def test_unique_execution_identifiers(
    workspace,
    dependencies,
):

    first = pipeline.run_pipeline()

    second = pipeline.run_pipeline()

    assert first["run_id"] != second["run_id"]

    assert first["report_path"] != second["report_path"]

    assert (
        workspace / first["report_path"]
    ).is_file()

    assert (
        workspace / second["report_path"]
    ).is_file()


def test_critical_alerts_do_not_fail_pipeline(
    workspace,
    dependencies,
):

    report = pipeline.run_pipeline()

    assert report["monitoring"]["status"] == "critical"

    assert report["monitoring"]["alert_count"] == 6

    assert report["execution_status"] == "completed"


def test_scientific_no_go_is_preserved(
    workspace,
    dependencies,
):

    report = pipeline.run_pipeline()

    assert report["quality_gate"][
        "scientific_gate_passed"
    ] is False

    assert report["deployment_decision"] == "NO-GO"

    assert report["deployment_approved"] is False

    assert report["human_review_required"] is True


@pytest.mark.parametrize(
    "flag",
    [
        "raw_data_included",
        "personal_data_included",
        "individual_predictions_included",
        "automatic_retraining_allowed",
        "automatic_promotion_allowed",
        "deployment_approved",
    ],
)
def test_privacy_and_governance_flags(
    workspace,
    dependencies,
    flag,
):

    report = pipeline.run_pipeline()

    assert report[flag] is False


def test_synthetic_configuration(
    workspace,
    dependencies,
):

    path = workspace / "synthetic.jsonl"

    report = pipeline.run_pipeline(
        log_path=path,
        synthetic=True,
    )

    assert report["synthetic_operational_data"] is True

    dependencies[
        "run_monitoring"
    ].assert_called_once_with(
        log_path=path,
        synthetic=True,
    )


@pytest.mark.parametrize(
    "value",
    [None, 0, 1, "true", [], {}],
)
def test_invalid_synthetic_flag(
    workspace,
    value,
):

    with pytest.raises(
        ValueError,
        match="Synthetic flag must be boolean",
    ):

        pipeline.run_pipeline(
            synthetic=value
        )


def test_initial_integrity_failure(
    workspace,
    dependencies,
):

    dependencies[
        "verify_original_artifacts"
    ].side_effect = RuntimeError(
        "SYNTHETIC_INITIAL_FAILURE"
    )

    report = pipeline.run_pipeline()

    assert report["execution_status"] == "failed"

    assert report["task_counts"]["failed"] == 1

    assert report["task_counts"]["skipped"] == 3

    assert report["integrity"]["initial_verified"] is False

    assert report["integrity"]["final_status"] == "not_verified"

    assert report["integrity"]["original_artifacts_modified"] is None

    dependencies[
        "run_monitoring"
    ].assert_not_called()

    dependencies[
        "capture_snapshot"
    ].assert_not_called()

    assert (
        workspace / report["report_path"]
    ).is_file()


@pytest.mark.parametrize(
    "dependency",
    [
        "run_monitoring",
        "evaluate_quality_gate",
    ],
)
def test_final_integrity_runs_after_task_failure(
    workspace,
    dependencies,
    dependency,
):

    dependencies[
        dependency
    ].side_effect = RuntimeError(
        "SYNTHETIC_TASK_FAILURE"
    )

    report = pipeline.run_pipeline()

    assert report["execution_status"] == "failed"

    assert report["integrity"]["final_status"] == "verified"

    assert report["integrity"]["verified_artifact_count"] == 8

    assert report["tasks"]["final_verification"][
        "status"
    ] == "skipped"

    dependencies[
        "capture_snapshot"
    ].assert_called_once_with()

    assert (
        workspace / report["report_path"]
    ).is_file()

    assert "SYNTHETIC_TASK_FAILURE" not in json.dumps(
        report
    )


def test_final_integrity_failure(
    workspace,
    dependencies,
):

    dependencies[
        "verify_unchanged"
    ].side_effect = RuntimeError(
        "SYNTHETIC_CHECKSUM_FAILURE"
    )

    report = pipeline.run_pipeline()

    assert report["execution_status"] == "failed"

    assert report["integrity"]["final_status"] == "failed"

    assert report["integrity"]["verified_artifact_count"] == 0

    assert report["integrity"]["original_artifacts_modified"] is None

    assert report["deployment_approved"] is False

    assert (
        workspace / report["report_path"]
    ).is_file()


def test_additional_final_check_detects_failure(
    workspace,
    dependencies,
):

    dependencies[
        "verify_unchanged"
    ].side_effect = [
        True,
        RuntimeError("SYNTHETIC_LATE_FAILURE"),
    ]

    report = pipeline.run_pipeline()

    assert report["task_counts"]["success"] == 4

    assert report["execution_status"] == "failed"

    assert report["integrity"]["final_status"] == "failed"

    assert report["integrity"]["verified_artifact_count"] == 0


def test_concurrent_execution_is_blocked(
    workspace,
    dependencies,
):

    lock = (
        pipeline.resolve_output_root()
        / ".pipeline.lock"
    )

    with pipeline_lock(lock):

        with pytest.raises(PipelineLockedError):

            pipeline.run_pipeline()

    dependencies[
        "verify_original_artifacts"
    ].assert_not_called()

    assert not list(
        pipeline.OUTPUT_ROOT.glob("*.json")
    )


def test_lock_released_after_write_failure(
    workspace,
    dependencies,
    monkeypatch,
):

    original_writer = pipeline.write_json

    monkeypatch.setattr(
        pipeline,
        "write_json",
        Mock(
            side_effect=OSError(
                "SYNTHETIC_WRITE_FAILURE"
            )
        ),
    )

    with pytest.raises(OSError):

        pipeline.run_pipeline()

    assert not list(
        pipeline.OUTPUT_ROOT.glob("*.json")
    )

    monkeypatch.setattr(
        pipeline,
        "write_json",
        original_writer,
    )

    report = pipeline.run_pipeline()

    assert report["execution_status"] == "completed"


def test_existing_report_is_not_overwritten(
    workspace,
    dependencies,
    monkeypatch,
):

    first = pipeline.run_pipeline()

    path = workspace / first["report_path"]

    original = path.read_bytes()

    engine = Mock()

    engine.run.return_value = first

    monkeypatch.setattr(
        pipeline,
        "OrchestrationEngine",
        Mock(return_value=engine),
    )

    with pytest.raises(FileExistsError):

        pipeline.run_pipeline()

    assert path.read_bytes() == original


@pytest.mark.parametrize(
    "status, expected_code",
    [
        ("completed", 0),
        ("failed", 1),
    ],
)
def test_cli_exit_codes(
    monkeypatch,
    capsys,
    status,
    expected_code,
):

    monkeypatch.setattr(
        sys,
        "argv",
        ["pipeline"],
    )

    monkeypatch.setattr(
        pipeline,
        "run_pipeline",
        Mock(
            return_value={
                "execution_status": status
            }
        ),
    )

    assert pipeline.main() == expected_code

    output = capsys.readouterr()

    expected = (
        "ORCHESTRATION PIPELINE: PASS"
        if expected_code == 0
        else "ORCHESTRATION PIPELINE: FAILED"
    )

    assert expected in output.out


def test_cli_concurrency_exit_code(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        sys,
        "argv",
        ["pipeline"],
    )

    monkeypatch.setattr(
        pipeline,
        "run_pipeline",
        Mock(side_effect=PipelineLockedError),
    )

    assert pipeline.main() == 2

    assert "ORCHESTRATION BLOCKED" in (
        capsys.readouterr().err
    )


def test_cli_infrastructure_error(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        sys,
        "argv",
        ["pipeline"],
    )

    monkeypatch.setattr(
        pipeline,
        "run_pipeline",
        Mock(
            side_effect=RuntimeError(
                "SYNTHETIC_PRIVATE_ERROR"
            )
        ),
    )

    assert pipeline.main() == 1

    output = capsys.readouterr()

    assert "ORCHESTRATION ERROR" in output.err

    assert "SYNTHETIC_PRIVATE_ERROR" not in output.err


def test_cli_arguments(
    monkeypatch,
    tmp_path,
):

    path = tmp_path / "synthetic.jsonl"

    runner = Mock(
        return_value={
            "execution_status": "completed"
        }
    )

    monkeypatch.setattr(
        pipeline,
        "run_pipeline",
        runner,
    )

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "pipeline",
            "--log",
            str(path),
            "--synthetic",
        ],
    )

    assert pipeline.main() == 0

    runner.assert_called_once_with(
        log_path=Path(path),
        synthetic=True,
    )


def test_cli_help(
    monkeypatch,
    capsys,
):

    monkeypatch.setattr(
        sys,
        "argv",
        ["pipeline", "--help"],
    )

    with pytest.raises(SystemExit) as captured:

        pipeline.main()

    assert captured.value.code == 0

    output = capsys.readouterr()

    assert "--log" in output.out

    assert "--synthetic" in output.out
