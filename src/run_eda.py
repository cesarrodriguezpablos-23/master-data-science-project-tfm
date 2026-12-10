"""Analisis exploratorio reproducible de SmartRecruit AI."""

import json

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()
SILVER = ROOT / "data" / "silver"
FIGURES = ROOT / "reports" / "figures"
METRICS = ROOT / "reports" / "metrics"

sns.set_theme(style="whitegrid", palette="deep")

BLUE = "#2563EB"
GREEN = "#059669"
GRAY = "#94A3B8"


def save_figure(name):

    plt.tight_layout()

    plt.savefig(
        FIGURES / name,
        dpi=180,
        bbox_inches="tight",
        facecolor="white",
    )

    plt.close()

    print(f"[OK] {name}")


def run_eda():

    FIGURES.mkdir(parents=True, exist_ok=True)
    METRICS.mkdir(parents=True, exist_ok=True)

    candidates = pd.read_parquet(
        SILVER / "candidates.parquet"
    )

    jobs = pd.read_parquet(
        SILVER / "jobs.parquet"
    )

    history = pd.read_parquet(
        SILVER / "history.parquet"
    )

    print("=" * 70)
    print("SMARTRECRUIT AI - ANALISIS EXPLORATORIO")
    print("=" * 70)

    development = jobs["expertise_area"].map(
        lambda value: (
            False if pd.isna(value)
            else "development" in value.split(";")
        )
    )

    development_jobs = jobs.loc[development].copy()

    cohort = history.merge(
        development_jobs[["job_id"]],
        on="job_id",
        how="inner",
        validate="many_to_one",
    )

    interview_columns = [
        "1st_interview_date",
        "2nd_interview_date",
        "3rd_interview_date",
        "4th_interview_date",
        "job_offer_proposed_date",
        "job_offer_accepted_date",
    ]

    advanced_stages = {
        "1st interview",
        "2nd interview",
        "3rd interview",
        "4th interview",
        "offer received",
        "offer accepted",
    }

    positive = (
        cohort[interview_columns].notna().any(axis=1)
        | cohort["last_stage_reached"].isin(
            advanced_stages
        )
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

    labelled = cohort.dropna(
        subset=["target"]
    ).copy()

    # 01. Distribucion de resultados

    counts = [
        int(negative.sum()),
        int(positive.sum()),
        int(unknown.sum()),
    ]

    plt.figure(figsize=(10, 6))

    bars = plt.bar(
        [
            "Finalizado sin\nentrevista registrada",
            "Entrevista\no posterior",
            "Indeterminado",
        ],
        counts,
        color=[BLUE, GREEN, GRAY],
    )

    plt.bar_label(bars, padding=4)
    plt.ylim(0, max(counts) * 1.15)
    plt.ylabel("Numero de procesos")
    plt.title("Distribucion de resultados - Desarrollo")

    save_figure("01_distribucion_resultados.png")

    # 02. Distribucion de la variable objetivo

    target_counts = (
        labelled["target"]
        .value_counts()
        .sort_index()
    )

    plt.figure(figsize=(8, 6))

    plt.pie(
        target_counts.values,
        labels=[
            "Sin entrevista registrada",
            "Entrevista o posterior",
        ],
        autopct="%1.2f%%",
        colors=[BLUE, GREEN],
        startangle=90,
        wedgeprops={"width": 0.45},
    )

    plt.title("Distribucion de la variable objetivo")

    save_figure("02_variable_objetivo.png")

    # 03. Valores ausentes en candidatos

    missing_candidates = (
        candidates.isna().mean()
        .mul(100)
        .sort_values()
    )

    missing_candidates = missing_candidates[
        missing_candidates > 0
    ]

    plt.figure(figsize=(10, 6))

    plt.barh(
        missing_candidates.index,
        missing_candidates.values,
        color=BLUE,
    )

    plt.xlim(0, 100)
    plt.xlabel("Valores ausentes (%)")
    plt.title("Calidad de datos - Candidatos")

    save_figure("03_nulos_candidatos.png")

    # 04. Valores ausentes en ofertas

    missing_jobs = (
        jobs.isna().mean()
        .mul(100)
        .sort_values()
    )

    missing_jobs = missing_jobs[
        missing_jobs > 0
    ]

    plt.figure(figsize=(10, 6))

    plt.barh(
        missing_jobs.index,
        missing_jobs.values,
        color=GREEN,
    )

    plt.xlim(0, 100)
    plt.xlabel("Valores ausentes (%)")
    plt.title("Calidad de datos - Ofertas")

    save_figure("04_nulos_ofertas.png")

    # 05. Ultima etapa registrada

    stage_counts = (
        cohort["last_stage_reached"]
        .value_counts()
        .sort_values()
    )

    plt.figure(figsize=(10, 7))

    plt.barh(
        stage_counts.index,
        stage_counts.values,
        color=BLUE,
    )

    plt.xlabel("Numero de procesos")
    plt.title("Ultima etapa registrada del proceso")

    save_figure("05_etapas_seleccion.png")

    # 06. Evolucion temporal

    initial_columns = [
        "spontaneous_application_date",
        "shortlist_date",
        "qualification_date",
        "resume_sent_to_company_date",
    ]

    cohort["first_observed_date"] = (
        cohort[initial_columns].min(axis=1)
    )

    cohort["year"] = (
        cohort["first_observed_date"].dt.year
    )

    annual = pd.crosstab(
        cohort["year"],
        cohort["target"],
    ).reindex(
        columns=[0, 1],
        fill_value=0,
    )

    annual.index = annual.index.astype(int)

    annual.columns = [
        "Sin entrevista registrada",
        "Entrevista o posterior",
    ]

    annual.plot(
        kind="bar",
        stacked=True,
        figsize=(11, 6),
        color=[BLUE, GREEN],
    )

    plt.title("Evolucion temporal de procesos etiquetados")
    plt.xlabel("Anio")
    plt.ylabel("Numero de procesos")
    plt.xticks(rotation=0)

    save_figure("06_evolucion_temporal.png")

    # 07. Tasa positiva anual

    annual_rate = (
        annual["Entrevista o posterior"]
        / annual.sum(axis=1)
        * 100
    )

    plt.figure(figsize=(10, 6))

    plt.plot(
        annual_rate.index,
        annual_rate.values,
        marker="o",
        linewidth=2.5,
        color=GREEN,
    )

    plt.ylim(0, 100)
    plt.xticks(annual_rate.index)
    plt.xlabel("Anio")
    plt.ylabel("Tasa positiva (%)")
    plt.title("Evolucion de la tasa positiva observada")

    save_figure("07_tasa_positiva_anual.png")

    # 08. Areas profesionales

    areas = (
        jobs["expertise_area"]
        .dropna()
        .str.split(";")
        .explode()
        .value_counts()
        .head(10)
        .sort_values()
    )

    plt.figure(figsize=(10, 7))

    plt.barh(
        areas.index,
        areas.values,
        color=BLUE,
    )

    plt.xlabel("Numero de ofertas")
    plt.title("Principales areas profesionales")

    save_figure("08_areas_profesionales.png")

    # Informe de resultados

    summary = {
        "population": "development",
        "development_jobs": int(
            len(development_jobs)
        ),
        "total_processes": int(len(cohort)),
        "unique_candidates": int(
            cohort["candidate_id"].nunique()
        ),
        "positive": int(positive.sum()),
        "negative": int(negative.sum()),
        "unknown": int(unknown.sum()),
        "labelled_processes": int(len(labelled)),
        "positive_rate_percent": round(
            float(labelled["target"].mean() * 100),
            2,
        ),
        "labelled_coverage_percent": round(
            len(labelled) / len(cohort) * 100,
            2,
        ),
        "majority_baseline_accuracy": round(
            float(
                labelled["target"]
                .value_counts(normalize=True)
                .max()
            ),
            4,
        ),
        "repeated_candidate_job_pairs": int(
            cohort.duplicated(
                subset=["candidate_id", "job_id"]
            ).sum()
        ),
        "missing_initial_date": int(
            cohort["first_observed_date"]
            .isna().sum()
        ),
        "annual_positive_rate_percent": {
            str(year): round(float(rate), 2)
            for year, rate in annual_rate.items()
        },
        "figures_generated": 8,
    }

    output = METRICS / "eda_summary.json"

    output.write_text(
        json.dumps(
            summary,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\nRESUMEN DEL ANALISIS")
    print(json.dumps(summary, indent=4))

    print("\n" + "=" * 70)
    print("ANALISIS EXPLORATORIO COMPLETADO")
    print("=" * 70)


if __name__ == "__main__":
    run_eda()
