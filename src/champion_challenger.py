"""Academic champion/challenger comparison and governance."""

import math
from numbers import Real

from src.model_quality_gate import evaluate_quality_gate


POLICY_VERSION = "1.0.0"

BASELINE_NAME = "SmartRecruit_AI_DummyBaseline"

CHALLENGER_NAME = "SmartRecruit_AI_RandomForest"

METRICS = {
    "average_precision": "higher",
    "roc_auc": "higher",
    "balanced_accuracy": "higher",
    "accuracy": "higher",
    "precision": "higher",
    "recall": "higher",
    "f1": "higher",
    "brier_score": "lower",
    "log_loss": "lower",
}


def finite_number(value, name):

    if isinstance(value, bool):
        raise ValueError(f"Invalid numeric value: {name}")

    if not isinstance(value, Real):
        raise ValueError(f"Invalid numeric type: {name}")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError(f"Non-finite metric: {name}")

    return value


def validate_partition(metrics, name):

    rows = finite_number(
        metrics["rows"],
        f"{name}.rows",
    )

    if rows <= 0 or not rows.is_integer():
        raise ValueError("Invalid sample size.")

    positive_rate = finite_number(
        metrics["positive_rate"],
        f"{name}.positive_rate",
    )

    if not 0 < positive_rate < 1:
        raise ValueError("Both classes must be represented.")

    threshold = finite_number(
        metrics["threshold"],
        f"{name}.threshold",
    )

    if not 0 <= threshold <= 1:
        raise ValueError("Invalid decision threshold.")

    for metric in METRICS:

        value = finite_number(
            metrics[metric],
            f"{name}.{metric}",
        )

        if metric == "log_loss":

            if value < 0:
                raise ValueError("Negative log loss.")

        elif not 0 <= value <= 1:

            raise ValueError(
                f"Metric outside valid range: {metric}"
            )

    matrix = metrics["confusion_matrix"]

    if set(matrix) != {"tn", "fp", "fn", "tp"}:
        raise ValueError("Invalid confusion matrix.")

    counts = []

    for key in ("tn", "fp", "fn", "tp"):

        value = finite_number(
            matrix[key],
            f"{name}.{key}",
        )

        if value < 0 or not value.is_integer():
            raise ValueError("Invalid confusion count.")

        counts.append(int(value))

    if sum(counts) != rows:
        raise ValueError("Confusion matrix size mismatch.")

    tn, fp, fn, tp = counts

    if not math.isclose(
        (fn + tp) / rows,
        positive_rate,
        rel_tol=0,
        abs_tol=1e-12,
    ):
        raise ValueError("Positive rate mismatch.")

    return {
        "rows": int(rows),
        "positive_rate": positive_rate,
        "threshold": threshold,
    }


def compare_metric(name, baseline, challenger):

    reference = finite_number(
        baseline,
        f"baseline.{name}",
    )

    candidate = finite_number(
        challenger,
        f"challenger.{name}",
    )

    direction = METRICS[name]

    delta = candidate - reference

    if math.isclose(
        reference,
        candidate,
        rel_tol=0,
        abs_tol=1e-12,
    ):

        outcome = "equal"

    elif (
        direction == "higher" and delta > 0
    ) or (
        direction == "lower" and delta < 0
    ):

        outcome = "improved"

    else:

        outcome = "worse"

    relative_change = (
        delta / reference * 100
        if reference != 0
        else None
    )

    return {
        "baseline": reference,
        "challenger": candidate,
        "absolute_change": delta,
        "relative_change_pct": relative_change,
        "preferred_direction": direction,
        "outcome": outcome,
    }


def compare_models(final_report, analysis_report):

    if final_report["experiment"] != "B":
        raise ValueError("Unexpected experiment.")

    if final_report["selected_model"] != "random_forest":
        raise ValueError("Unexpected challenger.")

    if final_report["test_period"] != "2025":
        raise ValueError("Unexpected evaluation period.")

    if final_report["test_evaluated"] is not True:
        raise ValueError("Test evaluation is missing.")

    baseline = final_report["baseline_test"]

    challenger = final_report["test"]

    baseline_partition = validate_partition(
        baseline,
        "baseline",
    )

    challenger_partition = validate_partition(
        challenger,
        "challenger",
    )

    if baseline_partition != challenger_partition:
        raise ValueError("Evaluation partitions differ.")

    comparisons = {
        name: compare_metric(
            name,
            baseline[name],
            challenger[name],
        )
        for name in METRICS
    }

    gate = evaluate_quality_gate(
        final_report,
        analysis_report,
    )

    checks = gate["checks"]

    expected_checks = {
        "average_precision_above_baseline",
        "statistically_positive_improvement",
        "roc_auc_above_random",
        "brier_not_worse_than_baseline",
    }

    if set(checks) != expected_checks:
        raise ValueError("Unexpected scientific policy.")

    if any(type(value) is not bool for value in checks.values()):
        raise ValueError("Invalid scientific check.")

    lower = finite_number(
        gate["metrics"]["ap_improvement_lower_95"],
        "bootstrap.lower",
    )

    upper = finite_number(
        gate["metrics"]["ap_improvement_upper_95"],
        "bootstrap.upper",
    )

    if not -1 <= lower <= upper <= 1:
        raise ValueError("Invalid confidence interval.")

    ap_delta = comparisons[
        "average_precision"
    ]["absolute_change"]

    reported_delta = finite_number(
        final_report[
            "average_precision_absolute_improvement"
        ],
        "reported_ap_improvement",
    )

    if not math.isclose(
        ap_delta,
        reported_delta,
        rel_tol=1e-10,
        abs_tol=1e-12,
    ):
        raise ValueError("AP improvement mismatch.")

    scientific_passed = all(checks.values())

    if gate["scientific_gate_passed"] != scientific_passed:
        raise ValueError("Scientific gate inconsistency.")

    if (
        gate["deployment_approved"] is not False
        or gate["production_promotion_allowed"] is not False
        or gate["deployment_decision"] != "NO-GO"
    ):
        raise ValueError("Unexpected deployment policy.")

    failed_checks = [
        name for name, passed in checks.items()
        if not passed
    ]

    academic_eligible = scientific_passed

    return {
        "policy_version": POLICY_VERSION,
        "scientific_policy_version": gate["policy_version"],
        "purpose": "academic_research",
        "experiment": "B",
        "evaluation_period": "2025",
        "evaluation_partition": baseline_partition,
        "baseline_model": BASELINE_NAME,
        "challenger_model": CHALLENGER_NAME,
        "comparison": comparisons,
        "bootstrap_ap_improvement": {
            "lower_95": lower,
            "upper_95": upper,
            "includes_zero": lower <= 0 <= upper,
        },
        "scientific_checks": checks,
        "scientific_checks_passed": sum(checks.values()),
        "scientific_checks_total": len(checks),
        "scientific_gate_passed": scientific_passed,
        "failed_checks": failed_checks,
        "academic_promotion_eligible": academic_eligible,
        "academic_promotion_decision": (
            "ELIGIBLE_FOR_MANUAL_REVIEW"
            if academic_eligible
            else "REJECTED"
        ),
        "academic_reference_recommendation": (
            CHALLENGER_NAME
            if academic_eligible
            else BASELINE_NAME
        ),
        "automatic_promotion_allowed": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "production_promotion_allowed": False,
        "human_review_required": True,
        "automated_hiring_allowed": False,
        "registry_mutated": False,
    }
