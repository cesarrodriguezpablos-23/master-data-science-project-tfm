"""Reproduce historical drift analysis for experiment B."""

import argparse
import hashlib
import json

from datetime import datetime, timezone
from pathlib import Path

from src.split_data import (
    load_data,
    temporal_split,
    partition_summary,
)

from src.monitoring.drift import (
    FEATURES,
    build_drift_report,
)


from src.paths import resolve_workspace


ROOT = resolve_workspace()

EXPERIMENT = "B"

EXPECTED_ROWS = {
    "train": 2280,
    "validation": 1339,
    "test": 860,
}

EXPECTED_VALIDATION_START = "2024-07-01"

EXPECTED_TEST_START = "2025-01-01"


def sha256_file(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def build_historical_report():

    source = (
        ROOT
        / "data/gold/development_processes.parquet"
    )

    summary_path = (
        ROOT
        / "reports/metrics/split_summary.json"
    )

    original = json.loads(
        summary_path.read_text(
            encoding="utf-8-sig"
        )
    )

    experiment = original["experiments"][EXPERIMENT]

    if (
        experiment["validation_start"]
        != EXPECTED_VALIDATION_START
    ):
        raise ValueError(
            "Unexpected validation cutoff."
        )

    if original["test_start"] != EXPECTED_TEST_START:
        raise ValueError(
            "Unexpected test cutoff."
        )

    if set(original["features"]) != set(FEATURES):
        raise ValueError(
            "Unexpected feature schema."
        )

    df = load_data()

    if len(df) != original["total_rows"]:
        raise ValueError(
            "Unexpected Gold dataset size."
        )

    train, validation, test = temporal_split(
        df,
        experiment["validation_start"],
    )

    partitions = {
        "train": train,
        "validation": validation,
        "test": test,
    }

    summaries = {}

    for name, partition in partitions.items():

        actual = partition_summary(partition)

        if len(partition) != EXPECTED_ROWS[name]:

            raise ValueError(
                f"Unexpected partition size: {name}"
            )

        if actual != experiment[name]:

            raise ValueError(
                f"Original partition mismatch: {name}"
            )

        summaries[name] = actual

    excluded = len(df) - sum(
        len(partition)
        for partition in partitions.values()
    )

    if excluded != experiment["excluded_by_cutoff"]:

        raise ValueError(
            "Unexpected excluded row count."
        )

    validation_report = build_drift_report(
        train,
        validation,
    )

    test_report = build_drift_report(
        train,
        test,
    )

    return {
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "experiment": EXPERIMENT,
        "monitoring_scope": "historical_replay",
        "source_dataset": source.name,
        "source_dataset_sha256": sha256_file(source),
        "original_split_summary_sha256": sha256_file(
            summary_path
        ),
        "total_gold_rows": len(df),
        "validation_start": EXPECTED_VALIDATION_START,
        "test_start": EXPECTED_TEST_START,
        "original_partitions_verified": True,
        "excluded_by_cutoff": excluded,
        "partitions": summaries,
        "comparisons": {
            "train_vs_validation": validation_report,
            "train_vs_test": test_report,
        },
        "statistical_limitations": [
            "Historical replay, not live production monitoring.",
            "Numeric KS p-values assume independent observations.",
            "Discrete features and shared jobs may affect inference.",
            "Bonferroni correction is applied within each comparison.",
            "Categorical drift uses a descriptive effect threshold.",
            "Target prevalence change does not establish concept drift.",
        ],
        "raw_data_included": False,
        "individual_predictions_included": False,
        "model_retrained": False,
        "deployment_approved": False,
        "deployment_decision": "NO-GO",
        "human_review_required": True,
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--output",
        type=Path,
        default=(
            ROOT
            / "reports/monitoring/historical_drift.json"
        ),
    )

    args = parser.parse_args()

    report = build_historical_report()

    args.output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    args.output.write_text(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )

    print(json.dumps(
        report,
        indent=4,
        ensure_ascii=False,
        allow_nan=False,
    ))

    print("\nHISTORICAL DATA DRIFT: PASS")


if __name__ == "__main__":

    main()
