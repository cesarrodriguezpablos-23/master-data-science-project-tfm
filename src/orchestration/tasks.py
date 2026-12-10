"""Read-only academic orchestration tasks."""

import json

from dataclasses import dataclass, field
from pathlib import Path

from src.orchestration.engine import Task
from src.orchestration.integrity import (
    verify_original_artifacts,
    capture_snapshot,
    verify_unchanged,
)
from src.monitoring.pipeline import run_monitoring
from src.model_quality_gate import evaluate_quality_gate


from src.paths import resolve_workspace


ROOT = resolve_workspace()


@dataclass
class PipelineContext:

    log_path: Path | None = None
    synthetic: bool = False

    initial_integrity: dict = field(
        default_factory=dict
    )

    monitoring_result: dict = field(
        default_factory=dict
    )

    quality_gate: dict = field(
        default_factory=dict
    )

    final_integrity: dict = field(
        default_factory=dict
    )


def read_json(path):

    with Path(path).open(
        encoding="utf-8-sig"
    ) as stream:

        return json.load(stream)


def validate_governance(report):

    if (
        report.get("deployment_approved") is not False
        or report.get("deployment_decision") != "NO-GO"
    ):

        raise RuntimeError(
            "Academic governance violation."
        )


def validate_original_artifacts(context):

    result = verify_original_artifacts()

    validate_governance(result)

    context.initial_integrity = result


def execute_monitoring(context):

    result = run_monitoring(
        log_path=context.log_path,
        synthetic=context.synthetic,
    )

    validate_governance(result)

    if result["execution_status"] != "completed":

        raise RuntimeError(
            "Monitoring execution failed."
        )

    context.monitoring_result = result


def execute_quality_gate(context):

    metrics = ROOT / "reports" / "metrics"

    final_report = read_json(
        metrics / "final_evaluation.json"
    )

    analysis_report = read_json(
        metrics / "model_analysis.json"
    )

    result = evaluate_quality_gate(
        final_report,
        analysis_report,
    )

    validate_governance(result)

    if result["production_promotion_allowed"] is not False:

        raise RuntimeError(
            "Production promotion is forbidden."
        )

    context.quality_gate = result


def validate_final_integrity(context):

    after = capture_snapshot()

    verify_unchanged(
        context.initial_integrity["artifacts"],
        after,
    )

    result = verify_original_artifacts()

    validate_governance(result)

    context.final_integrity = result


def build_tasks(context):

    return (
        Task(
            name="artifact_validation",
            action=lambda: validate_original_artifacts(
                context
            ),
        ),
        Task(
            name="monitoring",
            action=lambda: execute_monitoring(
                context
            ),
            dependencies=("artifact_validation",),
        ),
        Task(
            name="quality_gate",
            action=lambda: execute_quality_gate(
                context
            ),
            dependencies=("artifact_validation",),
        ),
        Task(
            name="final_verification",
            action=lambda: validate_final_integrity(
                context
            ),
            dependencies=(
                "monitoring",
                "quality_gate",
            ),
        ),
    )
