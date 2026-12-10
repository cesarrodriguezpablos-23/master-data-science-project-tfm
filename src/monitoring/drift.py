"""Retrospective feature drift detection for SmartRecruit AI."""

import numpy as np
import pandas as pd

from scipy.stats import ks_2samp


NUMERIC_FEATURES = (
    "required_skills_count",
    "required_hard_skills_count",
    "required_programming_count",
    "required_tools_count",
    "required_experience_years",
    "expertise_count",
    "job_age_days",
)

CATEGORICAL_FEATURES = (
    "contract_type",
)

FEATURES = (
    NUMERIC_FEATURES + CATEGORICAL_FEATURES
)

POLICY_VERSION = "1.0.0"


def missingness_summary(reference, current):

    reference_rate = float(
        reference.isna().mean()
    )

    current_rate = float(
        current.isna().mean()
    )

    return {
        "reference_missing_rate": reference_rate,
        "current_missing_rate": current_rate,
        "missing_rate_change": abs(
            current_rate - reference_rate
        ),
    }


def numeric_drift(
    reference,
    current,
    *,
    alpha=0.05,
    effect_threshold=0.10,
    min_samples=30,
):

    missing = missingness_summary(
        reference,
        current,
    )

    ref = pd.to_numeric(
        reference.dropna(),
        errors="raise",
    ).to_numpy(dtype=float)

    cur = pd.to_numeric(
        current.dropna(),
        errors="raise",
    ).to_numpy(dtype=float)

    if (
        not np.isfinite(ref).all()
        or not np.isfinite(cur).all()
    ):
        raise ValueError(
            "Non-finite numeric feature values."
        )

    result = {
        "method": "kolmogorov_smirnov",
        "reference_samples": len(ref),
        "current_samples": len(cur),
        "statistic": None,
        "p_value": None,
        "alpha": alpha,
        "effect_threshold": effect_threshold,
        "drift_detected": None,
        **missing,
    }

    if min(len(ref), len(cur)) < min_samples:

        result["status"] = "insufficient_data"

        return result

    statistic, p_value = ks_2samp(
        ref,
        cur,
        alternative="two-sided",
        method="auto",
    )

    detected = bool(
        p_value < alpha
        and statistic >= effect_threshold
    )

    result.update({
        "statistic": float(statistic),
        "p_value": float(p_value),
        "drift_detected": detected,
        "status": (
            "drift" if detected else "no_drift"
        ),
    })

    return result


def categorical_drift(
    reference,
    current,
    *,
    effect_threshold=0.10,
    min_samples=30,
):

    missing = missingness_summary(
        reference,
        current,
    )

    ref = reference.dropna().astype(str)
    cur = current.dropna().astype(str)

    result = {
        "method": "total_variation_distance",
        "reference_samples": len(ref),
        "current_samples": len(cur),
        "statistic": None,
        "p_value": None,
        "effect_threshold": effect_threshold,
        "drift_detected": None,
        **missing,
    }

    if min(len(ref), len(cur)) < min_samples:

        result["status"] = "insufficient_data"

        return result

    ref_dist = ref.value_counts(normalize=True)
    cur_dist = cur.value_counts(normalize=True)

    categories = ref_dist.index.union(
        cur_dist.index
    )

    ref_dist = ref_dist.reindex(
        categories,
        fill_value=0,
    )

    cur_dist = cur_dist.reindex(
        categories,
        fill_value=0,
    )

    distance = float(
        0.5 * (ref_dist - cur_dist).abs().sum()
    )

    detected = distance >= effect_threshold

    result.update({
        "statistic": distance,
        "reference_category_count": int(
            ref.nunique()
        ),
        "current_category_count": int(
            cur.nunique()
        ),
        "new_category_count": int(
            len(set(cur) - set(ref))
        ),
        "drift_detected": detected,
        "status": (
            "drift" if detected else "no_drift"
        ),
    })

    return result


def target_summary(reference, current):

    ref = reference.dropna()
    cur = current.dropna()

    if not ref.isin([0, 1]).all():
        raise ValueError("Invalid reference target.")

    if not cur.isin([0, 1]).all():
        raise ValueError("Invalid current target.")

    if ref.empty or cur.empty:

        return {
            "status": "insufficient_data",
            "reference_positive_rate": None,
            "current_positive_rate": None,
            "absolute_change": None,
        }

    ref_rate = float(ref.mean())
    cur_rate = float(cur.mean())

    return {
        "status": "available",
        "reference_positive_rate": ref_rate,
        "current_positive_rate": cur_rate,
        "absolute_change": abs(
            cur_rate - ref_rate
        ),
    }


def build_drift_report(
    reference,
    current,
    *,
    alpha=0.05,
    numeric_threshold=0.10,
    categorical_threshold=0.10,
    missing_threshold=0.05,
    min_samples=30,
):

    if reference.empty or current.empty:
        raise ValueError("Empty drift dataset.")

    if not 0 < alpha < 1:
        raise ValueError("Invalid alpha.")

    for threshold in (
        numeric_threshold,
        categorical_threshold,
        missing_threshold,
    ):

        if not 0 < threshold <= 1:
            raise ValueError("Invalid threshold.")

    if type(min_samples) is not int or min_samples < 2:
        raise ValueError("Invalid sample limit.")

    for dataset in (reference, current):

        missing_columns = set(FEATURES) - set(
            dataset.columns
        )

        if missing_columns:

            raise ValueError(
                "Missing required drift features."
            )

    corrected_alpha = alpha / len(
        NUMERIC_FEATURES
    )

    results = {}

    for feature in NUMERIC_FEATURES:

        results[feature] = numeric_drift(
            reference[feature],
            current[feature],
            alpha=corrected_alpha,
            effect_threshold=numeric_threshold,
            min_samples=min_samples,
        )

    for feature in CATEGORICAL_FEATURES:

        results[feature] = categorical_drift(
            reference[feature],
            current[feature],
            effect_threshold=categorical_threshold,
            min_samples=min_samples,
        )

    for result in results.values():

        result["missingness_alert"] = bool(
            result["missing_rate_change"]
            >= missing_threshold
        )

    drifted = [
        name
        for name, result in results.items()
        if result["drift_detected"] is True
    ]

    insufficient = [
        name
        for name, result in results.items()
        if result["status"] == "insufficient_data"
    ]

    missingness_alerts = [
        name
        for name, result in results.items()
        if result["missingness_alert"]
    ]

    evaluated = len(FEATURES) - len(insufficient)

    target = None

    if (
        "target" in reference.columns
        and "target" in current.columns
    ):

        target = target_summary(
            reference["target"],
            current["target"],
        )

    return {
        "policy_version": POLICY_VERSION,
        "monitoring_scope": "retrospective",
        "reference_rows": len(reference),
        "current_rows": len(current),
        "feature_count": len(FEATURES),
        "evaluated_features": evaluated,
        "alpha": alpha,
        "corrected_alpha": corrected_alpha,
        "multiple_testing_method": "bonferroni",
        "numeric_threshold": numeric_threshold,
        "categorical_threshold": categorical_threshold,
        "missing_threshold": missing_threshold,
        "min_samples": min_samples,
        "features": results,
        "drifted_features": drifted,
        "drifted_feature_count": len(drifted),
        "drift_share": (
            len(drifted) / evaluated
            if evaluated else None
        ),
        "insufficient_features": insufficient,
        "missingness_alerts": missingness_alerts,
        "target_distribution": target,
        "concept_drift_established": False,
        "raw_data_included": False,
        "individual_predictions_included": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
    }
