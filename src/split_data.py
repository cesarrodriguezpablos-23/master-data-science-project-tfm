import json

import pandas as pd


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()

DATA_PATH = (
    ROOT / "data" / "gold"
    / "development_processes.parquet"
)

REPORT_PATH = (
    ROOT / "reports" / "metrics"
    / "split_summary.json"
)

FEATURE_COLUMNS = [
    "required_skills_count",
    "required_hard_skills_count",
    "required_programming_count",
    "required_tools_count",
    "required_experience_years",
    "contract_type",
    "expertise_count",
    "job_age_days",
]

NUMERIC_FEATURES = [
    column for column in FEATURE_COLUMNS
    if column != "contract_type"
]

CATEGORICAL_FEATURES = ["contract_type"]

TARGET = "target"

EXPERIMENTS = {
    "A": "2024-01-01",
    "B": "2024-07-01",
}

TEST_START = pd.Timestamp("2025-01-01")


def load_data():

    df = pd.read_parquet(DATA_PATH)

    for column in [
        "first_observed_date",
        "label_available_date",
    ]:
        df[column] = pd.to_datetime(df[column])

    for column in NUMERIC_FEATURES:
        df[column] = pd.to_numeric(
            df[column], errors="raise"
        ).astype("float64")

    df["contract_type"] = (
        df["contract_type"].astype("object")
    )

    df[TARGET] = df[TARGET].astype(int)

    assert df["application_id"].is_unique

    assert set(df[TARGET].unique()) == {0, 1}

    assert df["first_observed_date"].notna().all()

    assert df["label_available_date"].notna().all()

    assert (
        df["label_available_date"]
        >= df["first_observed_date"]
    ).all()

    return df.sort_values(
        ["first_observed_date", "application_id"]
    ).reset_index(drop=True)


def temporal_split(df, validation_start):

    validation_start = pd.Timestamp(validation_start)

    train = df.loc[
        (df["first_observed_date"] < validation_start)
        & (
            df["label_available_date"]
            < validation_start
        )
    ].copy()

    validation = df.loc[
        (df["first_observed_date"] >= validation_start)
        & (df["first_observed_date"] < TEST_START)
        & (df["label_available_date"] < TEST_START)
    ].copy()

    test = df.loc[
        df["first_observed_date"] >= TEST_START
    ].copy()

    assert len(train) > 0
    assert len(validation) > 0
    assert len(test) > 0

    assert train["label_available_date"].max() < validation_start

    assert validation["label_available_date"].max() < TEST_START

    partitions = [train, validation, test]

    for part in partitions:
        assert set(part[TARGET].unique()) == {0, 1}

    for i, left in enumerate(partitions):
        for right in partitions[i + 1:]:
            assert not (
                set(left["application_id"])
                & set(right["application_id"])
            )

    return train, validation, test


def partition_summary(df):

    return {
        "rows": len(df),
        "positive": int(df[TARGET].sum()),
        "negative": int((df[TARGET] == 0).sum()),
        "positive_rate_percent": round(
            float(df[TARGET].mean() * 100), 2
        ),
        "unique_candidates": int(
            df["candidate_id"].nunique()
        ),
        "unique_jobs": int(
            df["job_id"].nunique()
        ),
        "date_min": str(
            df["first_observed_date"].min()
        ),
        "date_max": str(
            df["first_observed_date"].max()
        ),
    }


def overlap_summary(left, right):

    left_pairs = set(
        zip(left["candidate_id"], left["job_id"])
    )

    right_pairs = set(
        zip(right["candidate_id"], right["job_id"])
    )

    return {
        "shared_candidates": len(
            set(left["candidate_id"])
            & set(right["candidate_id"])
        ),
        "shared_jobs": len(
            set(left["job_id"])
            & set(right["job_id"])
        ),
        "shared_pairs": len(
            left_pairs & right_pairs
        ),
    }


def main():

    df = load_data()

    results = {
        "total_rows": len(df),
        "features": FEATURE_COLUMNS,
        "test_start": str(TEST_START.date()),
        "experiments": {},
    }

    print("=" * 70)
    print("SMARTRECRUIT AI - PARTICIONES TEMPORALES")
    print("=" * 70)

    for name, cutoff in EXPERIMENTS.items():

        train, validation, test = temporal_split(
            df, cutoff
        )

        validation_unseen = validation.loc[
            ~validation["job_id"].isin(train["job_id"])
        ]

        known_jobs = set(train["job_id"]) | set(
            validation["job_id"]
        )

        test_unseen = test.loc[
            ~test["job_id"].isin(known_jobs)
        ]

        results["experiments"][name] = {
            "validation_start": cutoff,
            "train": partition_summary(train),
            "validation": partition_summary(validation),
            "test": partition_summary(test),
            "excluded_by_cutoff": (
                len(df)
                - len(train)
                - len(validation)
                - len(test)
            ),
            "overlap": {
                "train_validation": overlap_summary(
                    train, validation
                ),
                "train_test": overlap_summary(
                    train, test
                ),
                "validation_test": overlap_summary(
                    validation, test
                ),
            },
            "validation_unseen_jobs": partition_summary(
                validation_unseen
            ),
            "test_unseen_jobs": partition_summary(
                test_unseen
            ),
        }

        print(f"\nEXPERIMENTO {name}")

        print(json.dumps(
            results["experiments"][name],
            indent=4,
            ensure_ascii=False,
        ))

    REPORT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    REPORT_PATH.write_text(
        json.dumps(
            results,
            indent=4,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    print("\n[OK] Informe de particiones generado")
    print("[OK] Validaciones temporales superadas")
    print("[OK] Sin application_id compartidos")

    print("\n" + "=" * 70)
    print("PARTICIONES COMPLETADAS")
    print("=" * 70)


if __name__ == "__main__":
    main()
