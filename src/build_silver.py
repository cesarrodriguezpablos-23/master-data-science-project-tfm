"""Construccion de la capa Silver de SmartRecruit AI."""

import json

import pandas as pd


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()
BRONZE = ROOT / "data" / "bronze"
SILVER = ROOT / "data" / "silver"
METRICS = ROOT / "reports" / "metrics"

CANDIDATE_COLUMNS = [
    "candidate_id",
    "create_date",
    "skills",
    "expertise_area",
    "job_category",
    "years_experience",
    "contract_type",
    "llm_hard_skills",
    "llm_programming_languages",
    "llm_tools_technologies",
    "llm_years_of_work_experience",
]

JOB_COLUMNS = [
    "job_id",
    "create_date",
    "skills",
    "expertise_area",
    "job_category",
    "years_experience",
    "contract_type",
    "llm_hard_skills",
    "llm_programming_languages",
    "llm_tools_technologies",
    "llm_required_years_of_work_experience",
]

HISTORY_COLUMNS = [
    "application_id",
    "candidate_id",
    "job_id",
    "spontaneous_application_date",
    "shortlist_date",
    "qualification_date",
    "resume_sent_to_company_date",
    "1st_interview_date",
    "2nd_interview_date",
    "3rd_interview_date",
    "4th_interview_date",
    "job_offer_proposed_date",
    "job_offer_accepted_date",
    "end_of_process_date",
    "last_stage_reached",
]


def normalize_text(value):

    if pd.isna(value):
        return pd.NA

    value = str(value).strip().lower()

    return value if value else pd.NA


def normalize_list(value):

    if pd.isna(value):
        return pd.NA

    items = {
        item.strip().lower()
        for item in str(value).split(";")
        if item.strip()
    }

    return ";".join(sorted(items)) if items else pd.NA


def clean_table(df, primary_key):

    df = df.copy()

    if df[primary_key].isna().any():
        raise ValueError(f"IDs nulos en {primary_key}")

    if df[primary_key].duplicated().any():
        raise ValueError(f"IDs duplicados en {primary_key}")

    for column in df.columns:

        if column.endswith("_date"):

            parsed = pd.to_datetime(
                df[column],
                errors="coerce",
            )

            invalid = df[column].notna() & parsed.isna()

            if invalid.any():
                raise ValueError(
                    f"Fechas invalidas en {column}"
                )

            df[column] = parsed

        elif column.endswith("_id"):
            df[column] = df[column].astype("string")

        elif column in [
            "skills",
            "expertise_area",
            "job_category",
            "contract_type",
            "llm_hard_skills",
            "llm_programming_languages",
            "llm_tools_technologies",
        ]:

            df[column] = (
                df[column]
                .map(normalize_list)
                .astype("string")
            )

        elif column in [
            "years_experience",
            "llm_years_of_work_experience",
            "last_stage_reached",
        ]:

            df[column] = (
                df[column]
                .map(normalize_text)
                .astype("string")
            )

    return df


def build_silver():

    SILVER.mkdir(parents=True, exist_ok=True)
    METRICS.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("SMARTRECRUIT AI - CAPA SILVER")
    print("=" * 70)

    candidates = pd.read_csv(
        BRONZE / "candidates.csv",
        usecols=CANDIDATE_COLUMNS,
        dtype={"candidate_id": str},
        low_memory=False,
    )

    jobs = pd.read_csv(
        BRONZE / "jobs.csv",
        usecols=JOB_COLUMNS,
        dtype={"job_id": str},
        low_memory=False,
    )

    history = pd.read_csv(
        BRONZE / "history.csv",
        usecols=HISTORY_COLUMNS,
        dtype={
            "application_id": str,
            "candidate_id": str,
            "job_id": str,
        },
        low_memory=False,
    )

    candidates = clean_table(
        candidates, "candidate_id"
    )

    jobs = clean_table(
        jobs, "job_id"
    )

    history = clean_table(
        history, "application_id"
    )

    missing_candidates = (
        ~history["candidate_id"].isin(
            candidates["candidate_id"]
        )
    ).sum()

    missing_jobs = (
        ~history["job_id"].isin(jobs["job_id"])
    ).sum()

    if missing_candidates or missing_jobs:
        raise ValueError("Error de integridad referencial")

    report = {
        "layer": "silver",
        "source_record": "21390581",
        "missing_candidate_references": int(
            missing_candidates
        ),
        "missing_job_references": int(missing_jobs),
        "tables": {},
    }

    for name, df, key in [
        ("candidates", candidates, "candidate_id"),
        ("jobs", jobs, "job_id"),
        ("history", history, "application_id"),
    ]:

        destination = SILVER / f"{name}.parquet"

        df.to_parquet(
            destination,
            index=False,
            engine="pyarrow",
            compression="snappy",
        )

        report["tables"][name] = {
            "rows": int(len(df)),
            "columns": int(len(df.columns)),
            "null_primary_keys": int(
                df[key].isna().sum()
            ),
            "duplicate_primary_keys": int(
                df[key].duplicated().sum()
            ),
            "size_bytes": destination.stat().st_size,
            "missing_percent": {
                column: round(float(value), 2)
                for column, value in (
                    df.isna().mean() * 100
                ).items()
            },
        }

        print(f"\n[OK] {name}.parquet")
        print(f"Filas: {len(df)}")
        print(f"Columnas: {len(df.columns)}")
        print(
            f"Tamano: "
            f"{destination.stat().st_size / 1024**2:.2f} MB"
        )

    report["repeated_candidate_job_pairs"] = int(
        history.duplicated(
            subset=["candidate_id", "job_id"]
        ).sum()
    )

    report_path = METRICS / "silver_quality.json"

    report_path.write_text(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\nIntegridad referencial: OK")
    print("Claves primarias: OK")
    print("Atributos personales no necesarios: excluidos")
    print(f"Informe de calidad: {report_path}")

    print("\n" + "=" * 70)
    print("CAPA SILVER COMPLETADA")
    print("=" * 70)


if __name__ == "__main__":
    build_silver()
