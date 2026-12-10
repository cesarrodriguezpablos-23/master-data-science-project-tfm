"""Automated tests for monitoring alert policies."""

import json

import pytest

from src.monitoring.alerts import (
    AlertPolicy,
    threshold_alert,
    overall_status,
    evaluate_operational_alerts,
    evaluate_drift_alerts,
    build_alert_report,
)


@pytest.fixture
def metrics():

    return {
        "total_attempts": 100,
        "error_rate_percent": 0.0,
        "retry_rate_percent": 0.0,
        "fallback_rate_percent": 0.0,
        "latency_ms": {
            "p95": 1000.0,
        },
    }


@pytest.fixture
def comparison():

    return {
        "drift_share": 0.0,
        "target_distribution": {
            "absolute_change": 0.0,
        },
        "missingness_alerts": [],
        "insufficient_features": [],
    }


def test_default_policy():

    policy = AlertPolicy()

    assert policy.min_attempts == 20
    assert policy.error_warning == 5
    assert policy.error_critical == 15
    assert policy.drift_critical == 0.5


@pytest.mark.parametrize(
    "minimum",
    [0, -1, 1.5, True],
)
def test_invalid_minimum_attempts(minimum):

    with pytest.raises(ValueError):

        AlertPolicy(min_attempts=minimum)


@pytest.mark.parametrize(
    "changes",
    [
        {"error_warning": 0},
        {"error_warning": 15},
        {"error_critical": 101},
        {"latency_warning_ms": -1},
        {"latency_critical_ms": float("inf")},
        {"retry_warning": float("nan")},
        {"fallback_critical": 101},
        {"drift_critical": 1.1},
        {"target_critical": 0.05},
    ],
)
def test_invalid_policy_thresholds(changes):

    with pytest.raises(ValueError):

        AlertPolicy(**changes)


@pytest.mark.parametrize(
    "value, expected",
    [
        (None, None),
        (0, None),
        (4.999, None),
        (5, "warning"),
        (14.999, "warning"),
        (15, "critical"),
        (100, "critical"),
    ],
)
def test_threshold_boundaries(value, expected):

    alert = threshold_alert(
        code="TEST",
        scope="test",
        value=value,
        warning=5,
        critical=15,
        unit="percent",
        recommendation="Review.",
    )

    if expected is None:

        assert alert is None

    else:

        assert alert["severity"] == expected

        assert alert["trigger_threshold"] == (
            15 if expected == "critical" else 5
        )

        assert alert["human_review_required"] is True


@pytest.mark.parametrize(
    "value",
    [
        -1,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
    ],
)
def test_invalid_metric_values(value):

    with pytest.raises(ValueError):

        threshold_alert(
            code="TEST",
            scope="test",
            value=value,
            warning=5,
            critical=15,
            unit="percent",
            recommendation="Review.",
        )


@pytest.mark.parametrize(
    "severities, complete, expected",
    [
        ([], True, "healthy"),
        ([], False, "insufficient_data"),
        (["warning"], True, "warning"),
        (["critical"], True, "critical"),
        (["warning", "critical"], True, "critical"),
        (["critical"], False, "critical"),
        (["warning"], False, "warning"),
    ],
)
def test_status_precedence(
    severities,
    complete,
    expected,
):

    alerts = [
        {"severity": severity}
        for severity in severities
    ]

    assert overall_status(
        alerts,
        complete,
    ) == expected


def test_healthy_operations(metrics):

    report = evaluate_operational_alerts(metrics)

    assert report["status"] == "healthy"
    assert report["data_complete"] is True
    assert report["alerts"] == []


@pytest.mark.parametrize("total", [0, 1, 19])
def test_insufficient_operations(metrics, total):

    metrics["total_attempts"] = total

    report = evaluate_operational_alerts(metrics)

    assert report["status"] == "insufficient_data"
    assert report["data_complete"] is False
    assert report["alerts"] == []


def test_minimum_sample_boundary(metrics):

    metrics["total_attempts"] = 20

    report = evaluate_operational_alerts(metrics)

    assert report["status"] == "healthy"


@pytest.mark.parametrize(
    "total",
    [-1, 1.5, True],
)
def test_invalid_attempt_count(metrics, total):

    metrics["total_attempts"] = total

    with pytest.raises(ValueError):

        evaluate_operational_alerts(metrics)


@pytest.mark.parametrize(
    "key, value, code, severity",
    [
        (
            "error_rate_percent",
            5,
            "LLM_ERROR_RATE",
            "warning",
        ),
        (
            "error_rate_percent",
            15,
            "LLM_ERROR_RATE",
            "critical",
        ),
        (
            "retry_rate_percent",
            10,
            "LLM_RETRY_RATE",
            "warning",
        ),
        (
            "retry_rate_percent",
            30,
            "LLM_RETRY_RATE",
            "critical",
        ),
        (
            "fallback_rate_percent",
            20,
            "LLM_FALLBACK_RATE",
            "warning",
        ),
        (
            "fallback_rate_percent",
            50,
            "LLM_FALLBACK_RATE",
            "critical",
        ),
    ],
)
def test_operational_thresholds(
    metrics,
    key,
    value,
    code,
    severity,
):

    metrics[key] = value

    report = evaluate_operational_alerts(metrics)

    assert report["status"] == severity
    assert len(report["alerts"]) == 1
    assert report["alerts"][0]["code"] == code


@pytest.mark.parametrize(
    "latency, expected",
    [
        (14999, "healthy"),
        (15000, "warning"),
        (44999, "warning"),
        (45000, "critical"),
    ],
)
def test_latency_thresholds(
    metrics,
    latency,
    expected,
):

    metrics["latency_ms"]["p95"] = latency

    report = evaluate_operational_alerts(metrics)

    assert report["status"] == expected


def test_invalid_percentage(metrics):

    metrics["error_rate_percent"] = 101

    with pytest.raises(
        ValueError,
        match="percentage",
    ):

        evaluate_operational_alerts(metrics)


def test_missing_operational_metric(metrics):

    metrics["error_rate_percent"] = None

    report = evaluate_operational_alerts(metrics)

    assert report["status"] == "insufficient_data"
    assert report["data_complete"] is False


def test_custom_policy(metrics):

    metrics["error_rate_percent"] = 3

    policy = AlertPolicy(
        error_warning=2,
        error_critical=4,
    )

    report = evaluate_operational_alerts(
        metrics,
        policy,
    )

    assert report["status"] == "warning"


def test_stable_drift(comparison):

    report = evaluate_drift_alerts(
        comparison,
        scope="train_vs_test",
    )

    assert report["status"] == "healthy"
    assert report["alerts"] == []


@pytest.mark.parametrize(
    "share, expected",
    [
        (0.249, "healthy"),
        (0.25, "warning"),
        (0.499, "warning"),
        (0.50, "critical"),
    ],
)
def test_drift_thresholds(
    comparison,
    share,
    expected,
):

    comparison["drift_share"] = share

    report = evaluate_drift_alerts(
        comparison,
        scope="train_vs_test",
    )

    assert report["status"] == expected


@pytest.mark.parametrize(
    "change, expected",
    [
        (0.099, "healthy"),
        (0.10, "warning"),
        (0.199, "warning"),
        (0.20, "critical"),
    ],
)
def test_target_thresholds(
    comparison,
    change,
    expected,
):

    comparison["target_distribution"][
        "absolute_change"
    ] = change

    report = evaluate_drift_alerts(
        comparison,
        scope="train_vs_validation",
    )

    assert report["status"] == expected


def test_missingness_alert(comparison):

    comparison["missingness_alerts"] = [
        "job_age_days",
        "required_tools_count",
    ]

    report = evaluate_drift_alerts(
        comparison,
        scope="train_vs_test",
    )

    assert report["status"] == "warning"

    alert = report["alerts"][0]

    assert alert["code"] == "MISSINGNESS_SHIFT"
    assert alert["observed_value"] == 2


def test_insufficient_features(comparison):

    comparison["insufficient_features"] = [
        "job_age_days",
    ]

    report = evaluate_drift_alerts(
        comparison,
        scope="train_vs_test",
    )

    assert report["status"] == "insufficient_data"
    assert report["insufficient_feature_count"] == 1


def test_missing_target(comparison):

    comparison["target_distribution"] = None

    report = evaluate_drift_alerts(
        comparison,
        scope="train_vs_test",
    )

    assert report["status"] == "insufficient_data"


def test_missing_drift_share(comparison):

    comparison["drift_share"] = None

    report = evaluate_drift_alerts(
        comparison,
        scope="train_vs_test",
    )

    assert report["status"] == "insufficient_data"


@pytest.mark.parametrize(
    "value",
    [-0.1, 1.1, float("nan")],
)
def test_invalid_drift_proportion(
    comparison,
    value,
):

    comparison["drift_share"] = value

    with pytest.raises(ValueError):

        evaluate_drift_alerts(
            comparison,
            scope="train_vs_test",
        )


def test_invalid_historical_scope(comparison):

    with pytest.raises(ValueError):

        evaluate_drift_alerts(
            comparison,
            scope="production",
        )


def test_combined_alert_report(metrics):

    metrics.update({
        "error_rate_percent": 20,
        "retry_rate_percent": 15,
        "fallback_rate_percent": 30,
        "latency_ms": {"p95": 48025},
    })

    historical = {
        "comparisons": {
            "train_vs_validation": {
                "drift_share": 0.50,
                "target_distribution": {
                    "absolute_change": 0.2181,
                },
                "missingness_alerts": [],
                "insufficient_features": [],
            },
            "train_vs_test": {
                "drift_share": 0.625,
                "target_distribution": {
                    "absolute_change": 0.1957,
                },
                "missingness_alerts": [],
                "insufficient_features": [],
            },
        },
    }

    report = build_alert_report(
        {"overall": metrics},
        historical,
    )

    assert report["status"] == "critical"
    assert report["alert_count"] == 8
    assert report["critical_count"] == 5
    assert report["warning_count"] == 3
    assert report["data_complete"] is True

    severities = [
        alert["severity"]
        for alert in report["alerts"]
    ]

    assert severities == (
        ["critical"] * 5 + ["warning"] * 3
    )


def test_healthy_combined_report(
    metrics,
    comparison,
):

    report = build_alert_report(
        {"overall": metrics},
        {
            "comparisons": {
                "train_vs_validation": comparison,
                "train_vs_test": comparison,
            },
        },
    )

    assert report["status"] == "healthy"
    assert report["alert_count"] == 0


def test_combined_insufficient_data(
    metrics,
    comparison,
):

    metrics["total_attempts"] = 0

    report = build_alert_report(
        {"overall": metrics},
        {
            "comparisons": {
                "train_vs_validation": comparison,
                "train_vs_test": comparison,
            },
        },
    )

    assert report["status"] == "insufficient_data"
    assert report["data_complete"] is False


def test_report_privacy_and_governance(
    metrics,
    comparison,
):

    metrics["private_prompt"] = "SECRET_PROMPT"

    comparison["candidate_id"] = "PRIVATE_CANDIDATE"

    report = build_alert_report(
        {"overall": metrics},
        {
            "comparisons": {
                "train_vs_validation": comparison,
                "train_vs_test": comparison,
            },
        },
    )

    encoded = json.dumps(
        report,
        allow_nan=False,
    )

    assert "SECRET_PROMPT" not in encoded
    assert "PRIVATE_CANDIDATE" not in encoded

    assert report["raw_data_included"] is False
    assert report["personal_data_included"] is False
    assert report["deployment_approved"] is False
    assert report["deployment_decision"] == "NO-GO"
    assert report["automatic_retraining_allowed"] is False
    assert report["automatic_promotion_allowed"] is False
    assert report["human_review_required"] is True

    assert (
        report["historical_alerts_are_live_incidents"]
        is False
    )
