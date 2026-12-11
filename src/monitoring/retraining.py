"""Controlled retraining assessment for SmartRecruit AI."""

from datetime import datetime, timezone

POLICY_VERSION = "1.0.0"


def assess_retraining(alert_report):
    """Assess monitoring evidence without modifying models."""

    if not isinstance(alert_report, dict):
        raise ValueError("Invalid monitoring report.")

    if alert_report.get("deployment_decision") != "NO-GO":
        raise ValueError("Invalid deployment governance.")

    if alert_report.get("deployment_approved") is not False:
        raise ValueError("Deployment approval is forbidden.")

    if alert_report.get("automatic_retraining_allowed") is not False:
        raise ValueError("Automatic retraining is forbidden.")

    if alert_report.get("historical_alerts_are_live_incidents") is not False:
        raise ValueError("Historical evidence must not be treated as live.")

    complete = alert_report.get("data_complete")

    if type(complete) is not bool:
        raise ValueError("Invalid data completeness flag.")

    alerts = alert_report.get("alerts")

    if not isinstance(alerts, list):
        raise ValueError("Invalid alerts collection.")

    operational = []
    historical = []

    for alert in alerts:
        if not isinstance(alert, dict):
            raise ValueError("Invalid alert record.")

        scope = alert.get("scope")
        severity = alert.get("severity")
        code = alert.get("code")

        if severity not in {"warning", "critical"}:
            raise ValueError("Invalid alert severity.")

        if not isinstance(code, str) or not code:
            raise ValueError("Invalid alert code.")

        if scope in {"train_vs_validation", "train_vs_test"}:
            historical.append(alert)
        elif scope == "provider_attempts":
            operational.append(alert)
        else:
            raise ValueError("Unknown alert scope.")

    actions = []

    if not complete:
        actions.append("REVIEW_DATA_QUALITY")

    if operational:
        actions.append("REVIEW_INFRASTRUCTURE")

    if historical:
        actions.append("REVIEW_MODEL_STABILITY")

    if not actions:
        actions.append("CONTINUE_MONITORING")

    return {
        "schema_version": "1.0.0",
        "policy_version": POLICY_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "monitoring_run_id": alert_report.get("monitoring_run_id"),
        "data_complete": complete,
        "operational_alert_count": len(operational),
        "historical_alert_count": len(historical),
        "recommended_actions": actions,
        "primary_action": actions[0],
        "model_review_recommended": bool(historical),
        "live_model_degradation_confirmed": False,
        "retraining_authorized": False,
        "retraining_executed": False,
        "automatic_retraining_allowed": False,
        "automatic_promotion_allowed": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "human_review_required": True,
        "raw_data_included": False,
        "personal_data_included": False,
    }
