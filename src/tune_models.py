import json
from time import perf_counter

import joblib
import pandas as pd

from sklearn.model_selection import ParameterGrid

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
    from .model_pipeline import (
        build_pipeline,
        RANDOM_STATE,
    )
else:
    from model_pipeline import (
        build_pipeline,
        RANDOM_STATE,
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

MODELS_DIR = ROOT / "models"

PARAMETER_GRIDS = {

    "logistic_regression": {
        "model__C": [0.01, 0.1, 1.0, 10.0],
        "model__class_weight": [None, "balanced"],
    },

    "random_forest": {
        "model__n_estimators": [200],
        "model__max_depth": [3, 5, 8],
        "model__min_samples_leaf": [10, 25, 50],
        "model__class_weight": [None, "balanced"],
    },

    "xgboost": {
        "model__n_estimators": [100, 200],
        "model__max_depth": [2, 3, 4],
        "model__learning_rate": [0.03, 0.1],
        "model__min_child_weight": [5, 15],
    },
}


def main():

    df = load_data()

    train, validation, _ = temporal_split(
        df,
        "2024-07-01",
    )

    X_train = train[FEATURE_COLUMNS]
    y_train = train[TARGET]

    X_val = validation[FEATURE_COLUMNS]
    y_val = validation[TARGET]

    results = []

    best_models = {}

    total = sum(
        len(ParameterGrid(grid))
        for grid in PARAMETER_GRIDS.values()
    )

    print("=" * 70)
    print("SMARTRECRUIT AI - OPTIMIZACION")
    print("=" * 70)

    print(f"Configuraciones totales: {total}")
    print(f"Entrenamiento: {len(train)}")
    print(f"Validacion: {len(validation)}")
    print("Test 2025 reservado")

    counter = 0

    for model_name, grid in PARAMETER_GRIDS.items():

        best_score = -1.0
        best_pipeline = None
        best_result = None

        print(f"\nMODELO: {model_name}")

        for params in ParameterGrid(grid):

            counter += 1

            pipeline = build_pipeline(model_name)

            pipeline.set_params(**params)

            start = perf_counter()

            pipeline.fit(X_train, y_train)

            duration = perf_counter() - start

            probabilities = (
                pipeline.predict_proba(X_val)[:, 1]
            )

            metrics = calculate_metrics(
                y_val,
                probabilities,
            )

            score = metrics["average_precision"]

            result = {
                "trial": counter,
                "experiment": "B",
                "model": model_name,
                "parameters": params,
                "training_seconds": round(duration, 4),
                "validation": metrics,
            }

            results.append(result)

            print(
                f"[{counter}/{total}] "
                f"AP={score:.4f} | "
                f"ROC-AUC={metrics['roc_auc']:.4f}"
            )

            if score > best_score:

                best_score = score

                best_pipeline = pipeline

                best_result = result

        model_path = (
            MODELS_DIR
            / f"B_{model_name}_tuned.joblib"
        )

        joblib.dump(best_pipeline, model_path)

        best_models[model_name] = {
            **best_result,
            "model_file": model_path.name,
        }

        print(f"\nMejor AP: {best_score:.4f}")

        print(json.dumps(
            best_result["parameters"],
            indent=4,
        ))

        print(f"[OK] Guardado: {model_path.name}")

    ranking = sorted(
        best_models.values(),
        key=lambda item: (
            item["validation"]["average_precision"]
        ),
        reverse=True,
    )

    report = {
        "random_state": RANDOM_STATE,
        "experiment": "B",
        "selection_metric": "average_precision",
        "test_evaluated": False,
        "total_trials": len(results),
        "best_models": best_models,
        "ranking": ranking,
        "all_trials": results,
    }

    report_path = (
        METRICS_DIR / "tuning_results.json"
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

    summary = []

    for item in ranking:

        metrics = item["validation"]

        summary.append({
            "model": item["model"],
            "accuracy": metrics["accuracy"],
            "precision": metrics["precision"],
            "recall": metrics["recall"],
            "f1": metrics["f1"],
            "roc_auc": metrics["roc_auc"],
            "average_precision": metrics[
                "average_precision"
            ],
            "brier_score": metrics["brier_score"],
        })

    print("\n" + "=" * 70)
    print("RESULTADOS DE OPTIMIZACION")
    print("=" * 70)

    print(
        pd.DataFrame(summary)
        .round(4)
        .to_string(index=False)
    )

    print(f"\n[OK] Configuraciones evaluadas: {len(results)}")
    print("[OK] Tres modelos optimizados")
    print("[OK] Informe JSON generado")
    print("[OK] Test 2025 no evaluado")

    print("\n" + "=" * 70)
    print("OPTIMIZACION COMPLETADA")
    print("=" * 70)


if __name__ == "__main__":
    main()
