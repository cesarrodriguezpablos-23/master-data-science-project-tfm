import argparse
import json
from pathlib import Path

import mlflow
from mlflow.tracking import MlflowClient


if __package__:
    from .paths import resolve_workspace
else:
    from paths import resolve_workspace


ROOT = resolve_workspace()

METRICS_DIR = ROOT / "reports" / "metrics"

FIGURES_DIR = ROOT / "reports" / "figures"

TRACKING_URI = (
    "sqlite:///"
    + (ROOT / "mlflow.db").as_posix()
)

EXPERIMENT_NAME = "SmartRecruit_AI_TFM"


def read_report(filename):

    return json.loads(
        (METRICS_DIR / filename)
        .read_text(encoding="utf-8")
    )


def log_metrics(metrics, prefix):

    for name, value in metrics.items():

        if isinstance(value, (int, float)):

            mlflow.log_metric(
                f"{prefix}_{name}",
                float(value),
            )

        elif isinstance(value, dict):

            for subname, subvalue in value.items():

                if isinstance(subvalue, (int, float)):

                    mlflow.log_metric(
                        f"{prefix}_{name}_{subname}",
                        float(subvalue),
                    )


def main(report_path=None):

    mlflow.set_tracking_uri(TRACKING_URI)

    experiment = mlflow.set_experiment(
        EXPERIMENT_NAME
    )

    initial = read_report(
        "initial_model_results.json"
    )

    tuning = read_report(
        "tuning_results.json"
    )

    final = read_report(
        "final_evaluation.json"
    )

    analysis = read_report(
        "model_analysis.json"
    )

    print("=" * 70)
    print("SMARTRECRUIT AI - MLFLOW TRACKING")
    print("=" * 70)

    print(f"Experimento: {EXPERIMENT_NAME}")

    print(f"Experiment ID: {experiment.experiment_id}")

    run_ids = []

    # 1. Entrenamientos iniciales

    for result in initial["results"]:

        run_name = (
            f"initial_{result['experiment']}_"
            f"{result['model']}"
        )

        with mlflow.start_run(
            run_name=run_name
        ) as run:

            mlflow.set_tags({
                "project": "SmartRecruit AI",
                "stage": "initial_training",
                "purpose": "academic_research",
                "test_evaluated": "false",
                "registration": "retrospective",
            })

            mlflow.log_params({
                "experiment": result["experiment"],
                "model": result["model"],
                "random_state": 42,
                "feature_count": len(
                    initial["features"]
                ),
            })

            mlflow.log_metric(
                "training_seconds",
                result["training_seconds"],
            )

            for partition in [
                "train",
                "validation",
                "common_validation",
                "unseen_jobs_validation",
            ]:

                log_metrics(
                    result[partition],
                    partition,
                )

            run_ids.append(run.info.run_id)

        print(f"[OK] {run_name}")

    # 2. Optimizacion de hiperparametros

    for result in tuning["all_trials"]:

        run_name = (
            f"tuning_{result['model']}_"
            f"{result['trial']:03d}"
        )

        with mlflow.start_run(
            run_name=run_name
        ) as run:

            mlflow.set_tags({
                "project": "SmartRecruit AI",
                "stage": "hyperparameter_tuning",
                "purpose": "academic_research",
                "test_evaluated": "false",
                "registration": "retrospective",
            })

            mlflow.log_params({
                "experiment": "B",
                "model": result["model"],
                "random_state": 42,
                "trial": result["trial"],
            })

            mlflow.log_params(
                result["parameters"]
            )

            mlflow.log_metric(
                "training_seconds",
                result["training_seconds"],
            )

            log_metrics(
                result["validation"],
                "validation",
            )

            run_ids.append(run.info.run_id)

        print(f"[OK] {run_name}")

    # 3. Evaluacion final

    with mlflow.start_run(
        run_name="final_random_forest_2025"
    ) as run:

        mlflow.set_tags({
            "project": "SmartRecruit AI",
            "stage": "final_evaluation",
            "purpose": "academic_research",
            "test_evaluated": "true",
            "deployment_status": "not_approved",
            "registration": "retrospective",
        })

        mlflow.log_params({
            "model": final["selected_model"],
            "experiment": final["experiment"],
            "selection_metric": "average_precision",
            "threshold": final["threshold"],
            "test_period": final["test_period"],
            "random_state": 42,
        })

        mlflow.log_params(
            final["parameters"]
        )

        for partition in [
            "validation",
            "test",
            "baseline_test",
            "unseen_jobs_test",
            "unseen_jobs_baseline",
        ]:

            log_metrics(
                final[partition],
                partition,
            )

        mlflow.log_metric(
            "ap_improvement_vs_baseline",
            final[
                "average_precision_absolute_improvement"
            ],
        )

        for metric in [
            "average_precision",
            "roc_auc",
            "ap_improvement_vs_baseline",
        ]:

            interval = analysis["bootstrap"][metric]

            mlflow.log_metric(
                f"bootstrap_{metric}_lower_95",
                interval["lower_95"],
            )

            mlflow.log_metric(
                f"bootstrap_{metric}_upper_95",
                interval["upper_95"],
            )

        for filename in [
            "initial_model_results.json",
            "tuning_results.json",
            "final_evaluation.json",
            "model_analysis.json",
            "split_summary.json",
        ]:

            mlflow.log_artifact(
                str(METRICS_DIR / filename),
                artifact_path="reports",
            )

        for figure in sorted(
            FIGURES_DIR.glob("*.png")
        ):

            mlflow.log_artifact(
                str(figure),
                artifact_path="figures",
            )

        final_run_id = run.info.run_id

        run_ids.append(final_run_id)

    # 4. Validacion del registro

    client = MlflowClient()

    statuses = [
        client.get_run(run_id).info.status
        for run_id in run_ids
    ]

    assert len(run_ids) == 59

    assert len(set(run_ids)) == 59

    assert all(
        status == "FINISHED"
        for status in statuses
    )

    report = {
        "experiment_name": EXPERIMENT_NAME,
        "experiment_id": experiment.experiment_id,
        "registration_type": "retrospective",
        "initial_training_runs": 8,
        "hyperparameter_tuning_runs": 50,
        "final_evaluation_runs": 1,
        "total_runs": len(run_ids),
        "finished_runs": statuses.count("FINISHED"),
        "final_run_id": final_run_id,
        "deployment_approved": False,
        "raw_data_logged": False,
        "individual_predictions_logged": False,
    }

    if report_path is None:
        report_path = METRICS_DIR / "mlflow_summary.json"

    report_path = Path(report_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    report_path.write_text(
        json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
        ) + "\n",
        encoding="utf-8",
    )

    print("\nRESUMEN MLFLOW")

    print(json.dumps(
        report,
        indent=4,
    ))

    print("\n[OK] Ocho entrenamientos iniciales")
    print("[OK] Cincuenta pruebas de optimizacion")
    print("[OK] Evaluacion final registrada")
    print("[OK] 59 ejecuciones finalizadas")
    print("[OK] Metricas y artefactos registrados")
    print("[OK] Informe reproducible generado")

    print("\n" + "=" * 70)
    print("MLFLOW TRACKING COMPLETADO")
    print("=" * 70)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Register retrospective MLflow experiments."
    )

    parser.add_argument(
        "--report-path",
        type=Path,
        default=None,
        help="Optional output path for the tracking summary.",
    )

    args = parser.parse_args()

    main(report_path=args.report_path)
