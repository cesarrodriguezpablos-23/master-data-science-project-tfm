"""Independent tests for temporal partition integrity."""

import pandas as pd
import pytest

from src import split_data as split


@pytest.fixture
def synthetic_data():
    rows = [
        ("t0", "2023-10-01", "2023-10-02", 0),
        ("t1", "2023-12-01", "2023-12-31", 1),
        ("a0", "2024-01-01", "2024-01-02", 0),
        ("a1", "2024-03-01", "2024-03-02", 1),
        ("b0", "2024-07-01", "2024-07-02", 0),
        ("b1", "2024-12-01", "2024-12-31", 1),
        ("x0", "2025-01-01", "2025-01-02", 0),
        ("x1", "2025-02-01", "2025-02-02", 1),
        ("late_a", "2023-12-30", "2024-01-01", 0),
        ("late_b", "2024-06-30", "2024-07-01", 1),
        ("late_test", "2024-12-30", "2025-01-01", 0),
    ]

    df = pd.DataFrame(
        rows,
        columns=[
            "application_id",
            "first_observed_date",
            "label_available_date",
            split.TARGET,
        ],
    )

    for column in (
        "first_observed_date",
        "label_available_date",
    ):
        df[column] = pd.to_datetime(df[column])

    df["candidate_id"] = [
        f"candidate_{i}" for i in range(len(df))
    ]

    df["job_id"] = [
        f"job_{i}" for i in range(len(df))
    ]

    for column in split.NUMERIC_FEATURES:
        df[column] = 2.0

    df["contract_type"] = "permanent"

    return df


@pytest.mark.parametrize(
    "experiment,expected_train,expected_validation",
    [
        (
            "A",
            {"t0", "t1"},
            {"a0", "a1", "b0", "b1", "late_b"},
        ),
        (
            "B",
            {"t0", "t1", "a0", "a1", "late_a"},
            {"b0", "b1"},
        ),
    ],
)
def test_exact_temporal_membership(
    synthetic_data,
    experiment,
    expected_train,
    expected_validation,
):
    train, validation, test = split.temporal_split(
        synthetic_data,
        split.EXPERIMENTS[experiment],
    )

    assert set(train.application_id) == expected_train

    assert (
        set(validation.application_id)
        == expected_validation
    )

    assert set(test.application_id) == {"x0", "x1"}


@pytest.mark.parametrize("experiment", ["A", "B"])
def test_temporal_label_availability(
    synthetic_data, experiment
):
    cutoff = pd.Timestamp(
        split.EXPERIMENTS[experiment]
    )

    train, validation, test = split.temporal_split(
        synthetic_data, cutoff
    )

    assert (train.first_observed_date < cutoff).all()
    assert (train.label_available_date < cutoff).all()

    assert (
        validation.first_observed_date >= cutoff
    ).all()

    assert (
        validation.first_observed_date < split.TEST_START
    ).all()

    assert (
        validation.label_available_date < split.TEST_START
    ).all()

    assert (
        test.first_observed_date >= split.TEST_START
    ).all()


@pytest.mark.parametrize("experiment", ["A", "B"])
def test_disjoint_application_ids(
    synthetic_data, experiment
):
    parts = split.temporal_split(
        synthetic_data,
        split.EXPERIMENTS[experiment],
    )

    ids = [
        set(part.application_id)
        for part in parts
    ]

    assert ids[0].isdisjoint(ids[1])
    assert ids[0].isdisjoint(ids[2])
    assert ids[1].isdisjoint(ids[2])


def test_same_test_partition_in_both_experiments(
    synthetic_data
):
    test_a = split.temporal_split(
        synthetic_data, split.EXPERIMENTS["A"]
    )[2]

    test_b = split.temporal_split(
        synthetic_data, split.EXPERIMENTS["B"]
    )[2]

    pd.testing.assert_frame_equal(test_a, test_b)


@pytest.mark.parametrize(
    "cutoff",
    ["2020-01-01", "2025-01-01"],
)
def test_empty_partition_rejected(
    synthetic_data, cutoff
):
    with pytest.raises(AssertionError):
        split.temporal_split(synthetic_data, cutoff)


def test_missing_test_partition_rejected(synthetic_data):
    df = synthetic_data.loc[
        synthetic_data.first_observed_date < split.TEST_START
    ]

    with pytest.raises(AssertionError):
        split.temporal_split(df, split.EXPERIMENTS["A"])


@pytest.mark.parametrize(
    "partition_ids",
    [
        ["t0", "t1"],
        ["a0", "a1", "b0", "b1", "late_b"],
        ["x0", "x1"],
    ],
)
def test_single_class_partition_rejected(
    synthetic_data, partition_ids
):
    df = synthetic_data.copy()

    df.loc[
        df.application_id.isin(partition_ids),
        split.TARGET,
    ] = 0

    with pytest.raises(AssertionError):
        split.temporal_split(df, split.EXPERIMENTS["A"])


def test_duplicate_application_across_partitions_rejected(
    synthetic_data
):
    df = synthetic_data.copy()

    df.loc[
        df.application_id == "a0",
        "application_id",
    ] = "t0"

    with pytest.raises(AssertionError):
        split.temporal_split(df, split.EXPERIMENTS["A"])


def test_original_dataframe_not_modified(synthetic_data):
    original = synthetic_data.copy(deep=True)

    train, _, _ = split.temporal_split(
        synthetic_data, split.EXPERIMENTS["A"]
    )

    train.loc[:, split.TARGET] = 1

    pd.testing.assert_frame_equal(
        synthetic_data, original
    )


def test_partition_summary(synthetic_data):
    train, _, _ = split.temporal_split(
        synthetic_data, split.EXPERIMENTS["A"]
    )

    summary = split.partition_summary(train)

    assert summary["rows"] == 2
    assert summary["positive"] == 1
    assert summary["negative"] == 1
    assert summary["positive_rate_percent"] == 50.0
    assert summary["unique_candidates"] == 2
    assert summary["unique_jobs"] == 2

    assert pd.Timestamp(
        summary["date_min"]
    ) == pd.Timestamp("2023-10-01")

    assert pd.Timestamp(
        summary["date_max"]
    ) == pd.Timestamp("2023-12-01")


def test_overlap_summary(synthetic_data):
    left = synthetic_data.iloc[:2].copy()
    right = synthetic_data.iloc[2:4].copy()

    right.loc[
        right.index[0], "candidate_id"
    ] = left.iloc[0].candidate_id

    right.loc[
        right.index[0], "job_id"
    ] = left.iloc[0].job_id

    assert split.overlap_summary(left, right) == {
        "shared_candidates": 1,
        "shared_jobs": 1,
        "shared_pairs": 1,
    }


def test_load_data_from_synthetic_parquet(
    synthetic_data, tmp_path, monkeypatch
):
    path = tmp_path / "synthetic.parquet"

    synthetic_data.iloc[::-1].to_parquet(
        path, index=False
    )

    monkeypatch.setattr(split, "DATA_PATH", path)

    loaded = split.load_data()

    assert len(loaded) == len(synthetic_data)
    assert loaded.application_id.is_unique
    assert loaded.first_observed_date.is_monotonic_increasing

    for column in split.NUMERIC_FEATURES:
        assert str(loaded[column].dtype) == "float64"

    assert set(loaded[split.TARGET]) == {0, 1}


@pytest.mark.parametrize(
    "defect",
    [
        "duplicate_id",
        "single_class",
        "missing_observed_date",
        "missing_label_date",
        "label_before_observation",
    ],
)
def test_invalid_dataset_rejected(
    synthetic_data, defect, tmp_path, monkeypatch
):
    df = synthetic_data.copy()

    if defect == "duplicate_id":
        df.loc[1, "application_id"] = df.loc[
            0, "application_id"
        ]

    elif defect == "single_class":
        df[split.TARGET] = 0

    elif defect == "missing_observed_date":
        df.loc[0, "first_observed_date"] = pd.NaT

    elif defect == "missing_label_date":
        df.loc[0, "label_available_date"] = pd.NaT

    elif defect == "label_before_observation":
        df.loc[0, "label_available_date"] = (
            df.loc[0, "first_observed_date"]
            - pd.Timedelta(days=1)
        )

    path = tmp_path / "invalid_synthetic.parquet"

    df.to_parquet(path, index=False)

    monkeypatch.setattr(split, "DATA_PATH", path)

    with pytest.raises(AssertionError):
        split.load_data()


def test_main_generates_complete_temporal_report(
    synthetic_data, tmp_path, monkeypatch, capsys
):
    import json

    df = synthetic_data.copy()

    # Known candidate and job across temporal partitions.
    df.loc[
        df.application_id == "a0",
        "candidate_id",
    ] = df.loc[
        df.application_id == "t0",
        "candidate_id",
    ].iloc[0]

    df.loc[
        df.application_id == "a0",
        "job_id",
    ] = df.loc[
        df.application_id == "t0",
        "job_id",
    ].iloc[0]

    # One known job in the final test partition.
    df.loc[
        df.application_id == "x0",
        "job_id",
    ] = df.loc[
        df.application_id == "b0",
        "job_id",
    ].iloc[0]

    data_path = tmp_path / "synthetic.parquet"

    report_path = (
        tmp_path
        / "reports"
        / "metrics"
        / "split_summary.json"
    )

    df.to_parquet(data_path, index=False)

    original_data = data_path.read_bytes()

    monkeypatch.setattr(
        split, "DATA_PATH", data_path
    )

    monkeypatch.setattr(
        split, "REPORT_PATH", report_path
    )

    assert not report_path.parent.exists()

    split.main()

    assert report_path.is_file()

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    assert set(report) == {
        "total_rows",
        "features",
        "test_start",
        "experiments",
    }

    assert report["total_rows"] == 11

    assert report["features"] == split.FEATURE_COLUMNS

    assert report["test_start"] == "2025-01-01"

    assert set(report["experiments"]) == {"A", "B"}

    expected = {
        "A": {
            "cutoff": "2024-01-01",
            "train": 2,
            "validation": 5,
            "test": 2,
            "excluded": 2,
            "validation_unseen": 4,
            "test_unseen": 1,
        },
        "B": {
            "cutoff": "2024-07-01",
            "train": 5,
            "validation": 2,
            "test": 2,
            "excluded": 2,
            "validation_unseen": 2,
            "test_unseen": 1,
        },
    }

    for name, values in expected.items():

        experiment = report["experiments"][name]

        assert experiment["validation_start"] == values[
            "cutoff"
        ]

        assert set(experiment) == {
            "validation_start",
            "train",
            "validation",
            "test",
            "excluded_by_cutoff",
            "overlap",
            "validation_unseen_jobs",
            "test_unseen_jobs",
        }

        for partition in ("train", "validation", "test"):

            summary = experiment[partition]

            assert summary["rows"] == values[partition]

            assert (
                summary["positive"] + summary["negative"]
                == summary["rows"]
            )

            assert 0 <= summary["positive_rate_percent"] <= 100

            assert summary["unique_candidates"] > 0
            assert summary["unique_jobs"] > 0

        assert (
            experiment["excluded_by_cutoff"]
            == values["excluded"]
        )

        assert (
            experiment["validation_unseen_jobs"]["rows"]
            == values["validation_unseen"]
        )

        assert (
            experiment["test_unseen_jobs"]["rows"]
            == values["test_unseen"]
        )

        assert (
            experiment["train"]["rows"]
            + experiment["validation"]["rows"]
            + experiment["test"]["rows"]
            + experiment["excluded_by_cutoff"]
            == report["total_rows"]
        )

        assert set(experiment["overlap"]) == {
            "train_validation",
            "train_test",
            "validation_test",
        }

        assert experiment["overlap"]["validation_test"] == {
            "shared_candidates": 0,
            "shared_jobs": 1,
            "shared_pairs": 0,
        }

    experiment_a = report["experiments"]["A"]

    experiment_b = report["experiments"]["B"]

    assert experiment_a["overlap"]["train_validation"] == {
        "shared_candidates": 1,
        "shared_jobs": 1,
        "shared_pairs": 1,
    }

    assert experiment_b["overlap"]["train_validation"] == {
        "shared_candidates": 0,
        "shared_jobs": 0,
        "shared_pairs": 0,
    }

    assert experiment_a["test"] == experiment_b["test"]

    assert experiment_a["test_unseen_jobs"] == (
        experiment_b["test_unseen_jobs"]
    )

    assert experiment_a["test_unseen_jobs"]["positive"] == 1

    output = capsys.readouterr().out

    assert "EXPERIMENTO A" in output
    assert "EXPERIMENTO B" in output
    assert "PARTICIONES COMPLETADAS" in output

    # A second execution must produce identical results.
    original_report = report_path.read_bytes()

    split.main()

    assert report_path.read_bytes() == original_report

    assert data_path.read_bytes() == original_data


def test_main_rejects_invalid_data_without_report(
    synthetic_data, tmp_path, monkeypatch
):
    df = synthetic_data.copy()

    df[split.TARGET] = 0

    data_path = tmp_path / "invalid.parquet"

    report_path = tmp_path / "reports" / "split_summary.json"

    df.to_parquet(data_path, index=False)

    monkeypatch.setattr(
        split, "DATA_PATH", data_path
    )

    monkeypatch.setattr(
        split, "REPORT_PATH", report_path
    )

    with pytest.raises(AssertionError):
        split.main()

    assert not report_path.exists()
    assert not report_path.parent.exists()
