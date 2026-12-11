"""Tests for integrated academic orchestration tasks."""

import json

from unittest.mock import Mock

import pytest

from src.orchestration import tasks
from src.orchestration.engine import OrchestrationEngine


@pytest.fixture
def context():

    return tasks.PipelineContext()


@pytest.fixture
def integrity_report():

    return {
        "integrity_status": "verified",
        "verified_artifact_count": 8,
        "artifacts": {"synthetic": "checksum"},
        "original_artifacts_modified": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
    }


@pytest.fixture
def monitoring_report():

    return {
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


@pytest.fixture
def quality_report():

    return {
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


@pytest.fixture
def integrated_dependencies(
    monkeypatch,
    integrity_report,
    monitoring_report,
    quality_report,
):

    dependencies = {
        "verify_original_artifacts": Mock(
            return_value=integrity_report
        ),
        "capture_snapshot": Mock(
            return_value=integrity_report["artifacts"]
        ),
        "verify_unchanged": Mock(
            return_value=True
        ),
        "run_monitoring": Mock(
            return_value=monitoring_report
        ),
        "read_json": Mock(
            return_value={}
        ),
        "evaluate_quality_gate": Mock(
            return_value=quality_report
        ),
    }

    for name, dependency in dependencies.items():

        monkeypatch.setattr(
            tasks,
            name,
            dependency,
        )

    return dependencies


def test_context_defaults(context):

    assert context.log_path is None
    assert context.synthetic is False
    assert context.initial_integrity == {}
    assert context.monitoring_result == {}
    assert context.quality_gate == {}
    assert context.final_integrity == {}


def test_context_state_is_independent():

    first = tasks.PipelineContext()

    second = tasks.PipelineContext()

    first.initial_integrity["test"] = True

    assert second.initial_integrity == {}


def test_read_json(tmp_path):

    path = tmp_path / "synthetic.json"

    expected = {"synthetic": True}

    path.write_text(
        json.dumps(expected),
        encoding="utf-8-sig",
    )

    assert tasks.read_json(path) == expected


def test_read_missing_json(tmp_path):

    with pytest.raises(FileNotFoundError):

        tasks.read_json(
            tmp_path / "missing.json"
        )


def test_read_invalid_json(tmp_path):

    path = tmp_path / "invalid.json"

    path.write_text(
        "INVALID_JSON",
        encoding="utf-8",
    )

    with pytest.raises(json.JSONDecodeError):

        tasks.read_json(path)


def test_governance_accepts_no_go():

    tasks.validate_governance({
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
    })


@pytest.mark.parametrize(
    "report",
    [
        {},
        {
            "deployment_approved": True,
            "deployment_decision": "NO-GO",
        },
        {
            "deployment_approved": False,
            "deployment_decision": "GO",
        },
        {
            "deployment_approved": None,
            "deployment_decision": "NO-GO",
        },
        {
            "deployment_approved": 0,
            "deployment_decision": "NO-GO",
        },
        {
            "deployment_approved": False,
        },
    ],
)
def test_governance_rejects_invalid_reports(report):

    with pytest.raises(
        RuntimeError,
        match="Academic governance violation",
    ):

        tasks.validate_governance(report)


def test_initial_artifact_validation(
    context,
    integrated_dependencies,
    integrity_report,
):

    tasks.validate_original_artifacts(context)

    assert context.initial_integrity == integrity_report

    integrated_dependencies[
        "verify_original_artifacts"
    ].assert_called_once_with()


def test_initial_integrity_failure(
    context,
    integrated_dependencies,
):

    integrated_dependencies[
        "verify_original_artifacts"
    ].side_effect = RuntimeError(
        "SYNTHETIC_INTEGRITY_FAILURE"
    )

    with pytest.raises(RuntimeError):

        tasks.validate_original_artifacts(context)

    assert context.initial_integrity == {}


def test_initial_integrity_governance_violation(
    context,
    integrated_dependencies,
):

    integrated_dependencies[
        "verify_original_artifacts"
    ].return_value = {
        "deployment_approved": True,
        "deployment_decision": "GO",
    }

    with pytest.raises(RuntimeError):

        tasks.validate_original_artifacts(context)

    assert context.initial_integrity == {}


def test_monitoring_execution(
    context,
    integrated_dependencies,
    monitoring_report,
):

    tasks.execute_monitoring(context)

    assert context.monitoring_result == monitoring_report

    integrated_dependencies[
        "run_monitoring"
    ].assert_called_once_with(
        log_path=None,
        synthetic=False,
    )


def test_monitoring_receives_configuration(
    tmp_path,
    integrated_dependencies,
):

    path = tmp_path / "synthetic.jsonl"

    context = tasks.PipelineContext(
        log_path=path,
        synthetic=True,
    )

    tasks.execute_monitoring(context)

    integrated_dependencies[
        "run_monitoring"
    ].assert_called_once_with(
        log_path=path,
        synthetic=True,
    )


def test_critical_alerts_are_not_execution_failure(
    context,
    integrated_dependencies,
):

    tasks.execute_monitoring(context)

    assert context.monitoring_result[
        "monitoring_status"
    ] == "critical"

    assert context.monitoring_result[
        "execution_status"
    ] == "completed"


def test_monitoring_failure(
    context,
    integrated_dependencies,
    monitoring_report,
):

    monitoring_report["execution_status"] = "failed"

    with pytest.raises(
        RuntimeError,
        match="Monitoring execution failed",
    ):

        tasks.execute_monitoring(context)

    assert context.monitoring_result == {}


def test_monitoring_governance_violation(
    context,
    integrated_dependencies,
    monitoring_report,
):

    monitoring_report["deployment_approved"] = True

    with pytest.raises(RuntimeError):

        tasks.execute_monitoring(context)

    assert context.monitoring_result == {}


def test_quality_gate_execution(
    context,
    integrated_dependencies,
    quality_report,
):

    tasks.execute_quality_gate(context)

    assert context.quality_gate == quality_report

    assert integrated_dependencies[
        "read_json"
    ].call_count == 2

    integrated_dependencies[
        "evaluate_quality_gate"
    ].assert_called_once_with({}, {})


def test_quality_gate_reads_correct_files(
    context,
    integrated_dependencies,
):

    tasks.execute_quality_gate(context)

    paths = [
        call.args[0]
        for call in integrated_dependencies[
            "read_json"
        ].call_args_list
    ]

    assert paths == [
        tasks.ROOT / "reports/metrics/final_evaluation.json",
        tasks.ROOT / "reports/metrics/model_analysis.json",
    ]


def test_scientific_no_go_is_not_execution_failure(
    context,
    integrated_dependencies,
):

    tasks.execute_quality_gate(context)

    assert context.quality_gate[
        "scientific_gate_passed"
    ] is False

    assert context.quality_gate[
        "deployment_decision"
    ] == "NO-GO"


def test_quality_gate_rejects_promotion(
    context,
    integrated_dependencies,
    quality_report,
):

    quality_report["production_promotion_allowed"] = True

    with pytest.raises(
        RuntimeError,
        match="Production promotion is forbidden",
    ):

        tasks.execute_quality_gate(context)

    assert context.quality_gate == {}


def test_quality_gate_rejects_deployment(
    context,
    integrated_dependencies,
    quality_report,
):

    quality_report["deployment_approved"] = True

    with pytest.raises(RuntimeError):

        tasks.execute_quality_gate(context)

    assert context.quality_gate == {}


def test_final_integrity_validation(
    context,
    integrated_dependencies,
    integrity_report,
):

    context.initial_integrity = integrity_report

    tasks.validate_final_integrity(context)

    assert context.final_integrity == integrity_report

    integrated_dependencies[
        "verify_unchanged"
    ].assert_called_once_with(
        integrity_report["artifacts"],
        integrity_report["artifacts"],
    )


def test_final_integrity_detects_modification(
    context,
    integrated_dependencies,
    integrity_report,
):

    context.initial_integrity = integrity_report

    integrated_dependencies[
        "verify_unchanged"
    ].side_effect = RuntimeError(
        "SYNTHETIC_ARTIFACT_MODIFICATION"
    )

    with pytest.raises(RuntimeError):

        tasks.validate_final_integrity(context)

    assert context.final_integrity == {}


def test_final_integrity_governance_violation(
    context,
    integrated_dependencies,
    integrity_report,
):

    context.initial_integrity = integrity_report

    integrated_dependencies[
        "verify_original_artifacts"
    ].return_value = {
        "deployment_approved": True,
        "deployment_decision": "GO",
    }

    with pytest.raises(RuntimeError):

        tasks.validate_final_integrity(context)

    assert context.final_integrity == {}


def test_task_graph(context):

    graph = {
        task.name: task.dependencies
        for task in tasks.build_tasks(context)
    }

    assert graph == {
        "artifact_validation": (),
        "monitoring": ("artifact_validation",),
        "quality_gate": ("artifact_validation",),
        "final_verification": (
            "monitoring",
            "quality_gate",
        ),
    }


def test_integrated_task_graph_success(
    context,
    integrated_dependencies,
):

    engine = OrchestrationEngine(
        tasks.build_tasks(context)
    )

    report = engine.run()

    assert report["execution_status"] == "completed"

    assert report["task_counts"]["success"] == 4

    assert report["deployment_decision"] == "NO-GO"

    assert context.final_integrity


def test_initial_failure_blocks_downstream_tasks(
    context,
    integrated_dependencies,
):

    integrated_dependencies[
        "verify_original_artifacts"
    ].side_effect = RuntimeError(
        "SYNTHETIC_INITIAL_FAILURE"
    )

    report = OrchestrationEngine(
        tasks.build_tasks(context)
    ).run()

    assert report["execution_status"] == "failed"

    assert report["task_counts"]["failed"] == 1

    assert report["task_counts"]["skipped"] == 3

    integrated_dependencies[
        "run_monitoring"
    ].assert_not_called()

    integrated_dependencies[
        "evaluate_quality_gate"
    ].assert_not_called()


def test_monitoring_failure_preserves_independent_task(
    context,
    integrated_dependencies,
):

    integrated_dependencies[
        "run_monitoring"
    ].side_effect = RuntimeError(
        "SYNTHETIC_MONITORING_FAILURE"
    )

    report = OrchestrationEngine(
        tasks.build_tasks(context)
    ).run()

    assert report["execution_status"] == "failed"

    assert report["tasks"]["monitoring"][
        "status"
    ] == "failed"

    assert report["tasks"]["quality_gate"][
        "status"
    ] == "success"

    assert report["tasks"]["final_verification"][
        "status"
    ] == "skipped"

    assert "SYNTHETIC_MONITORING_FAILURE" not in (
        json.dumps(report)
    )


def test_quality_gate_failure_blocks_final_task(
    context,
    integrated_dependencies,
):

    integrated_dependencies[
        "evaluate_quality_gate"
    ].side_effect = RuntimeError(
        "SYNTHETIC_QUALITY_FAILURE"
    )

    report = OrchestrationEngine(
        tasks.build_tasks(context)
    ).run()

    assert report["execution_status"] == "failed"

    assert report["tasks"]["monitoring"][
        "status"
    ] == "success"

    assert report["tasks"]["quality_gate"][
        "status"
    ] == "failed"

    assert report["tasks"]["final_verification"][
        "status"
    ] == "skipped"


def test_final_integrity_failure_fails_execution(
    context,
    integrated_dependencies,
):

    integrated_dependencies[
        "verify_unchanged"
    ].side_effect = RuntimeError(
        "SYNTHETIC_FINAL_FAILURE"
    )

    report = OrchestrationEngine(
        tasks.build_tasks(context)
    ).run()

    assert report["execution_status"] == "failed"

    assert report["task_counts"]["success"] == 3

    assert report["task_counts"]["failed"] == 1

    assert report["deployment_approved"] is False
