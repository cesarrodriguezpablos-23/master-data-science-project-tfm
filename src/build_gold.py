"""Construccion del dataset analitico Gold de SmartRecruit AI."""

import json

import pandas as pd


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()
SILVER = ROOT / "data" / "silver"
GOLD = ROOT / "data" / "gold"
METRICS = ROOT / "reports" / "metrics"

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

INITIAL_COLUMNS = [
    "spontaneous_application_date",
    "shortlist_date",
    "qualification_date",
    "resume_sent_to_company_date",
]

OUTCOME_COLUMNS = [
    "1st_interview_date",
    "2nd_interview_date",
    "3rd_interview_date",
    "4th_interview_date",
    "job_offer_proposed_date",
    "job_offer_accepted_date",
]

ADVANCED_STAGES = {
    "1st interview",
    "2nd interview",
    "3rd interview",
    "4th interview",
    "offer received",
    "offer accepted",
}


def count_items(value):

    if pd.isna(value):
        return float("nan")

    items = {
        item.strip().lower()
        for item in str(value).split(";")
        if item.strip()
        and not item.strip().startswith("_rare_")
    }

    return len(items)


def build_gold():

    GOLD.mkdir(parents=True, exist_ok=True)
    METRICS.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("SMARTRECRUIT AI - CAPA GOLD")
    print("=" * 70)

    jobs = pd.read_parquet(
        SILVER / "jobs.parquet"
    )

    history = pd.read_parquet(
        SILVER / "history.parquet"
    )

    development = jobs["expertise_area"].map(
        lambda value: (
            False if pd.isna(value)
            else "development" in value.split(";")
        )
    )

    jobs = jobs.loc[development].copy()

    cohort = history.merge(
        jobs,
        on="job_id",
        how="inner",
        validate="many_to_one",
    )

    positive = (
        cohort[OUTCOME_COLUMNS].notna().any(axis=1)
        | cohort["last_stage_reached"].isin(
            ADVANCED_STAGES
        )
    )

    finished = cohort["end_of_process_date"].notna()

    negative = ~positive & finished

    cohort["target"] = pd.Series(
        pd.NA,
        index=cohort.index,
        dtype="Int64",
    )

    cohort.loc[positive, "target"] = 1
    cohort.loc[negative, "target"] = 0

    cohort["first_observed_date"] = (
        cohort[INITIAL_COLUMNS].min(axis=1)
    )

    cohort["first_outcome_date"] = (
        cohort[OUTCOME_COLUMNS].min(axis=1)
    )

    cohort["label_available_date"] = (
        cohort["first_outcome_date"].where(
            positive,
            cohort["end_of_process_date"],
        )
    )

    cohort["required_skills_count"] = (
        cohort["skills"].map(count_items)
    )

    cohort["required_hard_skills_count"] = (
        cohort["llm_hard_skills"].map(count_items)
    )

    cohort["required_programming_count"] = (
        cohort["llm_programming_languages"]
        .map(count_items)
    )

    cohort["required_tools_count"] = (
        cohort["llm_tools_technologies"]
        .map(count_items)
    )

    cohort["required_experience_years"] = (
        pd.to_numeric(
            cohort[
                "llm_required_years_of_work_experience"
            ],
            errors="coerce",
        )
    )

    cohort["expertise_count"] = (
        cohort["expertise_area"].map(count_items)
    )

    cohort["job_age_days"] = (
        cohort["first_observed_date"]
        - cohort["create_date"]
    ).dt.days

    negative_job_age = int(
        (cohort["job_age_days"] < 0).sum()
    )

    cohort.loc[
        cohort["job_age_days"] < 0,
        "job_age_days",
    ] = float("nan")

    labelled = cohort.dropna(
        subset=["target"]
    ).copy()

    missing_dates = int(
        labelled["first_observed_date"]
        .isna().sum()
    )

    labelled = labelled.dropna(
        subset=["first_observed_date"]
    ).copy()

    invalid_order = (
        labelled["label_available_date"].notna()
        & (
            labelled["label_available_date"]
            < labelled["first_observed_date"]
        )
    )

    invalid_order_count = int(invalid_order.sum())

    labelled = labelled.loc[~invalid_order].copy()

    labelled["target"] = (
        labelled["target"].astype(int)
    )

    metadata_columns = [
        "application_id",
        "candidate_id",
        "job_id",
        "first_observed_date",
        "label_available_date",
    ]

    gold = labelled[
        metadata_columns
        + FEATURE_COLUMNS
        + ["target"]
    ].copy()

    gold = gold.sort_values(
        ["first_observed_date", "application_id"]
    ).reset_index(drop=True)

    assert gold["application_id"].is_unique

    assert gold["target"].isin([0, 1]).all()

    assert gold["target"].nunique() == 2

    assert not gold["first_observed_date"].isna().any()

    destination = GOLD / "development_processes.parquet"

    gold.to_parquet(
        destination,
        index=False,
        engine="pyarrow",
        compression="snappy",
    )

    report = {
        "layer": "gold",
        "population": "development",
        "original_processes": int(len(cohort)),
        "unknown_outcomes": int(
            cohort["target"].isna().sum()
        ),
        "excluded_missing_initial_date": missing_dates,
        "excluded_invalid_event_order": invalid_order_count,
        "negative_job_age_values": negative_job_age,
        "final_rows": int(len(gold)),
        "positive": int(gold["target"].sum()),
        "negative": int(
            (gold["target"] == 0).sum()
        ),
        "positive_rate_percent": round(
            float(gold["target"].mean() * 100),
            2,
        ),
        "missing_label_available_date": int(
            gold["label_available_date"].isna().sum()
        ),
        "feature_count": len(FEATURE_COLUMNS),
        "features": FEATURE_COLUMNS,
        "missing_percent": {
            column: round(float(value), 2)
            for column, value in (
                gold[FEATURE_COLUMNS].isna().mean()
                * 100
            ).items()
        },
        "date_min": str(
            gold["first_observed_date"].min()
        ),
        "date_max": str(
            gold["first_observed_date"].max()
        ),
        "size_bytes": destination.stat().st_size,
    }

    report_path = METRICS / "gold_quality.json"

    report_path.write_text(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(json.dumps(report, indent=4))

    print("\n[OK] Dataset Gold generado")
    print(f"Archivo: {destination}")

    print("\n" + "=" * 70)
    print("CAPA GOLD COMPLETADA")
    print("=" * 70)


if __name__ == "__main__":
    build_gold()
