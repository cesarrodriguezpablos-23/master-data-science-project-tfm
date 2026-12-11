"""Integrated monitoring pipeline for SmartRecruit AI."""

import argparse
import json
import os

from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from uuid import uuid4

from src.monitoring.operational_metrics import (
    build_operational_report,
)

from src.monitoring.historical_drift import (
    build_historical_report,
)

from src.monitoring.retraining import assess_retraining

from src.monitoring.alerts import (
    AlertPolicy,
    build_alert_report,
)


from src.paths import resolve_workspace


ROOT = resolve_workspace()

OUTPUT_ROOT = ROOT / "reports" / "monitoring"

DEFAULT_LOG = ROOT / "logs" / "operations.jsonl"

SCHEMA_VERSION = "1.0.0"


def atomic_write(path, content):

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary_path = None

    try:

        with NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=path.parent,
            delete=False,
        ) as stream:

            temporary_path = Path(stream.name)

            stream.write(content)
            stream.flush()

            os.fsync(stream.fileno())

        os.replace(
            temporary_path,
            path,
        )

    finally:

        if temporary_path is not None:

            temporary_path.unlink(
                missing_ok=True
            )


def write_json(path, report):

    content = json.dumps(
        report,
        indent=4,
        ensure_ascii=False,
        allow_nan=False,
    )

    atomic_write(
        path,
        content + "\n",
    )


def format_metric(value, suffix=""):

    if value is None:

        return "Not available"

    return f"{value:.2f}{suffix}"


def build_markdown_summary(
    operational,
    historical,
    alerts,
    run_id,
    generated_at,
):

    metrics = operational["overall"]

    lines = [
        "# SmartRecruit AI - Monitoring Report",
        "",
        f"- Run ID: `{run_id}`",
        f"- Generated at UTC: {generated_at}",
        f"- Schema version: {SCHEMA_VERSION}",
        (
            "- Synthetic operational data: "
            f"{operational['synthetic_operational_data']}"
        ),
        "",
        "## Executive summary",
        "",
        f"- Global status: **{alerts['status'].upper()}**",
        (
            "- Operational status: "
            f"**{alerts['operational']['status'].upper()}**"
        ),
        f"- Total alerts: {alerts['alert_count']}",
        f"- Critical alerts: {alerts['critical_count']}",
        f"- Warning alerts: {alerts['warning_count']}",
        f"- Data complete: {alerts['data_complete']}",
        "- Deployment decision: **NO-GO**",
        "",
        "## Operational monitoring",
        "",
        "Metrics represent provider attempts, not user requests.",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Total attempts | {metrics['total_attempts']} |",
        f"| Successful attempts | {metrics['successful_attempts']} |",
        f"| Failed attempts | {metrics['failed_attempts']} |",
        (
            "| Error rate | "
            f"{format_metric(metrics['error_rate_percent'], '%')} |"
        ),
        (
            "| Retry rate | "
            f"{format_metric(metrics['retry_rate_percent'], '%')} |"
        ),
        (
            "| Fallback rate | "
            f"{format_metric(metrics['fallback_rate_percent'], '%')} |"
        ),
        (
            "| Latency P95 | "
            f"{format_metric(metrics['latency_ms']['p95'], ' ms')} |"
        ),
        f"| Invalid records | {operational['invalid_lines']} |",
        f"| Files read | {operational['files_read']} |",
        "",
        "## Historical data drift",
        "",
        "Historical replay is not live production monitoring.",
        "",
        f"- Experiment: {historical['experiment']}",
        f"- Gold rows: {historical['total_gold_rows']}",
        "",
        "| Comparison | Drifted features | Drift share | Status |",
        "|---|---:|---:|---|",
    ]

    for scope in (
        "train_vs_validation",
        "train_vs_test",
    ):

        comparison = historical["comparisons"][scope]

        share = comparison["drift_share"]

        formatted_share = format_metric(
            share * 100 if share is not None else None,
            "%",
        )

        status = alerts["historical"][scope]["status"]

        lines.append(
            f"| {scope} "
            f"| {comparison['drifted_feature_count']}"
            f"/{comparison['evaluated_features']} "
            f"| {formatted_share} "
            f"| {status} |"
        )

    lines.extend([
        "",
        "## Alerts",
        "",
    ])

    if not alerts["alerts"]:

        lines.append("No alerts triggered.")

    else:

        lines.extend([
            "| Severity | Scope | Code | Observed value |",
            "|---|---|---|---:|",
        ])

        for alert in alerts["alerts"]:

            lines.append(
                f"| {alert['severity']} "
                f"| {alert['scope']} "
                f"| {alert['code']} "
                f"| {alert['observed_value']:.4f} "
                f"{alert['unit']} |"
            )

    lines.extend([
        "",
        "## Governance",
        "",
        "- Deployment approved: False",
        "- Deployment decision: NO-GO",
        "- Automatic retraining allowed: False",
        "- Automatic promotion allowed: False",
        "- Human review required: True",
        "- Raw data included: False",
        "- Individual predictions included: False",
        "",
        "## Limitations",
        "",
        "- Historical alerts are not live incidents.",
        "- Thresholds are initial engineering policies.",
        "- Operational metrics cover retained log files only.",
        "- Concurrent log rotation may affect completeness.",
        "- Target prevalence change does not establish concept drift.",
        "- Monitoring does not authorize hiring decisions.",
        "",
    ])

    return "\n".join(lines)


def run_monitoring(
    log_path=None,
    policy=None,
    synthetic=False,
):

    if type(synthetic) is not bool:

        raise ValueError("Synthetic flag must be boolean.")

    policy = policy or AlertPolicy()

    if log_path is None:

        configured_log = os.getenv(
            "SMARTRECRUIT_MONITORING_LOG",
            "",
        ).strip()

        log_path = (
            Path(configured_log)
            if configured_log
            else DEFAULT_LOG
        )

    run_id = uuid4().hex

    generated_at = datetime.now(
        timezone.utc
    ).isoformat()

    operational = build_operational_report(
        log_path
    )

    historical = build_historical_report()

    alerts = build_alert_report(
        operational,
        historical,
        policy,
    )

    for report in (
        operational,
        historical,
        alerts,
    ):

        report["monitoring_run_id"] = run_id

        report["synthetic_operational_data"] = synthetic

    retraining = assess_retraining(alerts)
    retraining["synthetic_operational_data"] = synthetic

    summary = build_markdown_summary(
        operational,
        historical,
        alerts,
        run_id,
        generated_at,
    )

    output_root = OUTPUT_ROOT.resolve()

    expected_root = (
        ROOT / "reports" / "monitoring"
    ).resolve()

    if output_root != expected_root:

        raise ValueError(
            "Unexpected monitoring output directory."
        )

    if output_root != ROOT.resolve() / "reports" / "monitoring":

        raise ValueError(
            "Redirected monitoring directory."
        )

    output = output_root / run_id

    output_root.mkdir(
        parents=True,
        exist_ok=True,
    )

    with TemporaryDirectory(
        prefix=".pending-",
        dir=output_root,
    ) as directory:

        staging = Path(directory) / run_id

        staging.mkdir(exist_ok=False)

        write_json(
            staging / "operational_metrics.json",
            operational,
        )

        write_json(
            staging / "historical_drift.json",
            historical,
        )

        write_json(
            staging / "alerts.json",
            alerts,
        )

        write_json(
            staging / "retraining_assessment.json",
            retraining,
        )

        atomic_write(
            staging / "monitoring_summary.md",
            summary,
        )

        if output.exists():

            raise FileExistsError(
                "Monitoring run already exists."
            )

        os.rename(staging, output)

    return {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "generated_at_utc": generated_at,
        "execution_status": "completed",
        "synthetic_operational_data": synthetic,
        "output_directory": str(
            output.relative_to(ROOT.resolve())
        ),
        "files_generated": 5,
        "retraining_primary_action": retraining["primary_action"],
        "retraining_authorized": False,
        "operational_status": (
            alerts["operational"]["status"]
        ),
        "monitoring_status": alerts["status"],
        "data_complete": alerts["data_complete"],
        "alert_count": alerts["alert_count"],
        "critical_count": alerts["critical_count"],
        "warning_count": alerts["warning_count"],
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "human_review_required": True,
    }


def main():

    parser = argparse.ArgumentParser(
        description="Run SmartRecruit AI monitoring."
    )

    parser.add_argument(
        "--log",
        type=Path,
        default=None,
        help="Optional operational JSONL log path.",
    )

    parser.add_argument(
        "--synthetic",
        action="store_true",
        help="Identify synthetic operational test data.",
    )

    args = parser.parse_args()

    result = run_monitoring(
        log_path=args.log,
        synthetic=args.synthetic,
    )

    print(json.dumps(
        result,
        indent=4,
        allow_nan=False,
    ))

    print("\nMONITORING PIPELINE: PASS")


if __name__ == "__main__":

    main()
