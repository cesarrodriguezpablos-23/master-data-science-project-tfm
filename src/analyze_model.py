import json

import joblib
import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score
from sklearn.metrics import roc_auc_score

if __package__:
    from .split_data import (
        load_data,
        temporal_split,
        FEATURE_COLUMNS,
        TARGET,
    )
else:
    from split_data import (
        load_data,
        temporal_split,
        FEATURE_COLUMNS,
        TARGET,
    )

if __package__:
    from .train_models import calculate_metrics
else:
    from train_models import calculate_metrics


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()

METRICS_DIR = ROOT / "reports" / "metrics"

FIGURES_DIR = ROOT / "reports" / "figures"

MODELS_DIR = ROOT / "models"

RANDOM_STATE = 42

BOOTSTRAP_ITERATIONS = 1000

sns.set_theme(style="whitegrid")


def save_figure(filename):

    plt.tight_layout()

    plt.savefig(
        FIGURES_DIR / filename,
        dpi=180,
        bbox_inches="tight",
    )

    plt.close()

    print(f"[OK] Grafico: {filename}")


def confidence_interval(values):

    return {
        "lower_95": float(
            np.percentile(values, 2.5)
        ),
        "upper_95": float(
            np.percentile(values, 97.5)
        ),
    }


def grouped_bootstrap(data, probabilities):

    rng = np.random.default_rng(RANDOM_STATE)

    y = data[TARGET].to_numpy()

    groups = data["job_id"].to_numpy()

    unique_jobs = np.unique(groups)

    positions = {
        job: np.flatnonzero(groups == job)
        for job in unique_jobs
    }

    ap_values = []
    auc_values = []
    improvement_values = []

    for _ in range(BOOTSTRAP_ITERATIONS):

        sampled_jobs = rng.choice(
            unique_jobs,
            size=len(unique_jobs),
            replace=True,
        )

        indices = np.concatenate([
            positions[job]
            for job in sampled_jobs
        ])

        y_sample = y[indices]

        p_sample = probabilities[indices]

        if len(np.unique(y_sample)) < 2:
            continue

        ap = average_precision_score(
            y_sample,
            p_sample,
        )

        auc = roc_auc_score(
            y_sample,
            p_sample,
        )

        baseline_ap = y_sample.mean()

        ap_values.append(ap)

        auc_values.append(auc)

        improvement_values.append(
            ap - baseline_ap
        )

    return {
        "method": "job_cluster_bootstrap",
        "requested_iterations": BOOTSTRAP_ITERATIONS,
        "valid_iterations": len(ap_values),
        "unique_jobs": len(unique_jobs),
        "average_precision": confidence_interval(
            ap_values
        ),
        "roc_auc": confidence_interval(
            auc_values
        ),
        "ap_improvement_vs_baseline": (
            confidence_interval(
                improvement_values
            )
        ),
    }


def main():

    df = load_data()

    train, validation, test = temporal_split(
        df,
        "2024-07-01",
    )

    pipeline = joblib.load(
        MODELS_DIR
        / "B_random_forest_tuned.joblib"
    )

    X_test = test[FEATURE_COLUMNS]

    y_test = test[TARGET]

    probabilities = pipeline.predict_proba(
        X_test
    )[:, 1]

    print("=" * 70)
    print("SMARTRECRUIT AI - INTERPRETABILIDAD")
    print("=" * 70)

    # 1. Importancia interna de Random Forest

    preprocessor = pipeline.named_steps[
        "preprocessor"
    ]

    model = pipeline.named_steps["model"]

    transformed_features = (
        preprocessor.get_feature_names_out()
    )

    importance = pd.DataFrame({
        "feature": transformed_features,
        "importance": model.feature_importances_,
    }).sort_values(
        "importance",
        ascending=False,
    )

    print("\n1. IMPORTANCIA INTERNA")

    print(
        importance.round(4).to_string(index=False)
    )

    plt.figure(figsize=(10, 7))

    sns.barplot(
        data=importance,
        x="importance",
        y="feature",
        color="#3979B8",
    )

    plt.xlabel("Importancia por reduccion de impureza")

    plt.ylabel("Variable")

    plt.title(
        "Random Forest - Importancia interna"
    )

    save_figure("13_importancia_variables.png")

    # 2. Permutation Importance

    permutation = permutation_importance(
        pipeline,
        X_test,
        y_test,
        scoring="average_precision",
        n_repeats=30,
        random_state=RANDOM_STATE,
        n_jobs=1,
    )

    permutation_df = pd.DataFrame({
        "feature": FEATURE_COLUMNS,
        "importance_mean": (
            permutation.importances_mean
        ),
        "importance_std": (
            permutation.importances_std
        ),
    }).sort_values(
        "importance_mean",
        ascending=False,
    )

    print("\n2. PERMUTATION IMPORTANCE")

    print(
        permutation_df.round(5)
        .to_string(index=False)
    )

    plt.figure(figsize=(10, 6))

    plt.barh(
        permutation_df["feature"],
        permutation_df["importance_mean"],
        xerr=permutation_df["importance_std"],
        color="#268C70",
        alpha=0.85,
        capsize=3,
    )

    plt.gca().invert_yaxis()

    plt.axvline(
        0,
        color="gray",
        linestyle="--",
    )

    plt.xlabel("Disminucion media de Average Precision")

    plt.title(
        "Permutation Importance - Test 2025"
    )

    save_figure("14_permutation_importance.png")

    # 3. Analisis agregado por contrato

    print("\n3. ANALISIS POR TIPO DE CONTRATO")

    contract_results = []

    for contract, group in test.groupby(
        "contract_type"
    ):

        if len(group) < 30:
            continue

        if group[TARGET].nunique() < 2:
            continue

        group_probabilities = (
            pipeline.predict_proba(
                group[FEATURE_COLUMNS]
            )[:, 1]
        )

        metrics = calculate_metrics(
            group[TARGET],
            group_probabilities,
        )

        contract_results.append({
            "contract_type": str(contract),
            **metrics,
        })

    contract_df = pd.DataFrame([
        {
            "contract_type": item["contract_type"],
            "rows": item["rows"],
            "positive_rate": item["positive_rate"],
            "accuracy": item["accuracy"],
            "recall": item["recall"],
            "roc_auc": item["roc_auc"],
            "average_precision": item[
                "average_precision"
            ],
        }
        for item in contract_results
    ])

    print(
        contract_df.round(4)
        .to_string(index=False)
    )

    if not contract_df.empty:

        contract_df.set_index(
            "contract_type"
        )[
            ["average_precision", "positive_rate"]
        ].plot(
            kind="bar",
            figsize=(9, 6),
            color=["#268C70", "#9CA3AF"],
        )

        plt.ylabel("Valor")

        plt.xlabel("Tipo de contrato")

        plt.title(
            "Rendimiento agregado por contrato"
        )

        plt.xticks(rotation=0)

        save_figure(
            "15_rendimiento_por_contrato.png"
        )

    # 4. Incertidumbre estadistica

    print("\n4. BOOTSTRAP AGRUPADO POR OFERTA")

    bootstrap = grouped_bootstrap(
        test,
        probabilities,
    )

    print(json.dumps(
        bootstrap,
        indent=4,
    ))

    # 5. Informe reproducible

    report = {
        "model": "random_forest",
        "dataset": "test_2025",
        "purpose": "Retrospective academic analysis",
        "random_state": RANDOM_STATE,
        "impurity_importance": (
            importance.to_dict(orient="records")
        ),
        "permutation_importance": (
            permutation_df.to_dict(orient="records")
        ),
        "contract_analysis": contract_results,
        "bootstrap": bootstrap,
        "limitations": [
            "Feature importance is not causality",
            "Permutation can disrupt correlated features",
            "Contract analysis is not a fairness audit",
            "Bootstrap assumes independent job clusters",
            "Repeated candidates can create dependence",
            "Historical outcomes are not candidate quality",
            "Not suitable for individual hiring decisions",
        ],
    }

    report_path = (
        METRICS_DIR / "model_analysis.json"
    )

    report_path.write_text(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ) + "\n",
        encoding="utf-8",
    )

    print("\n[OK] Importancia interna calculada")
    print("[OK] Permutation Importance calculada")
    print("[OK] Analisis agregado por contrato")
    print("[OK] Bootstrap agrupado completado")
    print("[OK] Informe JSON generado")
    print("[OK] Modelo original sin modificaciones")

    print("\n" + "=" * 70)
    print("ANALISIS DEL MODELO COMPLETADO")
    print("=" * 70)


if __name__ == "__main__":
    main()
