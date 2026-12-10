import json

import joblib
import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.metrics import (
    precision_recall_curve,
    roc_curve,
)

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

MODEL_NAME = "random_forest"

MODEL_FILE = "B_random_forest_tuned.joblib"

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


def main():

    df = load_data()

    train, validation, test = temporal_split(
        df,
        "2024-07-01",
    )

    tuning = json.loads(
        (METRICS_DIR / "tuning_results.json")
        .read_text(encoding="utf-8")
    )

    assert tuning["ranking"][0]["model"] == MODEL_NAME

    pipeline = joblib.load(
        MODELS_DIR / MODEL_FILE
    )

    baseline = joblib.load(
        MODELS_DIR / "B_dummy.joblib"
    )

    X_test = test[FEATURE_COLUMNS]

    y_test = test[TARGET]

    probabilities = pipeline.predict_proba(
        X_test
    )[:, 1]

    baseline_probabilities = baseline.predict_proba(
        X_test
    )[:, 1]

    model_metrics = calculate_metrics(
        y_test,
        probabilities,
    )

    baseline_metrics = calculate_metrics(
        y_test,
        baseline_probabilities,
    )

    known_jobs = set(train["job_id"]) | set(
        validation["job_id"]
    )

    unseen = test.loc[
        ~test["job_id"].isin(known_jobs)
    ].copy()

    unseen_probabilities = pipeline.predict_proba(
        unseen[FEATURE_COLUMNS]
    )[:, 1]

    unseen_metrics = calculate_metrics(
        unseen[TARGET],
        unseen_probabilities,
    )

    unseen_baseline = calculate_metrics(
        unseen[TARGET],
        baseline.predict_proba(
            unseen[FEATURE_COLUMNS]
        )[:, 1],
    )

    validation_probabilities = pipeline.predict_proba(
        validation[FEATURE_COLUMNS]
    )[:, 1]

    validation_metrics = calculate_metrics(
        validation[TARGET],
        validation_probabilities,
    )

    report = {
        "project": "SmartRecruit AI",
        "purpose": "Retrospective academic research",
        "selected_model": MODEL_NAME,
        "experiment": "B",
        "model_file": MODEL_FILE,
        "selection_metric": "average_precision",
        "selection_dataset": "validation_2024",
        "test_period": "2025",
        "test_evaluated": True,
        "threshold": 0.5,
        "parameters": tuning["ranking"][0]["parameters"],
        "validation": validation_metrics,
        "test": model_metrics,
        "baseline_test": baseline_metrics,
        "unseen_jobs_test": unseen_metrics,
        "unseen_jobs_baseline": unseen_baseline,
        "test_unique_jobs": int(
            test["job_id"].nunique()
        ),
        "unseen_unique_jobs": int(
            unseen["job_id"].nunique()
        ),
        "average_precision_absolute_improvement": (
            model_metrics["average_precision"]
            - baseline_metrics["average_precision"]
        ),
        "limitations": [
            "Temporal distribution shift",
            "Historical selection bias",
            "Unknown outcomes excluded",
            "Limited predictive information",
            "Job-level dependencies",
            "No individual hiring decisions",
        ],
    }

    print("=" * 70)
    print("SMARTRECRUIT AI - EVALUACION FINAL")
    print("=" * 70)

    print("\nMODELO SELECCIONADO")

    print(MODEL_NAME)

    print("\nRESULTADOS TEST 2025")

    print(json.dumps(
        model_metrics,
        indent=4,
    ))

    print("\nBASELINE TEST 2025")

    print(json.dumps(
        baseline_metrics,
        indent=4,
    ))

    print("\nOFERTAS NO OBSERVADAS")

    print(json.dumps(
        unseen_metrics,
        indent=4,
    ))

    print("\nBASELINE OFERTAS NO OBSERVADAS")

    print(json.dumps(
        unseen_baseline,
        indent=4,
    ))

    FIGURES_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    # 1. Matriz de confusion

    cm = model_metrics["confusion_matrix"]

    matrix = np.array([
        [cm["tn"], cm["fp"]],
        [cm["fn"], cm["tp"]],
    ])

    plt.figure(figsize=(7, 5))

    sns.heatmap(
        matrix,
        annot=True,
        fmt="d",
        cmap="Blues",
        cbar=False,
        xticklabels=["Negativo", "Positivo"],
        yticklabels=["Negativo", "Positivo"],
    )

    plt.xlabel("Resultado predicho")
    plt.ylabel("Resultado observado")

    plt.title(
        "SmartRecruit AI - Matriz de confusion 2025"
    )

    save_figure("09_matriz_confusion_test.png")

    # 2. Curva ROC

    fpr, tpr, _ = roc_curve(
        y_test,
        probabilities,
    )

    plt.figure(figsize=(8, 6))

    plt.plot(
        fpr,
        tpr,
        linewidth=2,
        label=(
            f"Random Forest "
            f"(AUC={model_metrics['roc_auc']:.4f})"
        ),
    )

    plt.plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        color="gray",
        label="Referencia aleatoria",
    )

    plt.xlabel("Tasa de falsos positivos")
    plt.ylabel("Tasa de verdaderos positivos")
    plt.title("Curva ROC - Test temporal 2025")
    plt.legend()

    save_figure("10_curva_roc_test.png")

    # 3. Curva Precision-Recall

    precision, recall, _ = precision_recall_curve(
        y_test,
        probabilities,
    )

    plt.figure(figsize=(8, 6))

    plt.plot(
        recall,
        precision,
        linewidth=2,
        label=(
            f"Random Forest "
            f"(AP={model_metrics['average_precision']:.4f})"
        ),
    )

    plt.axhline(
        y=float(y_test.mean()),
        linestyle="--",
        color="gray",
        label="Baseline",
    )

    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title("Curva Precision-Recall - Test 2025")
    plt.legend()

    save_figure("11_curva_precision_recall_test.png")

    # 4. Comparacion de metricas

    metric_names = [
        "accuracy",
        "balanced_accuracy",
        "precision",
        "recall",
        "f1",
        "roc_auc",
        "average_precision",
    ]

    comparison = pd.DataFrame({
        "Metrica": metric_names,
        "Random Forest": [
            model_metrics[name]
            for name in metric_names
        ],
        "Dummy": [
            baseline_metrics[name]
            for name in metric_names
        ],
    })

    comparison.set_index("Metrica").plot(
        kind="bar",
        figsize=(11, 6),
        color=["#268C70", "#9CA3AF"],
    )

    plt.ylim(0, 1)
    plt.ylabel("Valor")
    plt.title("Comparacion final - Random Forest vs Dummy")
    plt.xticks(rotation=30, ha="right")

    save_figure("12_comparacion_final_modelos.png")

    report_path = (
        METRICS_DIR / "final_evaluation.json"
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

    print("\nRESUMEN FINAL")

    print(
        f"AP validacion: "
        f"{validation_metrics['average_precision']:.4f}"
    )

    print(
        f"AP test: "
        f"{model_metrics['average_precision']:.4f}"
    )

    print(
        f"AP baseline test: "
        f"{baseline_metrics['average_precision']:.4f}"
    )

    print(
        f"AP ofertas nuevas: "
        f"{unseen_metrics['average_precision']:.4f}"
    )

    print(
        f"ROC-AUC test: "
        f"{model_metrics['roc_auc']:.4f}"
    )

    print("\n[OK] Evaluacion independiente completada")
    print("[OK] Baseline evaluado")
    print("[OK] Ofertas nuevas evaluadas")
    print("[OK] Cuatro graficos generados")
    print("[OK] Informe JSON generado")

    print("\n" + "=" * 70)
    print("EVALUACION FINAL COMPLETADA")
    print("=" * 70)


if __name__ == "__main__":
    main()
