"""Executable academic MLOps orchestration pipeline."""

import argparse
import json
import sys

from pathlib import Path

from src.orchestration.engine import OrchestrationEngine
from src.orchestration.locking import (
    pipeline_lock,
    PipelineLockedError,
)
from src.orchestration.tasks import (
    PipelineContext,
    build_tasks,
    validate_final_integrity,
)
from src.monitoring.pipeline import write_json


from src.paths import resolve_workspace


ROOT = resolve_workspace()

OUTPUT_ROOT = ROOT / "reports" / "orchestration"


def resolve_output_root():

    expected = ROOT.resolve() / "reports" / "orchestration"

    if OUTPUT_ROOT.resolve() != expected:

        raise ValueError(
            "Unexpected orchestration output directory."
        )

    expected.mkdir(
        parents=True,
        exist_ok=True,
    )

    return expected


def build_execution_report(
    report,
    context,
    final_integrity_status,
):

    monitoring = context.monitoring_result

    quality = context.quality_gate

    result = {
        **report,

        "synthetic_operational_data": context.synthetic,

        "integrity": {
            "initial_verified": bool(
                context.initial_integrity
            ),
            "final_status": final_integrity_status,
            "verified_artifact_count": (
                context.final_integrity.get(
                    "verified_artifact_count",
                    0,
                )
            ),
            "original_artifacts_modified": (
                False
                if final_integrity_status == "verified"
                else None
            ),
        },

        "monitoring": {
            "run_id": monitoring.get("run_id"),
            "status": monitoring.get("monitoring_status"),
            "operational_status": monitoring.get(
                "operational_status"
            ),
            "alert_count": monitoring.get("alert_count"),
            "critical_count": monitoring.get(
                "critical_count"
            ),
            "warning_count": monitoring.get(
                "warning_count"
            ),
            "data_complete": monitoring.get(
                "data_complete"
            ),
            "files_generated": monitoring.get(
                "files_generated"
            ),
        },

        "quality_gate": {
            "scientific_gate_passed": quality.get(
                "scientific_gate_passed"
            ),
            "checks": quality.get("checks", {}),
            "failed_checks": quality.get(
                "failed_checks",
                [],
            ),
        },

        "raw_data_included": False,
        "personal_data_included": False,
        "individual_predictions_included": False,
        "automatic_retraining_allowed": False,
        "automatic_promotion_allowed": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "human_review_required": True,
    }

    if final_integrity_status != "verified":

        result["execution_status"] = "failed"

    return result


def run_pipeline(
    log_path=None,
    synthetic=False,
):

    if type(synthetic) is not bool:

        raise ValueError(
            "Synthetic flag must be boolean."
        )

    output_root = resolve_output_root()

    context = PipelineContext(
        log_path=log_path,
        synthetic=synthetic,
    )

    with pipeline_lock(
        output_root / ".pipeline.lock"
    ):

        engine = OrchestrationEngine(
            build_tasks(context)
        )

        final_integrity_status = "not_verified"

        try:

            report = engine.run()

        finally:

            if context.initial_integrity:

                try:

                    validate_final_integrity(context)

                    final_integrity_status = "verified"

                except Exception:

                    context.final_integrity = {}

                    final_integrity_status = "failed"

        result = build_execution_report(
            report,
            context,
            final_integrity_status,
        )

        destination = (
            output_root
            / f"{report['run_id']}.json"
        )

        if destination.exists():

            raise FileExistsError(
                "Orchestration report already exists."
            )

        result["report_path"] = (
            destination.relative_to(
                ROOT.resolve()
            ).as_posix()
        )

        write_json(
            destination,
            result,
        )

        return result


def main():

    parser = argparse.ArgumentParser(
        description=(
            "Run SmartRecruit AI academic "
            "MLOps orchestration."
        )
    )

    parser.add_argument(
        "--log",
        type=Path,
        default=None,
        help="Optional operational JSONL log.",
    )

    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="Identify synthetic operational data.",
    )

    args = parser.parse_args()

    try:

        result = run_pipeline(
            log_path=args.log,
            synthetic=args.synthetic,
        )

    except PipelineLockedError:

        print(
            "ORCHESTRATION BLOCKED: "
            "Another execution is active.",
            file=sys.stderr,
        )

        return 2

    except Exception:

        print(
            "ORCHESTRATION ERROR: "
            "Execution infrastructure failure.",
            file=sys.stderr,
        )

        return 1

    print(json.dumps(
        result,
        indent=4,
        allow_nan=False,
    ))

    if result["execution_status"] != "completed":

        print("ORCHESTRATION PIPELINE: FAILED")

        return 1

    print("ORCHESTRATION PIPELINE: PASS")

    return 0


if __name__ == "__main__":

    sys.exit(main())
