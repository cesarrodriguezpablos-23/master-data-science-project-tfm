"""Validacion de la poblacion de estudio de SmartRecruit AI."""


import pandas as pd


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()
BRONZE = ROOT / "data" / "bronze"


def validate_cohort():

    jobs = pd.read_csv(
        BRONZE / "jobs.csv",
        dtype={"job_id": str},
        low_memory=False,
    )

    history = pd.read_csv(
        BRONZE / "history.csv",
        dtype={
            "application_id": str,
            "candidate_id": str,
            "job_id": str,
        },
        low_memory=False,
    )

    def is_development(value):
        if pd.isna(value):
            return False

        areas = {
            item.strip().lower()
            for item in str(value).split(";")
        }

        return "development" in areas

    development_jobs = jobs.loc[
        jobs["expertise_area"].map(is_development)
    ].copy()

    cohort = history.merge(
        development_jobs[["job_id"]],
        on="job_id",
        how="inner",
        validate="many_to_one",
    )

    print("=" * 70)
    print("SMARTRECRUIT AI - VALIDACION DE LA POBLACION")
    print("=" * 70)

    print("\n1. POBLACION DE ESTUDIO")
    print(f"Ofertas de desarrollo: {len(development_jobs)}")
    print(f"Procesos asociados: {len(cohort)}")
    print(f"Candidatos unicos: {cohort['candidate_id'].nunique()}")
    print(f"Ofertas con procesos: {cohort['job_id'].nunique()}")

    interview_columns = [
        "1st_interview_date",
        "2nd_interview_date",
        "3rd_interview_date",
        "4th_interview_date",
        "job_offer_proposed_date",
        "job_offer_accepted_date",
    ]

    advanced_stages = {
        "1st Interview",
        "2nd Interview",
        "3rd Interview",
        "4th Interview",
        "Offer Received",
        "Offer Accepted",
    }

    positive = (
        cohort[interview_columns].notna().any(axis=1)
        | cohort["last_stage_reached"].isin(advanced_stages)
    )

    finished = cohort["end_of_process_date"].notna()

    negative = ~positive & finished
    unknown = ~positive & ~finished

    cohort["target"] = pd.Series(
        pd.NA,
        index=cohort.index,
        dtype="Int64",
    )

    cohort.loc[positive, "target"] = 1
    cohort.loc[negative, "target"] = 0

    print("\n2. DEFINICION DE LA VARIABLE OBJETIVO")
    print(f"Positivos: {positive.sum()}")
    print(f"Negativos: {negative.sum()}")
    print(f"Indeterminados: {unknown.sum()}")

    labelled = cohort.dropna(subset=["target"]).copy()

    print(f"\nProcesos etiquetados: {len(labelled)}")

    if not labelled.empty:

        print("\nDistribucion absoluta:")
        print(
            labelled["target"]
            .value_counts()
            .sort_index()
            .to_string()
        )

        print("\nDistribucion porcentual:")
        print(
            labelled["target"]
            .value_counts(normalize=True)
            .mul(100)
            .round(2)
            .sort_index()
            .to_string()
        )

    print("\n3. ETAPAS DE SELECCION")
    print(
        cohort["last_stage_reached"]
        .value_counts()
        .to_string()
    )

    print("\n4. COBERTURA TEMPORAL")

    initial_columns = [
        "spontaneous_application_date",
        "shortlist_date",
        "qualification_date",
        "resume_sent_to_company_date",
    ]

    initial_dates = cohort[initial_columns].apply(
        pd.to_datetime,
        errors="coerce",
    )

    cohort["first_observed_preinterview_date"] = (
        initial_dates.min(axis=1)
    )

    print(
        "Procesos sin fecha previa a entrevista registrada:",
        cohort["first_observed_preinterview_date"].isna().sum(),
    )

    cohort["year"] = (
        cohort["first_observed_preinterview_date"].dt.year
    )

    print("\nProcesos por anio y resultado:")
    print(
        pd.crosstab(
            cohort["year"],
            cohort["target"],
        ).to_string()
    )

    print("\n5. PARES REPETIDOS")
    print(
        "Pares candidato-oferta repetidos:",
        cohort.duplicated(
            subset=["candidate_id", "job_id"]
        ).sum(),
    )

    print("\n" + "=" * 70)
    print("VALIDACION DE LA POBLACION COMPLETADA")
    print("=" * 70)


if __name__ == "__main__":
    validate_cohort()
