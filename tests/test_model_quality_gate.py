"""Tests for scientific model governance."""

import json
from pathlib import Path

import pytest

from src.model_quality_gate import evaluate_quality_gate


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def reports():
    final = {
        "test": {
            "average_precision": 0.30,
            "roc_auc": 0.75,
            "brier_score": 0.10,
        },
        "baseline_test": {
            "average_precision": 0.10,
            "brier_score": 0.15,
        },
    }

    analysis = {
        "bootstrap": {
            "ap_improvement_vs_baseline": {
                "lower_95": 0.05,
                "upper_95": 0.35,
            }
        }
    }

    return final, analysis


def test_all_scientific_checks_pass(reports):
    result = evaluate_quality_gate(*reports)

    assert result["scientific_gate_passed"] is True
    assert all(result["checks"].values())
    assert result["failed_checks"] == []


def test_production_blocked_even_when_checks_pass(reports):
    result = evaluate_quality_gate(*reports)

    assert result["deployment_approved"] is False
    assert result["production_promotion_allowed"] is False
    assert result["deployment_decision"] == "NO-GO"
    assert result["human_review_required"] is True


def test_average_precision_below_baseline(reports):
    final, analysis = reports

    final["test"]["average_precision"] = 0.05

    result = evaluate_quality_gate(final, analysis)

    assert not result["checks"][
        "average_precision_above_baseline"
    ]

    assert not result["scientific_gate_passed"]


def test_confidence_interval_crosses_zero(reports):
    final, analysis = reports

    analysis["bootstrap"][
        "ap_improvement_vs_baseline"
    ]["lower_95"] = -0.02

    result = evaluate_quality_gate(final, analysis)

    assert not result["checks"][
        "statistically_positive_improvement"
    ]


def test_confidence_interval_starts_at_zero(reports):
    final, analysis = reports

    analysis["bootstrap"][
        "ap_improvement_vs_baseline"
    ]["lower_95"] = 0.0

    result = evaluate_quality_gate(final, analysis)

    assert not result["scientific_gate_passed"]


def test_roc_auc_equal_to_random(reports):
    final, analysis = reports

    final["test"]["roc_auc"] = 0.5

    result = evaluate_quality_gate(final, analysis)

    assert not result["checks"]["roc_auc_above_random"]


def test_brier_score_worse_than_baseline(reports):
    final, analysis = reports

    final["test"]["brier_score"] = 0.20

    result = evaluate_quality_gate(final, analysis)

    assert not result["checks"][
        "brier_not_worse_than_baseline"
    ]


@pytest.mark.parametrize(
    "value",
    [float("nan"), float("inf"), float("-inf")],
)
def test_non_finite_metrics_rejected(reports, value):
    final, analysis = reports

    final["test"]["average_precision"] = value

    with pytest.raises(ValueError, match="Non-finite"):
        evaluate_quality_gate(final, analysis)


@pytest.mark.parametrize("value", [-0.1, 1.1])
def test_invalid_metric_range(reports, value):
    final, analysis = reports

    final["test"]["roc_auc"] = value

    with pytest.raises(ValueError, match="outside valid range"):
        evaluate_quality_gate(final, analysis)


@pytest.mark.parametrize(
    "lower,upper",
    [
        (0.5, 0.1),
        (-1.1, 0.5),
        (0.1, 1.1),
    ],
)
def test_invalid_confidence_interval(reports, lower, upper):
    final, analysis = reports

    analysis["bootstrap"][
        "ap_improvement_vs_baseline"
    ] = {
        "lower_95": lower,
        "upper_95": upper,
    }

    with pytest.raises(ValueError, match="confidence interval"):
        evaluate_quality_gate(final, analysis)


def test_missing_metric_rejected(reports):
    final, analysis = reports

    del final["test"]["average_precision"]

    with pytest.raises(KeyError):
        evaluate_quality_gate(final, analysis)


def test_original_tfm_scientific_decision():
    root = ROOT / "reports" / "metrics"

    final = json.loads(
        (root / "final_evaluation.json")
        .read_text(encoding="utf-8-sig")
    )

    analysis = json.loads(
        (root / "model_analysis.json")
        .read_text(encoding="utf-8-sig")
    )

    result = evaluate_quality_gate(final, analysis)

    assert result["scientific_gate_passed"] is False

    assert set(result["failed_checks"]) == {
        "statistically_positive_improvement",
        "brier_not_worse_than_baseline",
    }

    assert result["deployment_decision"] == "NO-GO"
    assert result["deployment_approved"] is False
    assert result["production_promotion_allowed"] is False
