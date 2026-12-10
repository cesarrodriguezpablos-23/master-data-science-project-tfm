"""Automated tests for privacy-preserving drift detection."""

import json

import numpy as np
import pandas as pd
import pytest

from src.monitoring.drift import (
    FEATURES,
    NUMERIC_FEATURES,
    missingness_summary,
    numeric_drift,
    categorical_drift,
    target_summary,
    build_drift_report,
)


@pytest.fixture
def reference():

    rng = np.random.default_rng(42)

    df = pd.DataFrame({
        feature: rng.normal(10, 2, 200)
        for feature in NUMERIC_FEATURES
    })

    df["contract_type"] = ["A"] * 100 + ["B"] * 100

    df["target"] = [1] * 60 + [0] * 140

    return df


def test_feature_schema():

    assert len(FEATURES) == 8
    assert len(NUMERIC_FEATURES) == 7
    assert len(set(FEATURES)) == 8


def test_missingness_summary():

    ref = pd.Series([1, 2, 3, 4])
    cur = pd.Series([1, None, None, 4])

    result = missingness_summary(ref, cur)

    assert result["reference_missing_rate"] == 0
    assert result["current_missing_rate"] == 0.5
    assert result["missing_rate_change"] == 0.5


def test_numeric_identical():

    values = pd.Series(np.arange(100))

    result = numeric_drift(values, values)

    assert result["statistic"] == 0
    assert result["p_value"] == 1
    assert result["drift_detected"] is False
    assert result["status"] == "no_drift"


def test_numeric_shift():

    ref = pd.Series(np.arange(100))
    cur = ref + 100

    result = numeric_drift(ref, cur)

    assert result["statistic"] == 1
    assert result["drift_detected"] is True
    assert result["status"] == "drift"


def test_numeric_effect_threshold():

    ref = pd.Series(np.arange(1000))
    cur = ref + 100

    result = numeric_drift(
        ref,
        cur,
        effect_threshold=0.20,
    )

    assert result["p_value"] < 0.05
    assert result["drift_detected"] is False


def test_numeric_insufficient_data():

    result = numeric_drift(
        pd.Series([1, 2]),
        pd.Series([3, 4]),
    )

    assert result["status"] == "insufficient_data"
    assert result["statistic"] is None
    assert result["drift_detected"] is None


@pytest.mark.parametrize("value", [np.inf, -np.inf])
def test_numeric_non_finite(value):

    ref = pd.Series([1.0] * 100)
    cur = ref.copy()

    cur.iloc[0] = value

    with pytest.raises(ValueError, match="Non-finite"):

        numeric_drift(ref, cur)


def test_numeric_invalid_string():

    with pytest.raises(ValueError):

        numeric_drift(
            pd.Series(["invalid"] * 100),
            pd.Series([1] * 100),
        )


def test_numeric_missing_values():

    ref = pd.Series([1.0] * 100)
    cur = ref.copy()

    cur.iloc[:20] = np.nan

    result = numeric_drift(ref, cur)

    assert result["current_samples"] == 80
    assert result["current_missing_rate"] == 0.20
    assert result["drift_detected"] is False


def test_categorical_identical():

    values = pd.Series(["A", "B"] * 50)

    result = categorical_drift(values, values)

    assert result["statistic"] == 0
    assert result["drift_detected"] is False
    assert result["new_category_count"] == 0


def test_categorical_complete_shift():

    result = categorical_drift(
        pd.Series(["A"] * 100),
        pd.Series(["B"] * 100),
    )

    assert result["statistic"] == 1
    assert result["drift_detected"] is True
    assert result["new_category_count"] == 1


def test_categorical_small_shift():

    ref = pd.Series(["A"] * 50 + ["B"] * 50)
    cur = pd.Series(["A"] * 45 + ["B"] * 55)

    result = categorical_drift(ref, cur)

    assert result["statistic"] == pytest.approx(0.05)
    assert result["drift_detected"] is False


def test_categorical_insufficient_data():

    result = categorical_drift(
        pd.Series(["A"]),
        pd.Series(["B"]),
    )

    assert result["status"] == "insufficient_data"
    assert result["statistic"] is None
    assert result["drift_detected"] is None


def test_categorical_privacy():

    result = categorical_drift(
        pd.Series(["PRIVATE_CATEGORY_A"] * 100),
        pd.Series(["PRIVATE_CATEGORY_B"] * 100),
    )

    encoded = json.dumps(result)

    assert "PRIVATE_CATEGORY_A" not in encoded
    assert "PRIVATE_CATEGORY_B" not in encoded


def test_target_prevalence():

    result = target_summary(
        pd.Series([1, 1, 0, 0]),
        pd.Series([1, 0, 0, 0]),
    )

    assert result["reference_positive_rate"] == 0.5
    assert result["current_positive_rate"] == 0.25
    assert result["absolute_change"] == 0.25


def test_invalid_reference_target():

    with pytest.raises(ValueError, match="reference target"):

        target_summary(
            pd.Series([0, 2]),
            pd.Series([0, 1]),
        )


def test_invalid_current_target():

    with pytest.raises(ValueError, match="current target"):

        target_summary(
            pd.Series([0, 1]),
            pd.Series([0, 2]),
        )


def test_empty_target():

    result = target_summary(
        pd.Series([np.nan]),
        pd.Series([0, 1]),
    )

    assert result["status"] == "insufficient_data"
    assert result["absolute_change"] is None


def test_stable_report(reference):

    report = build_drift_report(
        reference,
        reference.copy(),
    )

    assert report["evaluated_features"] == 8
    assert report["drifted_feature_count"] == 0
    assert report["drift_share"] == 0
    assert report["missingness_alerts"] == []


def test_bonferroni_correction(reference):

    report = build_drift_report(
        reference,
        reference,
    )

    assert report["corrected_alpha"] == pytest.approx(
        0.05 / 7
    )

    for feature in NUMERIC_FEATURES:

        assert report["features"][feature]["alpha"] == (
            report["corrected_alpha"]
        )


def test_report_detects_multiple_changes(reference):

    current = reference.copy()

    current["required_skills_count"] += 100
    current["contract_type"] = "C"

    report = build_drift_report(
        reference,
        current,
    )

    assert set(report["drifted_features"]) == {
        "required_skills_count",
        "contract_type",
    }

    assert report["drift_share"] == 0.25


def test_report_missingness_alert(reference):

    current = reference.copy()

    current.loc[:39, "job_age_days"] = np.nan

    report = build_drift_report(
        reference,
        current,
    )

    assert report["missingness_alerts"] == [
        "job_age_days"
    ]


def test_report_insufficient_feature(reference):

    current = reference.copy()

    current["job_age_days"] = np.nan

    report = build_drift_report(
        reference,
        current,
    )

    assert report["evaluated_features"] == 7

    assert report["insufficient_features"] == [
        "job_age_days"
    ]


def test_report_all_features_insufficient(reference):

    report = build_drift_report(
        reference.iloc[:5],
        reference.iloc[:5],
    )

    assert report["evaluated_features"] == 0
    assert report["drift_share"] is None
    assert len(report["insufficient_features"]) == 8


def test_report_without_target(reference):

    data = reference.drop(columns=["target"])

    report = build_drift_report(data, data)

    assert report["target_distribution"] is None


def test_report_empty_dataset(reference):

    with pytest.raises(ValueError, match="Empty"):

        build_drift_report(
            reference.iloc[:0],
            reference,
        )


@pytest.mark.parametrize("alpha", [0, 1, -0.1])
def test_invalid_alpha(reference, alpha):

    with pytest.raises(ValueError, match="alpha"):

        build_drift_report(
            reference,
            reference,
            alpha=alpha,
        )


@pytest.mark.parametrize(
    "parameter",
    [
        "numeric_threshold",
        "categorical_threshold",
        "missing_threshold",
    ],
)
def test_invalid_threshold(reference, parameter):

    with pytest.raises(ValueError, match="threshold"):

        build_drift_report(
            reference,
            reference,
            **{parameter: 0},
        )


@pytest.mark.parametrize("minimum", [0, 1, 2.5, True])
def test_invalid_minimum_samples(reference, minimum):

    with pytest.raises(ValueError, match="sample limit"):

        build_drift_report(
            reference,
            reference,
            min_samples=minimum,
        )


def test_missing_required_feature(reference):

    current = reference.drop(
        columns=["required_skills_count"]
    )

    with pytest.raises(ValueError, match="Missing required"):

        build_drift_report(reference, current)


def test_report_privacy_and_governance(reference):

    reference["candidate_id"] = "PRIVATE_CANDIDATE"
    reference["application_id"] = "PRIVATE_APPLICATION"
    reference["job_id"] = "PRIVATE_JOB"

    report = build_drift_report(
        reference,
        reference,
    )

    encoded = json.dumps(
        report,
        allow_nan=False,
    )

    assert "PRIVATE_CANDIDATE" not in encoded
    assert "PRIVATE_APPLICATION" not in encoded
    assert "PRIVATE_JOB" not in encoded

    assert report["raw_data_included"] is False
    assert report["individual_predictions_included"] is False
    assert report["concept_drift_established"] is False
    assert report["deployment_approved"] is False
    assert report["deployment_decision"] == "NO-GO"
