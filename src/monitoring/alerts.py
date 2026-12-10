"""Configurable monitoring alerts for SmartRecruit AI."""

import math

from dataclasses import dataclass, asdict
from datetime import datetime, timezone


POLICY_VERSION = "1.0.0"


@dataclass(frozen=True)
class AlertPolicy:

    min_attempts: int = 20

    error_warning: float = 5.0
    error_critical: float = 15.0

    latency_warning_ms: float = 15000.0
    latency_critical_ms: float = 45000.0

    retry_warning: float = 10.0
    retry_critical: float = 30.0

    fallback_warning: float = 20.0
    fallback_critical: float = 50.0

    drift_warning: float = 0.25
    drift_critical: float = 0.50

    target_warning: float = 0.10
    target_critical: float = 0.20

    def __post_init__(self):

        if (
            type(self.min_attempts) is not int
            or self.min_attempts < 1
        ):
            raise ValueError("Invalid minimum attempts.")

        thresholds = (
            (self.error_warning, self.error_critical, 100),
            (
                self.latency_warning_ms,
                self.latency_critical_ms,
                None,
            ),
            (self.retry_warning, self.retry_critical, 100),
            (
                self.fallback_warning,
                self.fallback_critical,
                100,
            ),
            (self.drift_warning, self.drift_critical, 1),
            (self.target_warning, self.target_critical, 1),
        )

        for warning, critical, maximum in thresholds:

            if (
                not math.isfinite(warning)
                or not math.isfinite(critical)
                or not 0 < warning < critical
                or (
                    maximum is not None
                    and critical > maximum
                )
            ):
                raise ValueError("Invalid alert thresholds.")


def threshold_alert(
    *,
    code,
    scope,
    value,
    warning,
    critical,
    unit,
    recommendation,
):

    if value is None:

        return None

    if (
        isinstance(value, bool)
        or not math.isfinite(value)
        or value < 0
    ):

        raise ValueError("Invalid metric value.")

    if value >= critical:

        severity = "critical"

    elif value >= warning:

        severity = "warning"

    else:

        return None

    return {
        "code": code,
        "scope": scope,
        "severity": severity,
        "observed_value": float(value),
        "trigger_threshold": (
            critical
            if severity == "critical"
            else warning
        ),
        "unit": unit,
        "recommendation": recommendation,
        "human_review_required": True,
    }


def overall_status(alerts, data_complete):

    if any(
        alert["severity"] == "critical"
        for alert in alerts
    ):

        return "critical"

    if any(
        alert["severity"] == "warning"
        for alert in alerts
    ):

        return "warning"

    if not data_complete:

        return "insufficient_data"

    return "healthy"


def evaluate_operational_alerts(
    metrics,
    policy=None,
):

    policy = policy or AlertPolicy()

    total = metrics["total_attempts"]

    if type(total) is not int or total < 0:

        raise ValueError("Invalid attempt count.")

    if total < policy.min_attempts:

        return {
            "scope": "provider_attempts",
            "status": "insufficient_data",
            "total_attempts": total,
            "data_complete": False,
            "alerts": [],
        }

    rules = (
        (
            "LLM_ERROR_RATE",
            metrics["error_rate_percent"],
            policy.error_warning,
            policy.error_critical,
            "percent",
            "Review provider errors and availability.",
        ),
        (
            "LLM_LATENCY_P95",
            metrics["latency_ms"]["p95"],
            policy.latency_warning_ms,
            policy.latency_critical_ms,
            "milliseconds",
            "Review provider latency and timeout policy.",
        ),
        (
            "LLM_RETRY_RATE",
            metrics["retry_rate_percent"],
            policy.retry_warning,
            policy.retry_critical,
            "percent",
            "Review retry frequency and transient errors.",
        ),
        (
            "LLM_FALLBACK_RATE",
            metrics["fallback_rate_percent"],
            policy.fallback_warning,
            policy.fallback_critical,
            "percent",
            "Review primary model availability.",
        ),
    )

    alerts = []

    data_complete = all(
        rule[1] is not None
        for rule in rules
    )

    for code, value, warning, critical, unit, action in rules:

        if (
            unit == "percent"
            and value is not None
            and value > 100
        ):

            raise ValueError("Invalid percentage.")

        alert = threshold_alert(
            code=code,
            scope="provider_attempts",
            value=value,
            warning=warning,
            critical=critical,
            unit=unit,
            recommendation=action,
        )

        if alert is not None:

            alerts.append(alert)

    return {
        "scope": "provider_attempts",
        "status": overall_status(
            alerts,
            data_complete,
        ),
        "total_attempts": total,
        "data_complete": data_complete,
        "alerts": alerts,
    }


def evaluate_drift_alerts(
    comparison,
    *,
    scope,
    policy=None,
):

    policy = policy or AlertPolicy()

    if scope not in (
        "train_vs_validation",
        "train_vs_test",
    ):

        raise ValueError("Invalid historical scope.")

    alerts = []

    drift_share = comparison["drift_share"]

    target = comparison["target_distribution"]

    target_change = (
        target["absolute_change"]
        if target is not None
        else None
    )

    for value in (drift_share, target_change):

        if value is not None and not 0 <= value <= 1:

            raise ValueError("Invalid drift proportion.")

    rules = (
        (
            "FEATURE_DRIFT",
            drift_share,
            policy.drift_warning,
            policy.drift_critical,
            "Review historical feature distributions.",
        ),
        (
            "TARGET_PREVALENCE_SHIFT",
            target_change,
            policy.target_warning,
            policy.target_critical,
            "Review historical target prevalence.",
        ),
    )

    for code, value, warning, critical, action in rules:

        alert = threshold_alert(
            code=code,
            scope=scope,
            value=value,
            warning=warning,
            critical=critical,
            unit="proportion",
            recommendation=action,
        )

        if alert is not None:

            alerts.append(alert)

    missing_count = len(
        comparison["missingness_alerts"]
    )

    if missing_count:

        alerts.append({
            "code": "MISSINGNESS_SHIFT",
            "scope": scope,
            "severity": "warning",
            "observed_value": missing_count,
            "trigger_threshold": 1,
            "unit": "features",
            "recommendation": (
                "Review changes in feature missingness."
            ),
            "human_review_required": True,
        })

    insufficient_count = len(
        comparison["insufficient_features"]
    )

    data_complete = (
        insufficient_count == 0
        and drift_share is not None
        and target_change is not None
    )

    return {
        "scope": scope,
        "status": overall_status(
            alerts,
            data_complete,
        ),
        "data_complete": data_complete,
        "insufficient_feature_count": insufficient_count,
        "alerts": alerts,
    }


def build_alert_report(
    operational_report,
    historical_report,
    policy=None,
):

    policy = policy or AlertPolicy()

    operational = evaluate_operational_alerts(
        operational_report["overall"],
        policy,
    )

    invalid_lines = operational_report.get(
        "invalid_lines", 0
    )

    if (
        type(invalid_lines) is not int
        or invalid_lines < 0
    ):
        raise ValueError("Invalid malformed record count.")

    if invalid_lines:

        operational["alerts"].append({
            "code": "INVALID_OPERATIONAL_RECORDS",
            "scope": "provider_attempts",
            "severity": "warning",
            "observed_value": invalid_lines,
            "trigger_threshold": 1,
            "unit": "records",
            "recommendation": (
                "Review malformed monitoring records."
            ),
            "human_review_required": True,
        })

        operational["data_complete"] = False

        operational["status"] = overall_status(
            operational["alerts"],
            operational["data_complete"],
        )

    historical = {}

    for scope in (
        "train_vs_validation",
        "train_vs_test",
    ):

        historical[scope] = evaluate_drift_alerts(
            historical_report["comparisons"][scope],
            scope=scope,
            policy=policy,
        )

    sections = [
        operational,
        *historical.values(),
    ]

    alerts = [
        alert
        for section in sections
        for alert in section["alerts"]
    ]

    alerts.sort(
        key=lambda alert: (
            alert["severity"] != "critical",
            alert["scope"],
            alert["code"],
        )
    )

    data_complete = all(
        section["data_complete"]
        for section in sections
    )

    return {
        "schema_version": "1.0.0",
        "policy_version": POLICY_VERSION,
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "policy": asdict(policy),
        "status": overall_status(
            alerts,
            data_complete,
        ),
        "data_complete": data_complete,
        "alert_count": len(alerts),
        "critical_count": sum(
            alert["severity"] == "critical"
            for alert in alerts
        ),
        "warning_count": sum(
            alert["severity"] == "warning"
            for alert in alerts
        ),
        "operational": operational,
        "historical": historical,
        "alerts": alerts,
        "historical_alerts_are_live_incidents": False,
        "raw_data_included": False,
        "personal_data_included": False,
        "automatic_retraining_allowed": False,
        "automatic_promotion_allowed": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "human_review_required": True,
    }
