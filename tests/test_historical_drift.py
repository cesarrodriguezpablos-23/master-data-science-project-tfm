"""Integration tests for reproducible historical drift reports."""

import hashlib
import json

import numpy as np
import pandas as pd
import pytest

from src.monitoring import historical_drift as historical

from src.monitoring.drift import (
    FEATURES,
    NUMERIC_FEATURES,
)


@pytest.fixture
def historical_environment(tmp_path, monkeypatch):

    rng = np.random.default_rng(42)

    def make_partition(rows, shift=0):

        frame = pd.DataFrame({
            feature: rng.normal(10, 2, rows) + shift
            for feature in NUMERIC_FEATURES
        })

        frame["contract_type"] = "A"
        frame["target"] = np.arange(rows) % 2

        return frame

    train = make_partition(2280)
    validation = make_partition(1339, shift=2)
    test = make_partition(860, shift=5)
    excluded = make_partition(671)

    dataset = pd.concat(
        [train, validation, test, excluded],
        ignore_index=True,
    )

    source = (
        tmp_path
        / "data/gold/development_processes.parquet"
    )

    source.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataset.to_parquet(source, index=False)

    def summarize(frame):

        return {
            "rows": len(frame),
            "positive": int(frame["target"].sum()),
        }

    original = {
        "total_rows": 5150,
        "test_start": "2025-01-01",
        "features": list(FEATURES),
        "experiments": {
            "B": {
                "validation_start": "2024-07-01",
                "train": summarize(train),
                "validation": summarize(validation),
                "test": summarize(test),
                "excluded_by_cutoff": 671,
            }
        },
    }

    summary = (
        tmp_path
        / "reports/metrics/split_summary.json"
    )

    summary.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    def save_summary():

        summary.write_text(
            json.dumps(original),
            encoding="utf-8",
        )

    save_summary()

    monkeypatch.setattr(
        historical,
        "ROOT",
        tmp_path,
    )

    monkeypatch.setattr(
        historical,
        "load_data",
        lambda: pd.read_parquet(source),
    )

    monkeypatch.setattr(
        historical,
        "temporal_split",
        lambda df, cutoff: (
            train,
            validation,
            test,
        ),
    )

    monkeypatch.setattr(
        historical,
        "partition_summary",
        summarize,
    )

    return {
        "root": tmp_path,
        "source": source,
        "summary": summary,
        "original": original,
        "save_summary": save_summary,
        "train": train,
        "validation": validation,
        "test": test,
    }


def test_sha256_file(tmp_path):

    path = tmp_path / "example.txt"
    path.write_bytes(b"SmartRecruit AI")

    expected = hashlib.sha256(
        b"SmartRecruit AI"
    ).hexdigest()

    assert historical.sha256_file(path) == expected


def test_historical_report(historical_environment):

    report = historical.build_historical_report()

    assert report["experiment"] == "B"
    assert report["total_gold_rows"] == 5150
    assert report["excluded_by_cutoff"] == 671
    assert report["original_partitions_verified"] is True

    assert report["partitions"]["train"]["rows"] == 2280
    assert report["partitions"]["validation"]["rows"] == 1339
    assert report["partitions"]["test"]["rows"] == 860

    assert set(report["comparisons"]) == {
        "train_vs_validation",
        "train_vs_test",
    }


def test_historical_drift_detection(historical_environment):

    report = historical.build_historical_report()

    for comparison in report["comparisons"].values():

        assert comparison["evaluated_features"] == 8

        assert set(comparison["drifted_features"]) == set(
            NUMERIC_FEATURES
        )

        assert comparison["drifted_feature_count"] == 7

        assert comparison["drift_share"] == 0.875


def test_historical_source_integrity(historical_environment):

    env = historical_environment

    before_source = historical.sha256_file(env["source"])
    before_summary = historical.sha256_file(env["summary"])

    report = historical.build_historical_report()

    assert report["source_dataset_sha256"] == before_source

    assert (
        report["original_split_summary_sha256"]
        == before_summary
    )

    assert historical.sha256_file(
        env["source"]
    ) == before_source

    assert historical.sha256_file(
        env["summary"]
    ) == before_summary


def test_historical_governance(historical_environment):

    report = historical.build_historical_report()

    assert report["raw_data_included"] is False
    assert report["individual_predictions_included"] is False
    assert report["model_retrained"] is False
    assert report["deployment_approved"] is False
    assert report["deployment_decision"] == "NO-GO"
    assert report["human_review_required"] is True

    for comparison in report["comparisons"].values():

        assert comparison["concept_drift_established"] is False
        assert comparison["deployment_approved"] is False


def test_historical_json_serialization(historical_environment):

    report = historical.build_historical_report()

    encoded = json.dumps(
        report,
        allow_nan=False,
    )

    decoded = json.loads(encoded)

    assert decoded == report

    for forbidden in (
        '"candidate_id"',
        '"application_id"',
        '"job_id"',
        '"api_key"',
        '"prompt"',
    ):

        assert forbidden not in encoded


def test_invalid_validation_cutoff(historical_environment):

    env = historical_environment

    env["original"]["experiments"]["B"][
        "validation_start"
    ] = "2024-01-01"

    env["save_summary"]()

    with pytest.raises(
        ValueError,
        match="validation cutoff",
    ):

        historical.build_historical_report()


def test_invalid_test_cutoff(historical_environment):

    env = historical_environment

    env["original"]["test_start"] = "2026-01-01"

    env["save_summary"]()

    with pytest.raises(
        ValueError,
        match="test cutoff",
    ):

        historical.build_historical_report()


def test_invalid_feature_schema(historical_environment):

    env = historical_environment

    env["original"]["features"].remove(
        "contract_type"
    )

    env["save_summary"]()

    with pytest.raises(
        ValueError,
        match="feature schema",
    ):

        historical.build_historical_report()


def test_invalid_gold_size(historical_environment):

    env = historical_environment

    env["original"]["total_rows"] = 5000

    env["save_summary"]()

    with pytest.raises(
        ValueError,
        match="Gold dataset size",
    ):

        historical.build_historical_report()


def test_invalid_partition_size(
    historical_environment,
    monkeypatch,
):

    env = historical_environment

    monkeypatch.setattr(
        historical,
        "temporal_split",
        lambda df, cutoff: (
            env["train"].iloc[:-1],
            env["validation"],
            env["test"],
        ),
    )

    with pytest.raises(
        ValueError,
        match="partition size",
    ):

        historical.build_historical_report()


def test_invalid_partition_summary(historical_environment):

    env = historical_environment

    env["original"]["experiments"]["B"]["train"][
        "positive"
    ] = 0

    env["save_summary"]()

    with pytest.raises(
        ValueError,
        match="partition mismatch",
    ):

        historical.build_historical_report()


def test_invalid_excluded_rows(historical_environment):

    env = historical_environment

    env["original"]["experiments"]["B"][
        "excluded_by_cutoff"
    ] = 100

    env["save_summary"]()

    with pytest.raises(
        ValueError,
        match="excluded row count",
    ):

        historical.build_historical_report()


def test_missing_original_summary(historical_environment):

    historical_environment["summary"].unlink()

    with pytest.raises(FileNotFoundError):

        historical.build_historical_report()


def test_missing_gold_dataset(historical_environment):

    historical_environment["source"].unlink()

    with pytest.raises(FileNotFoundError):

        historical.build_historical_report()


def test_cli_generates_report(
    historical_environment,
    monkeypatch,
    capsys,
):

    output = (
        historical_environment["root"]
        / "output/historical_drift.json"
    )

    monkeypatch.setattr(
        "sys.argv",
        [
            "historical_drift",
            "--output",
            str(output),
        ],
    )

    historical.main()

    assert output.exists()

    report = json.loads(
        output.read_text(encoding="utf-8")
    )

    assert report["original_partitions_verified"] is True
    assert report["deployment_decision"] == "NO-GO"

    assert "HISTORICAL DATA DRIFT: PASS" in (
        capsys.readouterr().out
    )
