"""Tests for the controlled retraining policy."""

import pytest

from src.monitoring.retraining import assess_retraining


def make_report(complete=True, alerts=None):
    return {
        "deployment_decision": "NO-GO",
        "deployment_approved": False,
        "automatic_retraining_allowed": False,
        "historical_alerts_are_live_incidents": False,
        "data_complete": complete,
        "monitoring_run_id": "synthetic-test",
        "alerts": alerts if alerts is not None else [],
    }


def make_alert(scope, severity="warning"):
    return {
        "scope": scope,
        "severity": severity,
        "code": "SYNTHETIC_ALERT",
    }


@pytest.mark.parametrize(
    "complete,scopes,expected",
    [
        (True, [], ["CONTINUE_MONITORING"]),
        (False, [], ["REVIEW_DATA_QUALITY"]),
        (
            True,
            ["provider_attempts"],
            ["REVIEW_INFRASTRUCTURE"],
        ),
        (
            True,
            ["train_vs_validation"],
            ["REVIEW_MODEL_STABILITY"],
        ),
        (
            True,
            ["train_vs_test"],
            ["REVIEW_MODEL_STABILITY"],
        ),
        (
            True,
            ["provider_attempts", "train_vs_test"],
            ["REVIEW_INFRASTRUCTURE", "REVIEW_MODEL_STABILITY"],
        ),
        (
            False,
            ["provider_attempts", "train_vs_test"],
            [
                "REVIEW_DATA_QUALITY",
                "REVIEW_INFRASTRUCTURE",
                "REVIEW_MODEL_STABILITY",
            ],
        ),
    ],
)
def test_retraining_decisions(complete, scopes, expected):
    report = make_report(
        complete,
        [make_alert(scope) for scope in scopes],
    )

    result = assess_retraining(report)

    assert result["recommended_actions"] == expected
    assert result["primary_action"] == expected[0]
    assert result["monitoring_run_id"] == "synthetic-test"

    assert result["deployment_decision"] == "NO-GO"
    assert result["deployment_approved"] is False
    assert result["retraining_authorized"] is False
    assert result["retraining_executed"] is False
    assert result["automatic_retraining_allowed"] is False
    assert result["automatic_promotion_allowed"] is False
    assert result["human_review_required"] is True
    assert result["live_model_degradation_confirmed"] is False
    assert result["raw_data_included"] is False
    assert result["personal_data_included"] is False

    historical = sum(
        scope.startswith("train_vs_") for scope in scopes
    )

    assert result["historical_alert_count"] == historical
    assert result["model_review_recommended"] == bool(historical)
    assert result["operational_alert_count"] == (
        len(scopes) - historical
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("deployment_decision", "GO"),
        ("deployment_approved", True),
        ("automatic_retraining_allowed", True),
        ("historical_alerts_are_live_incidents", True),
        ("data_complete", None),
        ("data_complete", 1),
        ("alerts", None),
        ("alerts", {}),
    ],
)
def test_invalid_reports(field, value):
    report = make_report()
    report[field] = value

    with pytest.raises(ValueError):
        assess_retraining(report)


@pytest.mark.parametrize(
    "alert",
    [
        None,
        {},
        make_alert("unknown"),
        make_alert("provider_attempts", "invalid"),
        {
            "scope": "provider_attempts",
            "severity": "critical",
            "code": "",
        },
    ],
)
def test_invalid_alerts(alert):
    with pytest.raises(ValueError):
        assess_retraining(make_report(alerts=[alert]))


def test_invalid_report_type():
    with pytest.raises(ValueError):
        assess_retraining(None)


def test_critical_historical_alert():
    report = make_report(
        alerts=[make_alert("train_vs_test", "critical")]
    )

    result = assess_retraining(report)

    assert result["model_review_recommended"] is True
    assert result["retraining_authorized"] is False
    assert result["live_model_degradation_confirmed"] is False
