"""Independent tests for academic champion/challenger governance."""

import copy

import pytest

from src.champion_challenger import (
    METRICS,
    finite_number,
    validate_partition,
    compare_metric,
    compare_models,
)


@pytest.fixture
def reports():

    baseline = {
        "rows": 100,
        "positive_rate": 0.20,
        "threshold": 0.50,
        "average_precision": 0.20,
        "roc_auc": 0.50,
        "balanced_accuracy": 0.50,
        "accuracy": 0.80,
        "precision": 0.0,
        "recall": 0.0,
        "f1": 0.0,
        "brier_score": 0.20,
        "log_loss": 0.60,
        "confusion_matrix": {
            "tn": 80,
            "fp": 0,
            "fn": 20,
            "tp": 0,
        },
    }

    challenger = {
        "rows": 100,
        "positive_rate": 0.20,
        "threshold": 0.50,
        "average_precision": 0.40,
        "roc_auc": 0.75,
        "balanced_accuracy": 0.75,
        "accuracy": 0.84,
        "precision": 0.60,
        "recall": 0.60,
        "f1": 0.60,
        "brier_score": 0.15,
        "log_loss": 0.40,
        "confusion_matrix": {
            "tn": 72,
            "fp": 8,
            "fn": 8,
            "tp": 12,
        },
    }

    final = {
        "experiment": "B",
        "selected_model": "random_forest",
        "test_period": "2025",
        "test_evaluated": True,
        "baseline_test": baseline,
        "test": challenger,
        "average_precision_absolute_improvement": 0.20,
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


@pytest.mark.parametrize(
    "value",
    [0, 1, -1, 0.25, 100],
)
def test_finite_number_accepts_valid_values(value):

    assert finite_number(value, "test") == float(value)


@pytest.mark.parametrize(
    "value",
    [
        True,
        False,
        None,
        "0.5",
        [],
        {},
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_finite_number_rejects_invalid_values(value):

    with pytest.raises(ValueError):

        finite_number(value, "test")


def test_valid_partition(reports):

    final, _ = reports

    assert validate_partition(
        final["test"],
        "challenger",
    ) == {
        "rows": 100,
        "positive_rate": 0.20,
        "threshold": 0.50,
    }


@pytest.mark.parametrize(
    "value",
    [0, -1, 100.5, True, float("nan")],
)
def test_invalid_sample_size(reports, value):

    final, _ = reports

    final["test"]["rows"] = value

    with pytest.raises(ValueError):

        validate_partition(final["test"], "test")


@pytest.mark.parametrize(
    "value",
    [0, 1, -0.1, 1.1],
)
def test_invalid_positive_rate(reports, value):

    final, _ = reports

    final["test"]["positive_rate"] = value

    with pytest.raises(ValueError):

        validate_partition(final["test"], "test")


@pytest.mark.parametrize(
    "value",
    [-0.1, 1.1, float("inf")],
)
def test_invalid_threshold(reports, value):

    final, _ = reports

    final["test"]["threshold"] = value

    with pytest.raises(ValueError):

        validate_partition(final["test"], "test")


@pytest.mark.parametrize(
    "metric",
    list(METRICS),
)
def test_non_finite_partition_metrics(reports, metric):

    final, _ = reports

    final["test"][metric] = float("nan")

    with pytest.raises(ValueError):

        validate_partition(final["test"], "test")


@pytest.mark.parametrize(
    "metric",
    list(METRICS),
)
def test_negative_partition_metrics(reports, metric):

    final, _ = reports

    final["test"][metric] = -0.1

    with pytest.raises(ValueError):

        validate_partition(final["test"], "test")


@pytest.mark.parametrize(
    "metric",
    [
        name for name in METRICS
        if name != "log_loss"
    ],
)
def test_metric_upper_bound(reports, metric):

    final, _ = reports

    final["test"][metric] = 1.1

    with pytest.raises(ValueError):

        validate_partition(final["test"], "test")


def test_log_loss_can_exceed_one(reports):

    final, _ = reports

    final["test"]["log_loss"] = 2.0

    validate_partition(final["test"], "test")


def test_missing_metric(reports):

    final, _ = reports

    del final["test"]["f1"]

    with pytest.raises(KeyError):

        validate_partition(final["test"], "test")


def test_invalid_confusion_matrix_keys(reports):

    final, _ = reports

    del final["test"]["confusion_matrix"]["tp"]

    with pytest.raises(ValueError):

        validate_partition(final["test"], "test")


@pytest.mark.parametrize(
    "value",
    [-1, 1.5, True, float("inf")],
)
def test_invalid_confusion_counts(reports, value):

    final, _ = reports

    final["test"]["confusion_matrix"]["tp"] = value

    with pytest.raises(ValueError):

        validate_partition(final["test"], "test")


def test_confusion_matrix_size_mismatch(reports):

    final, _ = reports

    final["test"]["confusion_matrix"]["tn"] += 1

    with pytest.raises(ValueError, match="size mismatch"):

        validate_partition(final["test"], "test")


def test_confusion_matrix_positive_rate_mismatch(reports):

    final, _ = reports

    final["test"]["positive_rate"] = 0.30

    with pytest.raises(ValueError, match="Positive rate"):

        validate_partition(final["test"], "test")


@pytest.mark.parametrize(
    "metric,baseline,challenger,outcome",
    [
        ("average_precision", 0.2, 0.4, "improved"),
        ("average_precision", 0.4, 0.2, "worse"),
        ("average_precision", 0.2, 0.2, "equal"),
        ("brier_score", 0.2, 0.1, "improved"),
        ("brier_score", 0.1, 0.2, "worse"),
        ("brier_score", 0.1, 0.1, "equal"),
        ("log_loss", 0.5, 0.4, "improved"),
        ("f1", 0.0, 0.5, "improved"),
    ],
)
def test_metric_comparison(
    metric,
    baseline,
    challenger,
    outcome,
):

    result = compare_metric(
        metric,
        baseline,
        challenger,
    )

    assert result["outcome"] == outcome

    assert result["absolute_change"] == pytest.approx(
        challenger - baseline
    )

    assert result["preferred_direction"] == METRICS[metric]


def test_zero_baseline_relative_change():

    result = compare_metric("f1", 0.0, 0.5)

    assert result["relative_change_pct"] is None


def test_relative_improvement():

    result = compare_metric(
        "average_precision",
        0.20,
        0.40,
    )

    assert result["relative_change_pct"] == pytest.approx(
        100.0
    )


def test_scientific_success_requires_manual_review(reports):

    final, analysis = reports

    result = compare_models(final, analysis)

    assert result["scientific_checks_passed"] == 4

    assert result["scientific_gate_passed"] is True

    assert result["academic_promotion_eligible"] is True

    assert result["academic_promotion_decision"] == (
        "ELIGIBLE_FOR_MANUAL_REVIEW"
    )

    assert result["academic_reference_recommendation"] == (
        result["challenger_model"]
    )

    assert result["failed_checks"] == []

    assert result["automatic_promotion_allowed"] is False
    assert result["production_promotion_allowed"] is False
    assert result["deployment_approved"] is False
    assert result["deployment_decision"] == "NO-GO"
    assert result["human_review_required"] is True
    assert result["automated_hiring_allowed"] is False
    assert result["registry_mutated"] is False


def test_statistically_uncertain_challenger_rejected(reports):

    final, analysis = reports

    analysis["bootstrap"][
        "ap_improvement_vs_baseline"
    ]["lower_95"] = -0.05

    result = compare_models(final, analysis)

    assert result["scientific_gate_passed"] is False

    assert result["academic_promotion_decision"] == (
        "REJECTED"
    )

    assert result["bootstrap_ap_improvement"][
        "includes_zero"
    ] is True

    assert result["academic_reference_recommendation"] == (
        result["baseline_model"]
    )


def test_worse_brier_score_rejected(reports):

    final, analysis = reports

    final["test"]["brier_score"] = 0.30

    result = compare_models(final, analysis)

    assert result["academic_promotion_eligible"] is False

    assert "brier_not_worse_than_baseline" in (
        result["failed_checks"]
    )


def test_two_failed_scientific_checks(reports):

    final, analysis = reports

    final["test"]["brier_score"] = 0.30

    analysis["bootstrap"][
        "ap_improvement_vs_baseline"
    ]["lower_95"] = -0.05

    result = compare_models(final, analysis)

    assert result["scientific_checks_passed"] == 2

    assert set(result["failed_checks"]) == {
        "statistically_positive_improvement",
        "brier_not_worse_than_baseline",
    }

    assert result["academic_promotion_decision"] == (
        "REJECTED"
    )


@pytest.mark.parametrize(
    "key,value",
    [
        ("experiment", "A"),
        ("selected_model", "dummy"),
        ("test_period", "2024"),
        ("test_evaluated", False),
        ("test_evaluated", 1),
    ],
)
def test_invalid_evaluation_metadata(reports, key, value):

    final, analysis = reports

    final[key] = value

    with pytest.raises(ValueError):

        compare_models(final, analysis)


def test_different_thresholds_rejected(reports):

    final, analysis = reports

    final["test"]["threshold"] = 0.60

    with pytest.raises(ValueError, match="partitions differ"):

        compare_models(final, analysis)


def test_different_sample_sizes_rejected(reports):

    final, analysis = reports

    final["test"]["rows"] = 200

    matrix = final["test"]["confusion_matrix"]

    for key in matrix:

        matrix[key] *= 2

    with pytest.raises(ValueError, match="partitions differ"):

        compare_models(final, analysis)


def test_reported_improvement_mismatch(reports):

    final, analysis = reports

    final["average_precision_absolute_improvement"] = 0.90

    with pytest.raises(ValueError, match="AP improvement"):

        compare_models(final, analysis)


@pytest.mark.parametrize(
    "lower,upper",
    [
        (0.50, 0.10),
        (-1.10, 0.50),
        (0.10, 1.10),
        (float("nan"), 0.50),
    ],
)
def test_invalid_bootstrap_interval(reports, lower, upper):

    final, analysis = reports

    analysis["bootstrap"][
        "ap_improvement_vs_baseline"
    ] = {
        "lower_95": lower,
        "upper_95": upper,
    }

    with pytest.raises(ValueError):

        compare_models(final, analysis)


def test_all_metrics_are_compared(reports):

    final, analysis = reports

    result = compare_models(final, analysis)

    assert set(result["comparison"]) == set(METRICS)

    assert len(result["comparison"]) == 9


def test_comparison_does_not_mutate_reports(reports):

    final, analysis = reports

    before = copy.deepcopy((final, analysis))

    compare_models(final, analysis)

    assert (final, analysis) == before


def test_comparison_is_deterministic(reports):

    final, analysis = reports

    first = compare_models(final, analysis)

    second = compare_models(final, analysis)

    assert first == second


@pytest.mark.parametrize(
    "scenario,expected_error",
    [
        ("unexpected_policy", "Unexpected scientific policy"),
        ("invalid_check", "Invalid scientific check"),
        ("invalid_interval_order", "Invalid confidence interval"),
        ("invalid_interval_lower", "Invalid confidence interval"),
        ("invalid_interval_upper", "Invalid confidence interval"),
        ("inconsistent_gate", "Scientific gate inconsistency"),
        ("deployment_approved", "Unexpected deployment policy"),
        ("production_promotion", "Unexpected deployment policy"),
        ("deployment_decision", "Unexpected deployment policy"),
    ],
)
def test_invalid_gate_response(
    reports,
    monkeypatch,
    scenario,
    expected_error,
):

    import src.champion_challenger as module

    final, analysis = reports

    original_gate = getattr(
        module,
        "evaluate_quality_gate",
    )

    def corrupted_gate(*args, **kwargs):

        result = copy.deepcopy(
            original_gate(*args, **kwargs)
        )

        checks = result['checks']

        if scenario == "unexpected_policy":

            checks["unauthorized_check"] = True

        elif scenario == "invalid_check":

            checks["average_precision_above_baseline"] = 1

        elif scenario == "invalid_interval_order":

            result["metrics"]["ap_improvement_lower_95"] = 0.8
            result["metrics"]["ap_improvement_upper_95"] = 0.2

        elif scenario == "invalid_interval_lower":

            result["metrics"]["ap_improvement_lower_95"] = -1.1

        elif scenario == "invalid_interval_upper":

            result["metrics"]["ap_improvement_upper_95"] = 1.1

        elif scenario == "inconsistent_gate":

            result["scientific_gate_passed"] = not all(
                checks.values()
            )

        elif scenario == "deployment_approved":

            result["deployment_approved"] = True

        elif scenario == "production_promotion":

            result["production_promotion_allowed"] = True

        elif scenario == "deployment_decision":

            result["deployment_decision"] = "GO"

        return result

    monkeypatch.setattr(
        module,
        "evaluate_quality_gate",
        corrupted_gate,
    )

    with pytest.raises(
        ValueError,
        match=expected_error,
    ):

        compare_models(final, analysis)
