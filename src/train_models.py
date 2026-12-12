import json
from time import perf_counter

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)

if __package__:
    from .split_data import (
        load_data,
        temporal_split,
        FEATURE_COLUMNS,
        EXPERIMENTS,
        TARGET,
    )
else:
    from split_data import (
        load_data,
        temporal_split,
        FEATURE_COLUMNS,
        EXPERIMENTS,
        TARGET,
    )

if __package__:
    from .model_pipeline import (
        build_models,
        build_pipeline,
        RANDOM_STATE,
    )
else:
    from model_pipeline import (
        build_models,
        build_pipeline,
        RANDOM_STATE,
    )


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace



if __package__:
    from .split_data import DATA_PATH
    from .training_lineage import (
        load_versioned_data,
        record_training_run,
    )
else:
    from split_data import DATA_PATH
    from training_lineage import (
        load_versioned_data,
        record_training_run,
    )


ROOT = resolve_workspace()

METRICS_DIR = ROOT / "reports" / "metrics"

MODELS_DIR = ROOT / "models"

COMMON_VALIDATION_START = pd.Timestamp("2024-07-01")


def calculate_metrics(y_true, probabilities, threshold=0.5):

    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        predictions,
        labels=[0, 1],
    ).ravel()

    return {
        "rows": len(y_true),

        "positive_rate": float(
            np.mean(y_true)
        ),

        "threshold": float(threshold),

        "accuracy": float(
            accuracy_score(y_true, predictions)
        ),

        "balanced_accuracy": float(
            balanced_accuracy_score(
                y_true, predictions
            )
        ),

        "precision": float(
            precision_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "recall": float(
            recall_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "f1": float(
            f1_score(
                y_true,
                predictions,
                zero_division=0,
            )
        ),

        "roc_auc": float(
            roc_auc_score(
                y_true, probabilities
            )
        ),

        "average_precision": float(
            average_precision_score(
                y_true, probabilities
            )
        ),

        "brier_score": float(
            brier_score_loss(
                y_true, probabilities
            )
        ),

        "log_loss": float(
            log_loss(
                y_true,
                probabilities,
                labels=[0, 1],
            )
        ),

        "confusion_matrix": {
            "tn": int(tn),
            "fp": int(fp),
            "fn": int(fn),
            "tp": int(tp),
        },
    }


def evaluate_model(pipeline, data):

    X = data[FEATURE_COLUMNS]

    y = data[TARGET]

    probabilities = pipeline.predict_proba(X)[:, 1]

    assert np.isfinite(probabilities).all()

    assert (
        (probabilities >= 0)
        & (probabilities <= 1)
    ).all()

    return calculate_metrics(
        y,
        probabilities,
    )


def main(tracking=None):

    if tracking is not None:
        metrics_dir = tracking["output_dir"] / "metrics"
        models_dir = tracking["output_dir"] / "models"
    else:
        metrics_dir = METRICS_DIR
        models_dir = MODELS_DIR

    metrics_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)


    metrics_dir.mkdir(
        parents=True, exist_ok=True
    )

    models_dir.mkdir(
        parents=True, exist_ok=True
    )

    if tracking is not None:
        df, manifest = load_versioned_data(
            DATA_PATH, load_data
        )
    else:
        df = load_data()

    results = []

    print("=" * 70)
    print("SMARTRECRUIT AI - ENTRENAMIENTO INICIAL")
    print("=" * 70)

    print(f"\nSemilla: {RANDOM_STATE}")

    print("Evaluacion exclusiva sobre validacion.")
    print("Test 2025 reservado.")

    for experiment, cutoff in EXPERIMENTS.items():

        train, validation, _ = temporal_split(
            df, cutoff
        )

        common_validation = validation.loc[
            validation["first_observed_date"]
            >= COMMON_VALIDATION_START
        ].copy()

        unseen_validation = common_validation.loc[
            ~common_validation["job_id"].isin(
                train["job_id"]
            )
        ].copy()

        assert set(
            common_validation[TARGET].unique()
        ) == {0, 1}

        assert set(
            unseen_validation[TARGET].unique()
        ) == {0, 1}

        X_train = train[FEATURE_COLUMNS]

        y_train = train[TARGET]

        print("\n" + "=" * 70)
        print(f"EXPERIMENTO {experiment}")
        print("=" * 70)

        print(f"Entrenamiento: {len(train)}")

        print(f"Validacion: {len(validation)}")

        print(
            f"Validacion comun: "
            f"{len(common_validation)}"
        )

        print(
            f"Ofertas nuevas en validacion comun: "
            f"{unseen_validation['job_id'].nunique()}"
        )

        for model_name in build_models():

            print(f"\nEntrenando: {model_name}")

            pipeline = build_pipeline(model_name)

            start = perf_counter()

            pipeline.fit(
                X_train,
                y_train,
            )

            duration = perf_counter() - start

            train_metrics = evaluate_model(
                pipeline,
                train,
            )

            validation_metrics = evaluate_model(
                pipeline,
                validation,
            )

            common_metrics = evaluate_model(
                pipeline,
                common_validation,
            )

            unseen_metrics = evaluate_model(
                pipeline,
                unseen_validation,
            )

            model_path = (
                models_dir
                / f"{experiment}_{model_name}.joblib"
            )

            joblib.dump(
                pipeline,
                model_path,
            )

            result = {
                "experiment": experiment,
                "model": model_name,
                "training_seconds": round(
                    duration, 4
                ),
                "train": train_metrics,
                "validation": validation_metrics,
                "common_validation": common_metrics,
                "unseen_jobs_validation": unseen_metrics,
                "model_file": model_path.name,
            }


            if tracking is not None:

                logged_metrics = {
                    "training_seconds": float(duration)
                }

                for partition in (
                    "train",
                    "validation",
                    "common_validation",
                    "unseen_jobs_validation",
                ):
                    for key, value in result[partition].items():
                        if isinstance(value, (int, float)):
                            logged_metrics[
                                f"{partition}_{key}"
                            ] = float(value)

                result["mlflow_run_id"] = record_training_run(
                    tracking_uri=tracking["uri"],
                    experiment_id=tracking["experiment_id"],
                    run_name=f"initial_{experiment}_{model_name}",
                    manifest=manifest,
                    parameters={
                        "model": model_name,
                        "experiment": experiment,
                        "validation_start": cutoff,
                        "random_state": RANDOM_STATE,
                        "training_rows": len(train),
                        "validation_rows": len(validation),
                    },
                    metrics=logged_metrics,
                    model_path=model_path,
                    report=result,
                )

            results.append(result)

            print(
                f"Accuracy: "
                f"{common_metrics['accuracy']:.4f}"
            )

            print(
                f"F1: "
                f"{common_metrics['f1']:.4f}"
            )

            print(
                f"ROC-AUC: "
                f"{common_metrics['roc_auc']:.4f}"
            )

            print(
                f"Average Precision: "
                f"{common_metrics['average_precision']:.4f}"
            )

            print(
                f"Tiempo: {duration:.2f} segundos"
            )

            print(
                f"[OK] Modelo guardado: "
                f"{model_path.name}"
            )

    report = {
        "random_state": RANDOM_STATE,
        "features": FEATURE_COLUMNS,
        "test_evaluated": False,
        "selection_metric": "average_precision",
        "common_validation_start": "2024-07-01",
        "total_experiments": len(results),
        "results": results,
    }

    report_path = (
        metrics_dir
        / "initial_model_results.json"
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

    for result in results:

        metrics = result["common_validation"]

        summary.append({
            "experiment": result["experiment"],
            "model": result["model"],
            "accuracy": metrics["accuracy"],
            "precision": metrics["precision"],
            "recall": metrics["recall"],
            "f1": metrics["f1"],
            "balanced_accuracy": metrics[
                "balanced_accuracy"
            ],
            "roc_auc": metrics["roc_auc"],
            "average_precision": metrics[
                "average_precision"
            ],
            "brier_score": metrics["brier_score"],
            "log_loss": metrics["log_loss"],
            "training_seconds": result[
                "training_seconds"
            ],
        })

    ranking = pd.DataFrame(summary)

    ranking = ranking.sort_values(
        "average_precision",
        ascending=False,
    )

    print("\n" + "=" * 70)
    print("COMPARACION SOBRE VALIDACION COMUN")
    print("=" * 70)

    print(
        ranking.round(4).to_string(index=False)
    )

    print(f"\n[OK] Modelos entrenados: {len(results)}")
    print("[OK] Metricas calculadas")
    print("[OK] Modelos guardados localmente")
    print("[OK] Test 2025 no evaluado")
    print("[OK] Informe JSON generado")

    print("\n" + "=" * 70)
    print("ENTRENAMIENTO INICIAL COMPLETADO")
    print("=" * 70)


if __name__ == "__main__":
    main()
