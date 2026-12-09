"""Scientific quality gate for academic model governance."""

import math


def evaluate_quality_gate(final_report, analysis_report):
    """Evaluate scientific criteria without authorizing deployment."""

    test = final_report["test"]
    baseline = final_report["baseline_test"]

    interval = analysis_report["bootstrap"][
        "ap_improvement_vs_baseline"
    ]

    model_ap = float(test["average_precision"])
    baseline_ap = float(baseline["average_precision"])

    lower = float(interval["lower_95"])
    upper = float(interval["upper_95"])

    model_auc = float(test["roc_auc"])

    model_brier = float(test["brier_score"])
    baseline_brier = float(baseline["brier_score"])

    values = [
        model_ap,
        baseline_ap,
        lower,
        upper,
        model_auc,
        model_brier,
        baseline_brier,
    ]

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Non-finite scientific metrics.")

    probabilities = [
        model_ap,
        baseline_ap,
        model_auc,
        model_brier,
        baseline_brier,
    ]

    if not all(0 <= value <= 1 for value in probabilities):
        raise ValueError("Metrics outside valid range.")

    if not -1 <= lower <= upper <= 1:
        raise ValueError("Invalid confidence interval.")

    checks = {
        "average_precision_above_baseline": (
            model_ap > baseline_ap
        ),
        "statistically_positive_improvement": (
            lower > 0
        ),
        "roc_auc_above_random": (
            model_auc > 0.5
        ),
        "brier_not_worse_than_baseline": (
            model_brier <= baseline_brier
        ),
    }

    scientific_gate_passed = all(checks.values())

    return {
        "policy_version": "1.0.0",
        "purpose": "academic_research",
        "checks": checks,
        "metrics": {
            "average_precision": model_ap,
            "baseline_average_precision": baseline_ap,
            "absolute_ap_improvement": model_ap - baseline_ap,
            "ap_improvement_lower_95": lower,
            "ap_improvement_upper_95": upper,
            "roc_auc": model_auc,
            "brier_score": model_brier,
            "baseline_brier_score": baseline_brier,
        },
        "scientific_gate_passed": scientific_gate_passed,
        "failed_checks": [
            name
            for name, passed in checks.items()
            if not passed
        ],
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "human_review_required": True,
        "production_promotion_allowed": False,
    }
