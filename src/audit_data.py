"""Auditoria de calidad e integridad referencial de JTH."""


import pandas as pd


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()
BRONZE = ROOT / "data" / "bronze"


def audit_dataset():

    candidates = pd.read_csv(
        BRONZE / "candidates.csv",
        dtype={"candidate_id": str},
        low_memory=False,
    )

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

    print("=" * 70)
    print("SMARTRECRUIT AI - AUDITORIA DE CALIDAD")
    print("=" * 70)

    print("\n1. CLAVES PRIMARIAS")

    for name, df, key in [
        ("Candidates", candidates, "candidate_id"),
        ("Jobs", jobs, "job_id"),
        ("History", history, "application_id"),
    ]:
        print(f"\nTabla: {name}")
        print(f"Registros: {len(df)}")
        print(f"IDs nulos: {df[key].isna().sum()}")
        print(f"IDs duplicados: {df[key].duplicated().sum()}")

    print("\n2. INTEGRIDAD REFERENCIAL")

    print(
        "Candidatos sin correspondencia:",
        (~history["candidate_id"].isin(
            candidates["candidate_id"]
        )).sum(),
    )

    print(
        "Ofertas sin correspondencia:",
        (~history["job_id"].isin(
            jobs["job_id"]
        )).sum(),
    )

    print(
        "Pares candidato-oferta repetidos:",
        history.duplicated(
            subset=["candidate_id", "job_id"]
        ).sum(),
    )

    print("\n3. ETAPAS DEL PROCESO DE SELECCION")

    print(
        history["last_stage_reached"]
        .value_counts(dropna=False)
        .to_string()
    )

    print("\n4. ENTREVISTAS Y FINALIZACION")

    interview = history["1st_interview_date"].notna()
    finished = history["end_of_process_date"].notna()

    print(
        pd.crosstab(
            interview,
            finished,
            rownames=["Entrevista registrada"],
            colnames=["Fecha de fin registrada"],
            margins=True,
        ).to_string()
    )

    later_stages = [
        "2nd_interview_date",
        "3rd_interview_date",
        "4th_interview_date",
        "job_offer_proposed_date",
        "job_offer_accepted_date",
    ]

    print(
        "\nEtapas posteriores sin primera entrevista:",
        (
            ~interview
            & history[later_stages].notna().any(axis=1)
        ).sum(),
    )

    print("\n5. CALIDAD DE LAS FECHAS")

    for column in history.columns:

        if not column.endswith("_date"):
            continue

        dates = pd.to_datetime(
            history[column],
            errors="coerce",
        )

        invalid = (
            history[column].notna() & dates.isna()
        ).sum()

        print(
            f"{column}: invalidas={invalid}, "
            f"min={dates.min()}, max={dates.max()}"
        )

    print("\n6. AREAS PROFESIONALES DE LAS OFERTAS")

    for column in [
        "expertise_area",
        "job_category",
        "llm_expertise_area",
        "llm_job_category",
    ]:

        print(f"\nVariable: {column}")

        counts = (
            jobs[column]
            .dropna()
            .astype(str)
            .str.split(";")
            .explode()
            .str.strip()
            .value_counts()
        )

        print(counts.head(30).to_string())

    print("\n7. EXPERIENCIA PROFESIONAL")

    print("\nCandidatos:")
    print(
        candidates["years_experience"]
        .value_counts(dropna=False)
        .to_string()
    )

    print("\nOfertas:")
    print(
        jobs["years_experience"]
        .value_counts(dropna=False)
        .to_string()
    )

    print("\n" + "=" * 70)
    print("AUDITORIA COMPLETADA")
    print("=" * 70)


if __name__ == "__main__":
    audit_dataset()
